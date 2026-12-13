"""Draw every generated RMRC course from the same data the worlds use, for checking against the rulebook photos."""
import importlib.util, json, math
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

spec = importlib.util.spec_from_file_location('rmrc', 'luemmelbot_sim/scripts/rmrc_courses.py')
rmrc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rmrc)
FACES = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]


def box_polys(it):
    s = np.array(it['size']) / 2
    corners = np.array([[x, y, z] for x in (-s[0], s[0]) for y in (-s[1], s[1]) for z in (-s[2], s[2])])
    w = corners @ np.array(it['R']).T + np.array(it['pos'])
    return [w[list(f)] for f in FACES]


def tube_polys(it):
    a = np.linspace(0, 2 * math.pi, 13)
    r, l = it['radius'], it['length'] / 2
    R, p = np.array(it['R']), np.array(it['pos'])
    return [np.array([[r * math.cos(a[i]), r * math.sin(a[i]), z] for z, i in ((-l, k), (l, k), (l, k + 1), (-l, k + 1))]) @ R.T + p for k in range(12)]


def robot_polys(sp):
    it = dict(size=(.386, .28, .13), R=np.array(rmrc.mul(rmrc.mul(rmrc.rz(sp['yaw']), rmrc.ry(sp['pitch'])), rmrc.rx(sp['roll']))), pos=(sp['x'], sp['y'], sp['z'] + .02))
    return box_polys(it)


runs = [(c, s) for c, (ss, _) in rmrc.COURSES.items() for s in ss]
fig = plt.figure(figsize=(20, 14), facecolor='white')
for k, (c, s) in enumerate(runs):
    ax = fig.add_subplot(3, 5, k + 1, projection='3d')
    course = rmrc.generate(c, s)
    polys, cols = [], []
    for it in course.items:
        ps = box_polys(it) if it['kind'] == 'box' else tube_polys(it)
        polys += ps
        # OSB walls drawn faint, so the inside of each lane shows
        is_wall = it['kind'] == 'box' and min(it['size'][:2]) < .03 and it['size'][2] > .15
        cols += [(*it['colour'], min(it['alpha'], .22) if is_wall else it['alpha'])] * len(ps)
    rp = robot_polys(course.spawn)
    polys += rp
    cols += [(.85, .1, .1, 1.0)] * len(rp)
    ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors=(0, 0, 0, .35), linewidths=.3))
    pts = np.concatenate(polys)
    mid, span = (pts.max(0) + pts.min(0)) / 2, (pts.max(0) - pts.min(0)).max() / 2
    ax.set_xlim(mid[0] - span, mid[0] + span); ax.set_ylim(mid[1] - span, mid[1] + span); ax.set_zlim(max(0, mid[2] - span), mid[2] + span)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(42, -70); ax.set_axis_off()
    ax.set_title(f'{c} / {s}', fontsize=11)
plt.tight_layout()
plt.savefig('rmrc_courses_preview.png', dpi=85)
print('saved')
