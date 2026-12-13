"""Sweep the corrected suspension through its travel and report what touches what.

Pivots and the upper shock eye sit on the shaft axes. Coordinates are base_link (metres),
right-hand side, with the arm angle positive for droop.
"""
import json, math, re, sys
import numpy as np, trimesh

PIVOT_U, PIVOT_L = (35.16, 35.53), (35.16, -23.0)      # |y|, z in mm: shaft axes
HOLE_U, HOLE_L = (35.17, 33.03), (35.17, -25.47)       # arm hole positions in CAD
EYE_U_CAD, EYE_L_CAD = (35.32, 41.43), (56.17, -25.44)
L_FULL, L_MIN = 70.045 + 6.3, 70.045 - 10.57
CORNERS = dict(front=217.0, middle=80.0, rear=-57.0)

idx = json.load(open('build/parts.json'))
npz = np.load('build/parts.npz')


def to_ros(v):
    return np.c_[(v[:, 2] - 80), (v[:, 0] + 30), (v[:, 1] - 33)] / 1000.0


def clean(t):
    return t.replace('(Mirror)', '').replace('Lower Wisbone', 'LowerWisbone').replace('Upper Wishbone', 'UpperWishbone')


def group_of(p):
    rest = clean('/'.join(p['path'][3:]))
    zc = (p['min'][2] + p['max'][2]) / 2
    if 'Wheel Construction' in rest or re.search(r'Motor:\d+/Shaft', rest): return 'wheel'
    if 'Upper' in rest: return 'upper_arm'
    if 'Lower' in rest: return 'lower_arm'
    if 'Shock' in rest:
        return 'rod' if re.search(r'/(rod|Rod Bushing|Spring Cup)', rest) else ('spring' if 'Spring:' in rest else 'body')
    if re.search(r'Motor|Insert', rest): return 'upright'
    return 'lower_arm'


def mesh(p):
    v, f = npz[f"v{p['id']}"].astype(float), npz[f"f{p['id']}"]
    return trimesh.Trimesh(to_ros(v), f, process=True)


static = trimesh.collision.CollisionManager()
for p in idx:
    top = p['path'][1]
    if top.startswith(('Frame', 'Baseplate', 'Battery')) and p['max'][0] < 0 or (top.startswith(('Baseplate', 'Battery'))):
        static.add_object('/'.join(p['path'][1:])[:50], mesh(p))
print('static ready', flush=True)


def rx(th):
    c, s = math.cos(th), math.sin(th)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])


def about(point_from, point_to, th):
    """Rotate by th about point_from, then carry it to point_to. Points are (|y|, z) in mm, right side."""
    T = rx(th)
    a = np.array([0, -point_from[0] / 1000, point_from[1] / 1000])
    b = np.array([0, -point_to[0] / 1000, point_to[1] / 1000])
    T[:3, 3] = b - T[:3, 3:].ravel() * 0 - T[:3, :3] @ a
    return T


def eye_p(th):
    du, dh = EYE_L_CAD[0] - HOLE_L[0], EYE_L_CAD[1] - HOLE_L[1]
    c, s = math.cos(th), math.sin(th)
    return PIVOT_L[0] + du * c + dh * s, PIVOT_L[1] - du * s + dh * c


def length(th):
    p = eye_p(th)
    return math.hypot(p[0] - PIVOT_U[0], p[1] - PIVOT_U[1])


def angle(a, b):
    return math.atan2(b[1] - a[1], -(b[0] - a[0]))   # right side: y = -|y|


def poses(th):
    p = eye_p(th)
    phi = angle(PIVOT_U, p) - angle(EYE_U_CAD, EYE_L_CAD)
    outer = (PIVOT_L[0] + 60 * math.cos(th), PIVOT_L[1] - 60 * math.sin(th))
    outer_cad = (HOLE_L[0] + 60, HOLE_L[1])
    up = np.eye(4)
    up[1, 3], up[2, 3] = -(outer[0] - outer_cad[0]) / 1000, (outer[1] - outer_cad[1]) / 1000
    return dict(lower_arm=about(HOLE_L, PIVOT_L, th), upper_arm=about(HOLE_U, PIVOT_U, th), upright=up, wheel=up,
                body=about(EYE_U_CAD, PIVOT_U, phi), spring=about(EYE_U_CAD, PIVOT_U, phi), rod=about(EYE_L_CAD, p, phi))


TH_D = 0.0
from scipy.optimize import brentq
TH_DROOP = brentq(lambda t: length(t) - L_FULL, 0, 1.4)
TH_BUMP = brentq(lambda t: length(t) - L_MIN, -1.0, 0)
print(f'level L {length(0):.2f} mm; shock limits: droop {math.degrees(TH_DROOP):.1f} deg, bump {math.degrees(TH_BUMP):.1f} deg', flush=True)
print(f'rest candidate, L=70.05: {math.degrees(brentq(lambda t: length(t) - 70.045, 0, 1.4)):.1f} deg')

EXPECTED = {('lower_arm', 'upright'), ('upper_arm', 'upright'), ('lower_arm', 'rod'), ('upright', 'wheel'), ('body', 'rod'), ('rod', 'spring'),
            ('body', 'spring'), ('body', 'upper_arm'), ('spring', 'upper_arm')}
results = {}
for corner, zc in CORNERS.items():
    parts = [p for p in idx if len(p['path']) > 3 and p['path'][2].startswith('DoubleWhisbone') and abs((p['min'][2] + p['max'][2]) / 2 - zc) < 60]
    mov = trimesh.collision.CollisionManager()
    names = {}
    for p in parts:
        n = f"{group_of(p)}|{p['id']}|{p['path'][-1][:30]}"
        names[n] = group_of(p)
        mov.add_object(n, mesh(p))
    first = {}
    baseline = None
    sweep = list(range(0, int(math.degrees(TH_DROOP)) + 3, 2)) + list(range(0, int(math.degrees(TH_BUMP)) - 3, -2))
    for deg in sweep:
        P = poses(math.radians(deg))
        for n, g in names.items():
            mov.set_transform(n, P[g])
        _, pairs = mov.in_collision_other(static, return_names=True)
        _, inner = mov.in_collision_internal(return_names=True)
        hits = set()
        for a, b in pairs:
            hits.add((a.split('|')[0] + ':' + a.split('|')[2], b))
        for a, b in inner:
            ga, gb = names[a], names[b]
            if ga == gb or tuple(sorted((ga, gb))) in EXPECTED:
                continue
            hits.add((a.split('|')[0] + ':' + a.split('|')[2], b.split('|')[0] + ':' + b.split('|')[2]))
        if deg == 0:
            baseline = hits
        for h in hits - (baseline or set()):
            key = 'droop' if deg > 0 else 'bump'
            first.setdefault((key, h), deg)
    results[corner] = first
    print(f'--- {corner}: touching already at level arms: {len(baseline)}')
    for b in sorted(baseline)[:12]:
        print('    level:', b)
    for (key, h), deg in sorted(first.items(), key=lambda kv: (kv[0][0], abs(kv[1]))):
        print(f'    {key:5s} first at {deg:+4d} deg  {h[0]}  <->  {h[1]}')
    sys.stdout.flush()
