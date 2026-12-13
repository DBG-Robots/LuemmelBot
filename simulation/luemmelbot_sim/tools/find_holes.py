"""List round holes parallel to the robot's long axis in frame parts near the inner pivots."""
import json
import numpy as np

idx = json.load(open('build/parts.json'))
z = np.load('build/parts.npz')


def circles(xy, rmin=1.0, rmax=3.5, tol=0.02, tries=6000):
    """Greedy RANSAC: returns [(centre, radius, hits)] for every circle with enough vertices."""
    rng = np.random.default_rng(3)
    found = []
    xy = np.unique(np.round(xy, 3), axis=0)
    while len(xy) >= 8:
        best = (0, None, None)
        for _ in range(tries):
            a, b, c = xy[rng.choice(len(xy), 3, replace=False)]
            A = 2 * np.array([b - a, c - a])
            if abs(np.linalg.det(A)) < 1e-6:
                continue
            o = np.linalg.solve(A, [b @ b - a @ a, c @ c - a @ a])
            r = np.linalg.norm(a - o)
            if not rmin < r < rmax:
                continue
            hits = (abs(np.linalg.norm(xy - o, axis=1) - r) < tol).sum()
            if hits > best[0]:
                best = (hits, o, r)
        if best[0] < 8:
            break
        found.append((best[1], best[2], best[0]))
        xy = xy[abs(np.linalg.norm(xy - best[1], axis=1) - best[2]) > tol]
    return found


for p in idx:
    if any('Whisbone' in s for s in p['path']) or 'Eduard' in p['path'][1] or 'Battery' in p['path'][1]:
        continue
    mn, mx = np.array(p['min']), np.array(p['max'])
    if mx[0] < -75 or mn[0] > -55:      # right-hand side, around x = -65
        continue
    v = z[f"v{p['id']}"].astype(float)
    # only vertices near the pivot column, and the part must be crossed along z
    m = (abs(v[:, 0] + 65.16) < 6) & (v[:, 1] > -5) & (v[:, 1] < 100)
    if m.sum() < 8:
        continue
    hs = [(np.round(c, 2).tolist(), round(r, 2), n) for c, r, n in circles(v[m, :2])]
    hs = [h for h in hs if abs(h[0][0] + 65.16) < 4]
    if hs:
        print('/'.join(p['path'][1:])[:58], 'z', round(mn[2], 1), round(mx[2], 1))
        for h in sorted(hs, key=lambda t: t[0][1]):
            print('    hole centre', h[0], 'r', h[1], 'verts', h[2])
