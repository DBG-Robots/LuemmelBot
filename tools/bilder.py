"""Renders the field of view, suspension and dimension pictures from the STEP assemblies.

    python3 tools/bilder.py LuemmelBot-Wettbewerb.step LuemmelBot-W-Seminar.step

The STEP files are in mm, z up, front towards -y.
Sensor angles and part names are set in sensoren.json.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import cascadio
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / 'tools' / 'sensoren.json').read_text())
FLOOR = np.array([0.93, 0.93, 0.92])
INK = '#1f2328'


def srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def load(step):
    with tempfile.TemporaryDirectory() as tmp:
        glb = str(Path(tmp) / 'model.glb')
        cascadio.step_to_glb(str(step), glb, tol_linear=0.2, tol_angular=0.5)
        scene = trimesh.load(glb)
    parts = []
    for node in scene.graph.nodes_geometry:
        transform, name = scene.graph[node]
        mesh = scene.geometry[name]
        vertices = trimesh.transform_points(mesh.vertices, transform) * 1000
        rgb = np.asarray(mesh.visual.material.baseColorFactor[:3], float) / 255
        parts.append((node, vertices, np.asarray(mesh.faces), srgb(rgb)))
    return [dome(parts, p) if re.search(CFG['kuppel'], p[0]) else p for p in parts]


def extra_parts(entries):
    """Printed parts that are missing from the STEP files (the export skips mesh bodies)."""
    out = []
    for e in entries:
        mesh = trimesh.load(ROOT / e['stl'])
        m = np.array(e['matrix'], float)
        vertices = mesh.vertices @ m[:, :3].T + m[:, 3]
        out.append((Path(e['stl']).stem, vertices, np.asarray(mesh.faces), np.array([0.16, 0.16, 0.17])))
    return out


def on_floor(parts):
    """Lowers or lifts the model until the tyres stand on z = 0."""
    down = bbox(find(parts, CFG['fahrwerk']['reifen']))[0] * [0, 0, 1]
    return [(name, v - down, f, rgb) for name, v, f, rgb in parts]


def find(parts, pattern):
    hits = [p for p in parts if re.search(pattern, p[0])]
    if not hits:
        sys.exit(f'No part matches "{pattern}". Adjust tools/sensoren.json.')
    return hits


def bbox(parts):
    v = np.vstack([p[1] for p in parts])
    return v.min(0), v.max(0)


def centre(parts):
    lo, hi = bbox(parts)
    return (lo + hi) / 2


def dome(parts, part):
    """The mesher leaves holes in the LiDAR dome, so close it as a solid of revolution."""
    name, v, _, colour = part
    c = CFG['sensoren']['lidar']
    flipped = centre([part])[2] < centre(find(parts, c['teile']))[2]
    tilt = 0 if flipped else np.radians(c['neigung'])
    up = np.array([0, -np.sin(tilt), np.cos(tilt)]) * (-1 if flipped else 1)
    height = v @ up
    rim = v[height < height.min() + 1]
    axis = (rim.min(0) + rim.max(0)) / 2
    turns = [trimesh.transformations.rotation_matrix(a, up, axis) for a in np.radians(range(0, 360, 10))]
    hull = trimesh.convex.convex_hull(np.vstack([trimesh.transform_points(v, m) for m in turns]))
    return name, np.asarray(hull.vertices), np.asarray(hull.faces), colour


class Robot:
    def __init__(self, parts):
        self.scene = rtcore_scene.EmbreeScene()
        vertices, faces, colours, offset = [], [], [], 0
        for _, v, f, c in parts:
            vertices.append(v)
            faces.append(f + offset)
            colours.append(np.tile(c, (len(f), 1)))
            offset += len(v)
        v = np.vstack(vertices).astype(np.float32)
        f = np.vstack(faces).astype(np.int32)
        TriangleMesh(self.scene, v, f)
        tri = v[f].astype(float)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        self.normals = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        self.colours = np.vstack(colours)

    def cast(self, origins, directions):
        hit = self.scene.run(origins.astype(np.float32), directions.astype(np.float32), output=1)
        return hit['primID'], hit['tfar']


def direction(azimuth, down):
    """0 degrees points to the front (-y), +90 to the left (+x)."""
    a, d = np.radians(azimuth), np.radians(down)
    return np.array([np.sin(a) * np.cos(d), -np.cos(a) * np.cos(d), -np.sin(d)])


def frame(forward, up_hint=(0, 0, 1)):
    f = forward / np.linalg.norm(forward)
    r = np.cross(f, up_hint)
    r /= np.linalg.norm(r)
    return f, r, np.cross(r, f)


class Sensor:
    def __init__(self, parts, pattern, origin, inside, skip, lo=0, hi=np.inf):
        own = re.compile(pattern)
        self.body = Robot([p for p in parts if not own.search(p[0])])
        self.origin, self.inside, self.skip, self.lo, self.hi = origin, inside, skip, lo, hi

    def sees(self, points):
        d = points - self.origin
        dist = np.linalg.norm(d, axis=1)
        d /= dist[:, None]
        ok = self.inside(d) & (dist >= self.lo) & (dist <= self.hi)
        idx = np.nonzero(ok)[0]
        if len(idx):
            prim, t = self.body.cast(self.origin + d[idx] * self.skip, d[idx])
            ok[idx[(prim >= 0) & (t < dist[idx] - self.skip - 1)]] = False
        return ok


def pyramid(axes, tan_h, tan_v):
    f, r, u = axes

    def inside(d):
        z = d @ f
        return (z > 0) & (np.abs(d @ r) <= z * tan_h) & (np.abs(d @ u) <= z * tan_v)
    return inside


def fisheye(axes, half_h, half_v):
    f, r, u = axes

    def inside(d):
        theta = np.arccos(np.clip(d @ f, -1, 1))
        psi = np.arctan2(d @ u, d @ r)
        return (np.abs(theta * np.cos(psi)) <= half_h) & (np.abs(theta * np.sin(psi)) <= half_v)
    return inside


def lidar(parts):
    c = CFG['sensoren']['lidar']
    shells = find(parts, c['teile'])
    window = min(shells, key=lambda p: p[3].sum())      # the dark optical window
    origin = centre([window])
    flipped = origin[2] < centre(shells)[2]
    tilt = 0 if flipped else np.radians(c['neigung'])
    up = np.array([0, -np.sin(tilt), np.cos(tilt)]) * (-1 if flipped else 1)
    lo, hi = np.sin(np.radians(c['vertikal']))

    def inside(d):
        s = d @ up
        return (s >= lo) & (s <= hi)
    return Sensor(parts, '^(OUT_SHELL|YC_ST)', origin, inside, 40, lo=c['min'])


def board_face(part, forward):
    """Centre of the outermost flat face of a holder that looks along the sensor axis."""
    _, v, f, _ = part
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    aligned = n @ forward / (2 * area + 1e-12) > 0.995
    offset = np.round(tri.mean(1) @ forward * 2) / 2
    for level in sorted(set(offset[aligned]), reverse=True):
        face = aligned & (offset == level)
        if area[face].sum() > 40:
            points = tri[face].reshape(-1, 3)
            return (points.min(0) + points.max(0)) / 2
    sys.exit(f'No sensor face found on "{part[0]}". Check azimut and nach_unten in tools/sensoren.json.')


def tofs(parts):
    feld = CFG['sensoren']['tof_feld']
    out = []
    for c in CFG['sensoren']['tof']:
        f = direction(c['azimut'], c['nach_unten'])
        origin = board_face(find(parts, c['teil'])[0], f) + f
        inside = pyramid(frame(f), np.tan(np.radians(feld['horizontal'] / 2)), np.tan(np.radians(feld['vertikal'] / 2)))
        out.append(Sensor(parts, c['teil'], origin, inside, 2, hi=feld['max']))
    return out


def front_camera(parts):
    c = CFG['sensoren']['frontkamera']
    f = direction(c['azimut'], c['nach_unten'])
    lens = find(parts, c['teil'])
    tan_h = np.tan(np.radians(c['horizontal'] / 2))
    w, h = c['seitenverhaeltnis']
    return Sensor(parts, '^Frontkamera', centre(lens) + 5 * f, pyramid(frame(f), tan_h, tan_h * h / w), 6)


def arm_camera(parts):
    c = CFG['sensoren']['armkamera']
    f = direction(c['azimut'], c['nach_unten'])
    lo, hi = bbox(find(parts, c['teil']))
    origin = (lo + hi) / 2 + f * (np.abs(f) @ (hi - lo) / 2 + 1)
    w, h = c['seitenverhaeltnis']
    half = np.radians(c['diagonal'] / 2) / np.hypot(w, h)
    return Sensor(parts, c['teil'], origin, fisheye(frame(f), half * w, half * h), 2)


def colour_floor(points, layers):
    seen = [np.any([s.sees(points) for s in sensors], axis=0) for _, sensors, _ in layers]
    rgb = np.tile(FLOOR, (len(points), 1))
    total = np.zeros((len(points), 3))
    count = np.zeros(len(points))
    for mask, (_, _, colour) in zip(seen, layers):
        total[mask] += colour
        count[mask] += 1
    rgb[count > 0] = total[count > 0] / count[count > 0, None]
    return rgb, seen


def render(robot, origins, directions, layers, floor=True):
    n = len(origins)
    image = np.ones((n, 3))
    prim, t = robot.cast(origins, directions)
    hit = prim >= 0
    normal = robot.normals[prim[hit]]
    normal = normal * -np.sign(np.sum(normal * directions[hit], axis=1))[:, None]
    light = np.array([0.35, -0.5, 0.8]) / np.linalg.norm([0.35, -0.5, 0.8])
    shade = 0.45 + 0.55 * np.clip(normal @ light, 0, 1)
    base = robot.colours[prim[hit]] * 0.82 + 0.1        # lift black parts so their shape stays visible
    image[hit] = base * shade[:, None]
    if floor:
        idx = np.nonzero(~hit & (directions[:, 2] < -1e-6))[0]
        p = origins[idx] - directions[idx] * (origins[idx, 2] / directions[idx, 2])[:, None]
        near = np.abs(p[:, :2]).max(axis=1) < 2000
        idx, p = idx[near], p[near]
        rgb, _ = colour_floor(p, layers)
        grid = np.abs((p[:, :2] + 250) % 500 - 250).min(axis=1) < 3
        rgb[grid] *= 0.86
        image[idx] = rgb
    return image


def shrink(image, height, width, s):
    return image.reshape(height, s, width, s, 3).mean(axis=(1, 3))


def perspective(robot, layers, eye, target, fov, width, height, s=2):
    f, r, u = frame(np.subtract(target, eye).astype(float))
    half = np.tan(np.radians(fov / 2))
    x = ((np.arange(width * s) + 0.5) / (width * s) * 2 - 1) * half
    y = (1 - (np.arange(height * s) + 0.5) / (height * s) * 2) * half * height / width
    xx, yy = np.meshgrid(x, y)
    d = f + xx.reshape(-1, 1) * r + yy.reshape(-1, 1) * u
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    o = np.tile(np.asarray(eye, float), (len(d), 1))
    return shrink(render(robot, o, d, layers), height * s, width * s, 1) if s == 1 else shrink(render(robot, o, d, layers), height, width, s)


def ortho(robot, axes, u_range, v_range, px_per_mm, layers=(), floor=False, s=2):
    """axes = (right, up, view direction)."""
    right, up, view = (np.asarray(a, float) for a in axes)
    width = int((u_range[1] - u_range[0]) * px_per_mm)
    height = int((v_range[1] - v_range[0]) * px_per_mm)
    u = u_range[0] + (np.arange(width * s) + 0.5) / (s * px_per_mm)
    v = v_range[1] - (np.arange(height * s) + 0.5) / (s * px_per_mm)
    uu, vv = np.meshgrid(u, v)
    o = uu.reshape(-1, 1) * right + vv.reshape(-1, 1) * up - view * 3000
    d = np.tile(view, (len(o), 1))
    return shrink(render(robot, o, d, layers, floor), height, width, s)


def drawing(parts, u_range, v_range, px_per_mm, view=((-1, 0, 0), (0, 0, 1), (0, -1, 0)), s=2):
    """Orthographic render with dark edges, so that overlapping dark parts stay readable."""
    right, up, look = (np.asarray(a, float) for a in view)
    width = int((u_range[1] - u_range[0]) * px_per_mm) * s
    height = int((v_range[1] - v_range[0]) * px_per_mm) * s
    u = u_range[0] + (np.arange(width) + 0.5) / (s * px_per_mm)
    v = v_range[1] - (np.arange(height) + 0.5) / (s * px_per_mm)
    uu, vv = np.meshgrid(u, v)
    o = uu.reshape(-1, 1) * right + vv.reshape(-1, 1) * up - look * 3000
    d = np.tile(look, (len(o), 1))
    robot = Robot(parts)
    prim, t = robot.cast(o, d)
    hit = prim >= 0
    part = np.concatenate([np.full(len(p[2]), i) for i, p in enumerate(parts)])
    normal = np.zeros((len(o), 3))
    normal[hit] = robot.normals[prim[hit]]
    normal *= -np.sign(normal @ look)[:, None]
    image = np.ones((len(o), 3))
    image[hit] = robot.colours[prim[hit]] * (0.62 + 0.38 * np.clip(normal[hit] @ (0.45 * -right + 0.55 * up - 0.7 * look), 0, 1))[:, None]
    ids = np.where(hit, part[np.maximum(prim, 0)], -1).reshape(height, width)
    depth = np.where(hit, t, 1e4).reshape(height, width)
    normal = normal.reshape(height, width, 3)
    edge = np.zeros((height, width), bool)
    for axis in (0, 1):
        for step in range(1, s + 1):
            edge |= np.roll(ids, step, axis) != ids
            edge |= np.abs(np.roll(depth, step, axis) - depth) > 1.5
            edge |= (np.sum(np.roll(normal, step, axis) * normal, axis=2) < 0.8) & (ids >= 0)
    image = image.reshape(height, width, 3)
    image[edge] *= 0.35
    return shrink(image, height // s, width // s, s)


def coverage(layers):
    """Share of the floor within 1 m of the robot centre, outside its footprint."""
    step = 8
    g = np.arange(-1000, 1000, step) + step / 2
    x, y = np.meshgrid(g, g)
    keep = (x ** 2 + y ** 2 <= 1000 ** 2) & ~((np.abs(x) < 143) & (np.abs(y) < 206))
    p = np.column_stack([x[keep], y[keep], np.zeros(keep.sum())])
    _, seen = colour_floor(p, layers)
    any_seen = np.any(seen, axis=0)
    angle = np.degrees(np.arctan2(p[:, 0], -p[:, 1]))
    sectors = {'front': np.abs(angle) <= 45, 'sides': (np.abs(angle) > 45) & (np.abs(angle) < 135),
               'rear': np.abs(angle) >= 135, 'total': np.ones(len(p), bool)}
    overlap = len(seen) == 2 and bool((seen[0] & seen[1]).any())
    return {k: 100 * any_seen[m].mean() for k, m in sectors.items()}, overlap


def field_of_view(parts, layers, out, title):
    robot = Robot(parts)
    share, overlap = coverage(layers)
    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.text(0.02, 0.95, title, fontsize=19, color=INK, weight='bold')

    ax = fig.add_axes([0.01, 0.09, 0.55, 0.82])
    ax.imshow(perspective(robot, layers, (1350, -1350, 1500), (0, 60, 0), 55, 880, 738))
    ax.axis('off')

    ax = fig.add_axes([0.60, 0.09, 0.38, 0.82 * 1.0])
    half = 1500
    top = ortho(robot, ((1, 0, 0), (0, -1, 0), (0, 0, -1)), (-half, half), (-half, half), 0.2, layers, floor=True, s=3)
    ax.imshow(top, extent=(-half / 1000, half / 1000, -half / 1000, half / 1000))
    ax.add_patch(plt.Circle((0, 0), 1.0, fill=False, color=INK, lw=0.8, ls=(0, (5, 4))))
    ax.set_xticks([-1.5, -1, -0.5, 0, 0.5, 1, 1.5])
    ax.set_yticks([-1.5, -1, -0.5, 0, 0.5, 1, 1.5])
    ax.set_xlabel('m (front of the robot at the bottom)', color=INK)

    rows = [('Floor seen within 1 m', share)]
    if layers[0][0] == 'LiDAR':
        rows.append(('LiDAR alone', coverage(layers[:1])[0]))
    for i, (label, values) in enumerate(rows):
        fig.text(0.60, 0.05 - i * 0.028, f'{label}:  ' + '   '.join(f'{k} {v:.0f} %' for k, v in values.items()), fontsize=12, color=INK)
    handles = [Patch(color=c, label=name) for name, _, c in layers]
    if overlap:
        handles.append(Patch(color=(np.array(layers[0][2]) + layers[1][2]) / 2, label='both'))
    fig.legend(handles=handles, loc='lower left', bbox_to_anchor=(0.02, 0.015), ncol=3, frameon=False, fontsize=12)
    fig.savefig(out, facecolor='white')
    plt.close(fig)
    print(out.name, {k: round(v) for k, v in share.items()})


def dimensions(parts, out):
    robot = Robot(parts)
    lo, hi = bbox(parts)
    tyre_lo, tyre_hi = bbox([find(parts, CFG['fahrwerk']['reifen'])[0]])
    inside = min(abs(tyre_lo[0]), abs(tyre_hi[0]))
    between = [p for p in parts if np.abs(p[1][:, 0]).max() < inside + 1]      # everything between the wheels
    clearance = min(p[1][:, 2].min() for p in between)
    size = hi - lo
    views = [('front', ((1, 0, 0), (0, 0, 1), (0, 1, 0)), (lo[0], hi[0])),
             ('side', ((0, 1, 0), (0, 0, 1), (-1, 0, 0)), (lo[1], hi[1])),
             ('top', ((1, 0, 0), (0, 1, 0), (0, 0, -1)), (lo[0], hi[0]))]
    fig = plt.figure(figsize=(16, 7), dpi=100)
    fig.text(0.02, 0.93, 'Dimensions in mm', fontsize=19, color=INK, weight='bold')
    gs = fig.add_gridspec(1, 3, width_ratios=[size[0] + 140, size[1] + 140, size[0] + 140], left=0.02, right=0.98, bottom=0.04, top=0.86, wspace=0.05)

    def arrow(ax, a, b, text, offset):
        ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', color=INK, lw=0.9, shrinkA=0, shrinkB=0))
        ax.text((a[0] + b[0]) / 2 + offset[0], (a[1] + b[1]) / 2 + offset[1], text, ha='center', va='center', fontsize=12,
                color=INK, rotation=90 if a[0] == b[0] else 0, bbox=dict(fc='white', ec='none', pad=1))

    for i, (name, axes, u) in enumerate(views):
        v = (lo[1], hi[1]) if name == 'top' else (lo[2], hi[2])
        ax = fig.add_subplot(gs[i])
        image = ortho(robot, axes, (u[0], u[1]), (v[0], v[1]), 2.0)
        ax.imshow(image, extent=(u[0], u[1], v[0], v[1]), interpolation='antialiased')
        ax.set_xlim(u[0] - 70, u[1] + 70)
        ax.set_ylim(v[0] - (120 if name == 'side' else 70), v[1] + 45)
        y0 = v[0] - (80 if name == 'side' else 30)
        arrow(ax, (u[0], y0), (u[1], y0), f'{u[1] - u[0]:.0f}', (0, -18))
        arrow(ax, (u[0] - 30, v[0]), (u[0] - 30, v[1]), f'{v[1] - v[0]:.0f}', (-18, 0))
        if name == 'side':
            ax.plot([u[0] - 10, u[1] + 10], [0, 0], color=INK, lw=0.8)
            low = min((p[1] for p in between), key=lambda v: v[:, 2].min())
            y = low[low[:, 2].argmin(), 1]
            ax.plot([y, y], [clearance, -42], color=INK, lw=0.7)
            ax.plot([y - 6, y + 6], [clearance, clearance], color=INK, lw=1.2)
            ax.text(y, -52, f'ground clearance {clearance:.1f}', ha='center', va='center', fontsize=12, color=INK,
                    bbox=dict(fc='white', ec='none', pad=1))
        ax.set_title({'front': 'Front', 'side': 'Side (front on the left)', 'top': 'Top (front at the bottom)'}[name], fontsize=13, color=INK)
        ax.set_aspect('equal')
        ax.axis('off')
    fig.savefig(out, facecolor='white')
    plt.close(fig)
    print(out.name, 'size', size.round(1), 'clearance', round(float(clearance), 1))


def linkage(parts):
    """Link geometry from the model: rod positions, link length and the pose at a link angle."""
    c = CFG['fahrwerk']
    rods = np.array([centre([p]) for p in find(parts, c['stangen'])])
    inner = np.median(np.abs(rods[:, 0]))
    z_low, z_up = rods[:, 2].min(), rods[:, 2].max()
    bolts = np.array([centre([p]) for p in find(parts, c['bolzen'])])
    rest = np.radians(c['ruhelage'])                # link angle in the STEP file, at ride height
    length = (np.median(np.abs(bolts[:, 0])) - inner) / np.cos(rest)
    ex, ez = c['daempferauge']

    def state(phi):
        a = np.radians(phi)
        shift = length * np.array([np.cos(a) - np.cos(rest), np.sin(a) - np.sin(rest)])
        eye = np.array([ex * np.cos(a) - ez * np.sin(a), ex * np.sin(a) + ez * np.cos(a)])
        return shift, eye, np.hypot(eye[0], z_up - z_low - eye[1])

    angles = np.linspace(*c['lenkerwinkel'], 2000)
    droop = next(p for p in angles if state(p)[2] <= c['daempfer']['ausgefahren'] + 0.01)
    return inner, z_low, z_up, length, state, droop


def suspension(parts, out):
    c = CFG['fahrwerk']
    inner, z_low, z_up, length, state, droop_limit = linkage(parts)
    tyre_lo, tyre_hi = bbox([find(parts, c['reifen'])[0]])
    radius = (tyre_hi[2] - tyre_lo[2]) / 2
    wheel_x = (abs(tyre_lo[0]) + abs(tyre_hi[0])) / 2 - inner     # from the inner rod
    wheel_z, width = (tyre_lo[2] + tyre_hi[2]) / 2 - z_low, tyre_hi[0] - tyre_lo[0]
    phi_min, phi_max = c['lenkerwinkel']

    phi = np.linspace(phi_min, phi_max, 400)
    states = [state(p) for p in phi]
    travel = np.array([s[0][1] for s in states])
    lateral = np.array([s[0][0] for s in states])
    damper = np.array([s[2] for s in states])
    ext, block = c['daempfer']['ausgefahren'], c['daempfer']['block']
    usable = damper <= ext + 0.01

    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.text(0.02, 0.95, 'Suspension travel, one wheel seen from the front', fontsize=19, color=INK, weight='bold')
    ax = fig.add_axes([0.05, 0.09, 0.50, 0.80])
    chassis = -z_low       # ground at ride height, relative to the lower inner rod
    knee = length * np.array([np.cos(np.radians(c['ruhelage'])), np.sin(np.radians(c['ruhelage']))])
    styles = [(phi_max, '#c2570c', 'full compression'), (c['ruhelage'], INK, 'ride height'), (droop_limit, '#0b6bcb', 'damper fully extended')]
    for p, colour, label in styles:
        shift, eye, dl = state(p)
        lw = 2.6 if p == c['ruhelage'] else 1.6
        for h in (0, z_up - z_low):
            ax.plot([0, knee[0] + shift[0]], [h, h + knee[1] + shift[1]], color=colour, lw=lw, marker='o', ms=5)
        ax.plot([knee[0] + shift[0]] * 2, [knee[1] + shift[1], z_up - z_low + knee[1] + shift[1]], color=colour, lw=lw)
        ax.plot([0, eye[0]], [z_up - z_low, eye[1]], color=colour, lw=lw * 0.8, ls=(0, (3, 2)))
        centre_w = np.array([wheel_x + shift[0], wheel_z + shift[1]])
        ax.add_patch(plt.Rectangle(centre_w - (width / 2, radius), width, 2 * radius, fill=False, ec=colour, lw=lw * 0.7))
        ax.plot(*centre_w, '+', color=colour, ms=10)
        ax.plot([], [], color=colour, lw=2, label=f'{label}: wheel {shift[1]:+.1f} mm, damper {dl:.1f} mm')
    ax.axhline(chassis, color='#6e7781', lw=1)
    ax.text(-20, chassis - 4, 'ground at ride height', va='top', color='#6e7781', fontsize=11)
    ax.axvline(0, color='#6e7781', lw=0.8, ls=':')
    ax.text(2, z_up - z_low + 16, 'inner rods', fontsize=11, color='#6e7781')
    ax.set_xlim(-25, wheel_x + width / 2 + 10)
    ax.set_ylim(chassis - 25, wheel_z + radius + 45)
    ax.set_aspect('equal')
    ax.legend(loc='upper left', frameon=False, fontsize=11)
    ax.set_xlabel('mm outwards from the inner rods', color=INK)
    ax.set_ylabel('mm above the lower inner rod', color=INK)

    def graph(pos, values, label):
        g = fig.add_axes(pos)
        g.plot(travel[usable], values[usable], color=INK, lw=2)
        g.plot(travel[~usable], values[~usable], color='#b42318', lw=1.6, ls='--')
        g.axvline(0, color='#6e7781', lw=0.8)
        g.set_ylabel(label, color=INK)
        g.grid(alpha=0.3)
        g.spines[['top', 'right']].set_visible(False)
        return g

    g = graph([0.62, 0.66, 0.35, 0.23], damper, 'damper, eye to eye (mm)')
    g.axhline(ext, color='#0b6bcb', lw=1)
    g.axhline(block, color='#c2570c', lw=1)
    if not usable.all():
        g.text(travel[usable][0], ext + 0.4, f'longer than the {ext} mm damper', color='#b42318', fontsize=10, va='bottom')
    graph([0.62, 0.37, 0.35, 0.23], lateral, 'wheel sideways (mm)')
    g = graph([0.62, 0.08, 0.35, 0.23], 2 * (inner + wheel_x + lateral), 'track width (mm)')
    g.set_xlabel('wheel travel from ride height (mm)', color=INK)
    fig.text(0.62, 0.915, f'Equal parallel links, {length:.0f} mm: camber stays 0 degrees', fontsize=12, color=INK)
    fig.savefig(out, facecolor='white')
    plt.close(fig)
    print(out.name, f'link {length:.1f} droop {travel[usable][0]:+.1f} bump {travel[-1]:+.1f} model droop {travel[0]:+.1f}')


def corner_parts(parts, inner):
    """The parts of the rear wheel on the -x side, sorted by how they move."""
    wheels = [centre([p]) for p in find(parts, CFG['fahrwerk']['reifen'])]
    y = max(w[1] for w in wheels if w[0] < 0)
    groups = {k: [] for k in ('chassis', 'lower', 'upper', 'carrier', 'damper_top', 'spring', 'damper_bottom')}
    for p in parts:
        name = p[0]
        lo, hi = bbox([p])
        c = (lo + hi) / 2
        if not (c[0] < -25 and abs(c[1] - y) < 50 and lo[2] < 135 and hi[1] - lo[1] < 150):
            continue
        if re.search('^(Abstandsclip|MakerBeam_|Ausfederpuffer)', name):
            groups['chassis'].append(p)
        elif name.startswith('Querlenker unten'):
            groups['lower'].append(p)
        elif name.startswith('Querlenker oben'):
            groups['upper'].append(p)
        elif re.search('^(Housing|Bushing Housing)', name):
            groups['damper_top'].append(p)
        elif name.startswith('Spring_'):
            groups['spring'].append(p)
        elif re.search('^(Spring Cup|rod|Rod Bushing)', name) or (name.startswith('Body 1') and abs(c[0]) < inner + 40):
            groups['damper_bottom'].append(p)
        elif abs(c[0]) > inner + 40:
            groups['carrier'].append(p)
        elif re.search('Screw|Nut|Insert|Bolt', name):
            groups['lower'].append(p)
    empty = [k for k, v in groups.items() if not v]
    if empty:
        sys.exit(f'Suspension parts not found for: {", ".join(empty)}. Adjust corner_parts in tools/bilder.py.')
    return groups


def posed(groups, phi, inner, z_low, z_up, state):
    """Moves the parts of one corner to the link angle phi."""
    shift, eye, length = state(phi)
    rest = CFG['fahrwerk']['ruhelage']
    _, eye0, length0 = state(rest)
    top = np.array([-inner, z_up])                                  # upper damper eye (x, z)
    axis0 = np.array([-eye0[0], z_low + eye0[1] - z_up]) / length0
    axis1 = np.array([-eye[0], z_low + eye[1] - z_up]) / length
    turn = np.array([[axis0 @ axis1, -(axis0[0] * axis1[1] - axis0[1] * axis1[0])],
                     [axis0[0] * axis1[1] - axis0[1] * axis1[0], axis0 @ axis1]])
    spring = np.vstack([p[1] for p in groups['spring']])[:, [0, 2]]
    t0, t1 = ((spring - top) @ axis0)[[((spring - top) @ axis0).argmin(), ((spring - top) @ axis0).argmax()]]
    a = np.radians(phi - rest)
    swing = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])   # about a rod, -x is outwards

    def move(group, q):
        if group == 'chassis':
            return q
        if group == 'carrier':
            return q + [-shift[0], shift[1]]
        if group in ('lower', 'upper'):
            pivot = np.array([-inner, z_low if group == 'lower' else z_up])
            return (q - pivot) @ swing.T + pivot
        rel = q - top
        if group == 'spring':
            t = rel @ axis0
            rel = rel + np.outer((t - t0) * (length - length0) / (t1 - t0), axis0)
        if group == 'damper_bottom':
            rel = rel + (length - length0) * axis0
        return rel @ turn.T + top

    out = []
    for group, members in groups.items():
        for name, v, f, colour in members:
            moved = v.copy()
            moved[:, [0, 2]] = move(group, v[:, [0, 2]])
            if group == 'chassis':
                colour = 0.45 * colour + 0.55
            out.append((name, moved, f, colour))
    return out


def suspension_parts(parts, out):
    inner, z_low, z_up, _, state, droop = linkage(parts)
    groups = corner_parts(parts, inner)
    poses = [('damper fully extended', droop), ('ride height', CFG['fahrwerk']['ruhelage']), ('full compression', CFG['fahrwerk']['lenkerwinkel'][1])]
    fig = plt.figure(figsize=(16, 8), dpi=100)
    fig.text(0.02, 0.93, 'Suspension under compression, rear wheel seen from behind', fontsize=19, color=INK, weight='bold')
    u, v = (20, 145), (-14, 134)
    ride_height = centre([p for p in groups['carrier'] if re.search(CFG['fahrwerk']['reifen'], p[0])])[2]
    ground = min(p[1][:, 2].min() for p in groups['carrier'])
    for i, (label, phi) in enumerate(poses):
        shift, _, length = state(phi)
        ax = fig.add_axes([0.005 + i * 0.332, 0.02, 0.326, 0.80])
        moved = posed(groups, phi, inner, z_low, z_up, state)
        tyre = re.compile(CFG['fahrwerk']['reifen'])
        light = [(n, p, f, c if n.startswith('Spring_') else 0.55 * c + 0.38) for n, p, f, c in moved]
        solid = drawing([p for p in light if not tyre.search(p[0])], u, v, 6)
        image = 0.7 * solid + 0.3 * drawing(light, u, v, 6)        # the tyre stays see-through
        ax.imshow(image, extent=(*u, *v), interpolation='antialiased')
        ax.axhline(ground, color='#6e7781', lw=1)
        ax.axhline(ride_height, color='#6e7781', lw=0.8, ls=(0, (5, 4)))
        ax.set_title(f'{label}\nwheel {shift[1]:+.1f} mm, damper {length:.1f} mm', fontsize=13, color=INK)
        ax.axis('off')
    fig.savefig(out, facecolor='white')
    plt.close(fig)
    print(out.name, {k: len(v) for k, v in groups.items()})


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    competition, seminar = load(sys.argv[1]), load(sys.argv[2])
    seminar += extra_parts(CFG['zusatzteile_wseminar'])
    competition, seminar = on_floor(competition), on_floor(seminar)
    fov = ROOT / 'sichtfeld' / 'bilder'
    docs = ROOT / 'docs' / 'bilder'
    orange, blue = (0.98, 0.66, 0.22), (0.25, 0.62, 0.90)
    green, purple = (0.36, 0.72, 0.42), (0.62, 0.45, 0.80)

    field_of_view(competition, [('front camera', [front_camera(competition)], green),
                                ('arm camera, arm folded', [arm_camera(competition)], purple)],
                  fov / 'sichtfeld-kameras.png', 'Cameras')
    field_of_view(competition, [('LiDAR', [lidar(competition)], blue), ('time of flight', tofs(competition), orange)],
                  fov / 'sichtfeld-lidar-tof.png', 'LiDAR and time-of-flight sensors')
    field_of_view(seminar, [('LiDAR', [lidar(seminar)], blue), ('time of flight', tofs(seminar), orange)],
                  fov / 'sichtfeld-lidar-kopfueber.png', 'LiDAR upside down (W-Seminar) and time-of-flight sensors')
    suspension(competition, docs / 'fahrwerk-federweg.png')
    suspension_parts(competition, docs / 'fahrwerk-teile.png')
    dimensions(competition, docs / 'masse.png')


if __name__ == '__main__':
    main()
