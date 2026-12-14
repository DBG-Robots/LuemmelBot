"""Baut die Vorschauen explosion.html, roentgen.html und scan.html aus mesh.json.

Aufruf (aus diesem Ordner, nach modell_aktualisieren.py):
    python3 vorschau.py              # Wettbewerbsvariante
    python3 vorschau.py --variante wsem

Jedes zusammenhängende Stück einer Farbgruppe gilt als ein Teil. Für die Röntgenansicht wird jedes Teil
als „Hülle“ (Rahmen, Platten, Räder, Aufhängung, Arm …) oder „Kern“ (Elektronik, Akku, Sensoren) eingestuft:
Kern ist, was im Innenraum des Rahmens liegt und keine Hüllenfarbe hat, dazu der LiDAR-Kopf.
"""
import argparse
import base64
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

hier = Path(__file__).parent

# Rahmeninnenraum in Koordinaten der Baugruppe Robot (mm), dazu Kamera vorne
INNEN = (np.array([-68, -3, -71]), np.array([8, 104, 236]))
HUELLENFARBEN = {'404040', 'a0a0a0', 'be1919', 'a82222', 'b2b6ba', 'cbcbcb', '161618', '333333', 'cc0000', 'c41c1c'}


def b64(a):
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variante', default='wett', choices=['wett', 'wsem'])
    arg = ap.parse_args()

    mesh = json.loads((hier / 'mesh.json').read_text())
    gruppen, teile = [], []
    for key, (v, i) in mesh.items():
        teil, ort, farbe, art = key.split(' ')
        if teil not in ('robot', arg.variante):
            continue
        p = np.frombuffer(base64.b64decode(v), '<i2').reshape(-1, 3)
        f = np.frombuffer(base64.b64decode(i), '<u4').reshape(-1, 3)
        n = len(p)
        a = coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n))
        _, comp = connected_components(a, directed=False)
        nummer = np.empty(n, np.uint16)
        for c in np.unique(comp):
            s = comp == c
            q = p[s].astype(np.float32) / 10
            lo, hi = q.min(0), q.max(0)
            mitte = (lo + hi) / 2
            innen = np.all(mitte > INNEN[0]) and np.all(mitte < INNEN[1])
            kern = ort == 'kopf' or (innen and farbe not in HUELLENFARBEN)
            nummer[s] = len(teile)
            teile.append([*np.round(mitte, 1).tolist(), *np.round(hi - lo, 1).tolist(), int(kern)])
        gruppen.append({'farbe': farbe, 'art': art, 'p': v, 'i': i, 't': b64(nummer.astype('<u2'))})
    assert len(teile) < 65536
    daten = json.dumps({'gruppen': gruppen, 'teile': teile}, separators=(',', ':'))
    print(f'{len(gruppen)} Farbgruppen, {len(teile)} Teile, davon {sum(t[6] for t in teile)} im Kern, Daten {len(daten) / 1e6:.1f} MB')

    for name in ('explosion', 'roentgen', 'scan'):
        html = (hier / f'{name}.template.html').read_text()
        for tag, src in (('/*THREE*/', 'lib/three.min.js'), ('/*ORBIT*/', 'lib/OrbitControls.js'), ('/*VORSCHAU*/', 'vorschau.js')):
            html = html.replace(tag, (hier / src).read_text(), 1)
        (hier / f'{name}.html').write_text(html.replace('/*DATEN*/', daten, 1))


if __name__ == '__main__':
    main()
