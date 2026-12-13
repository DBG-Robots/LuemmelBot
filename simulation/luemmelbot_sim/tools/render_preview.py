"""Render the generated files themselves, so a wrong pose in the XML shows up."""
import json, math, xml.etree.ElementTree as ET
import numpy as np, trimesh, yourdfpy, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
rep = json.load(open('build/report.json')); sim = json.load(open('build/sim_result.json'))
nums = lambda t: [float(x) for x in t.split()]
def rpy(r, p, y):
    return trimesh.transformations.euler_matrix(r, p, y, 'sxyz')
def pose(t):
    v = nums(t) if t else [0]*6
    M = rpy(*v[3:]); M[:3, 3] = v[:3]; return M
cache = {}
def load(path):
    if path not in cache: cache[path] = trimesh.load(path, force='mesh', process=False)
    return cache[path]
def sdf_items():
    root = ET.parse('luemmelbot_sim/models/mid360s_sphere.sdf').getroot().find('model')
    out = []
    for l in root.findall('link'):
        T = pose(l.findtext('pose'))
        n = l.get('name')
        if n.endswith(('_upright', '_wheel')):
            T = T.copy(); T[2, 3] += sim['suspension_mm']['_'.join(n.split('_')[:2])] / 1000
        for v in l.findall('visual'):
            d = nums(v.find('material/diffuse').text)[:3]
            out.append((v.find('geometry/mesh/uri').text.replace('model://luemmelbot_sim', 'luemmelbot_sim'), T @ pose(v.findtext('pose')), d))
    return out
def urdf_items(th_deg):
    r = yourdfpy.URDF.load('luemmelbot_sim/urdf/luemmelbot_sim_mid360s.urdf', load_meshes=False, build_scene_graph=True)
    r.update_cfg({j: (math.radians(th_deg) if 'suspension' in j else 0.0) for j in r.actuated_joint_names})
    tree = ET.parse('luemmelbot_sim/urdf/luemmelbot_sim_mid360s.urdf').getroot()
    cols = {m.get('name'): nums(m.find('color').get('rgba'))[:3] for m in tree.findall('material')}
    out = []
    for l in tree.findall('link'):
        T = r.get_transform(l.get('name'), 'base_link')
        for v in l.findall('visual'):
            fn = v.find('geometry/mesh').get('filename').replace('package://luemmelbot_sim', 'luemmelbot_sim')
            out.append((fn, T, cols[v.find('material').get('name')]))
    return out
def draw(ax, items, view, title, ground=None):
    R = view
    polys, cols, depth = [], [], []
    for fn, T, c in items:
        m = load(fn); v = (T[:3, :3] @ np.asarray(m.vertices).T).T + T[:3, 3]
        q = (R @ v.T).T * 1000
        tri = q[m.faces]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        sh = .35 + .65 * np.abs(n[:, 2])
        polys.append(tri[:, :, :2]); depth.append(tri[:, :, 2].mean(1)); cols.append(np.outer(sh, c))
    polys, cols, depth = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    o = np.argsort(depth)
    ax.add_collection(PolyCollection(polys[o], facecolors=np.clip(cols[o], 0, 1), edgecolors='none'))
    ax.autoscale_view(); ax.set_aspect('equal'); ax.set_title(title, fontsize=11); ax.set_facecolor('#2b3240'); ax.set_xticks([]); ax.set_yticks([])
front = np.array([[0, -1, 0], [0, 0, 1], [1, 0, 0.]])     # looking back at the nose
side = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])      # viewed from the robot's right
a, b = math.radians(35), math.radians(30)
iso = np.array([[math.cos(a), math.sin(a), 0], [0, 0, 1], [-math.sin(a), math.cos(a), 0]])
iso = np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]]) @ iso
fig, ax = plt.subplots(2, 3, figsize=(19, 10.5), facecolor='white')
cad = urdf_items(0); droop = urdf_items(rep['droop_deg']); sdf = sdf_items()
draw(ax[0, 0], cad, front, 'URDF, CAD pose (compare with your front screenshot)')
draw(ax[0, 1], droop, front, f"URDF, full droop ({rep['droop_deg']:.1f} deg, damper fully out)")
draw(ax[0, 2], sdf, front, 'SDF, settled rest pose')
draw(ax[1, 0], cad, side, 'URDF, CAD pose, side')
draw(ax[1, 1], sdf, side, 'SDF, settled rest pose, side')
draw(ax[1, 2], sdf, iso, 'SDF, settled rest pose, 3D')
plt.tight_layout(); plt.savefig('luemmelbot_sim_preview.png', dpi=75)
