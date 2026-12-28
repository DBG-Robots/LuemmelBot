"""Elongates the horizontal bores of the printed parts upwards, so that the sagging hole roof still clears the screw or rod.

Run once on freshly exported STL files (they lie in print orientation):

    python3 tools/ovale_loecher.py
"""
import numpy as np
import trimesh

from bilder import ROOT

SHIFT = 0.4
SKIP = ('querlenker',)  # already elongated in the CAD model


def horizontal_bores(mesh):
    smooth = mesh.face_adjacency[mesh.face_adjacency_angles < np.radians(31)]
    for faces in trimesh.graph.connected_components(smooth, nodes=np.arange(len(mesh.faces)), min_len=8):
        normals = mesh.face_normals[faces]
        _, s, vt = np.linalg.svd(normals * np.sqrt(mesh.area_faces[faces])[:, None], full_matrices=False)
        e1, e2, axis = vt
        if s[2] > 0.05 * s[1] or abs(axis[2]) > 0.4:
            continue
        points = mesh.vertices[np.unique(mesh.faces[faces])]
        x, y = points @ e1, points @ e2
        cx, cy, c = np.linalg.lstsq(np.c_[2 * x, 2 * y, np.ones_like(x)], x * x + y * y, rcond=None)[0]
        radius = np.sqrt(c + cx * cx + cy * cy)
        if not 0.8 <= radius <= 8 or np.abs(np.hypot(x - cx, y - cy) - radius).max() > 0.1:
            continue
        centres = mesh.triangles_center[faces]
        radial = np.c_[centres @ e1 - cx, centres @ e2 - cy]
        inward = np.sum(np.c_[normals @ e1, normals @ e2] * radial, axis=1) < 0
        angles = np.sort(np.arctan2(radial[:, 1], radial[:, 0]))
        gap = np.diff(np.r_[angles, angles[0] + 2 * np.pi]).max()
        if inward.mean() >= 0.95 and np.degrees(2 * np.pi - gap) >= 250:
            yield points


def main():
    for path in sorted((ROOT / 'cad' / 'druckteile').glob('*.stl')):
        if path.stem.startswith(SKIP):
            continue
        mesh = trimesh.load(path)
        tools = [trimesh.convex.convex_hull(points + [0, 0, SHIFT]) for points in horizontal_bores(mesh)]
        tools = [t for t in tools if t.is_volume]
        if not tools:
            continue
        if not mesh.is_volume:
            print(f'SKIPPED {path.name}: not a closed volume')
            continue
        result = trimesh.boolean.difference([mesh, *tools], engine='manifold')
        bodies = len(mesh.split(only_watertight=False)), len(result.split(only_watertight=False))
        if not result.is_watertight or bodies[0] != bodies[1]:
            print(f'SKIPPED {path.name}: watertight {result.is_watertight}, bodies {bodies}')
            continue
        result.export(path)
        print(f'{path.name}: {len(tools)} bores, {mesh.volume - result.volume:.1f} mm3 removed')


if __name__ == '__main__':
    main()
