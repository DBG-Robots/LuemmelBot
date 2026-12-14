"""Baut mesh.json aus zwei STL-Exporten des Roboters neu (Variante Wettbewerb und Variante W-Seminar).

Aufruf (aus diesem Ordner):
    python3 modell_aktualisieren.py ~/Downloads/Robot_Wettbewerb.stl ~/Downloads/Robot_W-Seminar.stl
    python3 build.py

Beide STLs kommen aus Fusion (Baugruppe Robot, Einheit mm, y nach oben), einmal mit „LiDAR umschalten“
auf Wettbewerb, einmal auf W-Seminar. STL hat keine Farben. Deshalb:

- Jedes zusammenhängende Teil bekommt die Farbe, die an derselben Stelle im bisherigen mesh.json lag
  (Mehrheit nach Fläche). Jede neue Version erbt so die Farben der letzten.
- Teile, die es bisher nicht gab, landen in der Liste „neu“. Für sie gilt farben-regeln.json
  (Kasten um die Teilmitte, optional Größe → Farbe). Passt keine Regel, werden sie grau; dann eine Regel ergänzen.
- Teile, die in beiden STLs gleich sind, gehören zu beiden Varianten („robot“), der Rest zu
  „wett“ bzw. „wsem“. Was im alten Modell nur zu einer Variante gehörte, bleibt dort, auch wenn es
  in beiden Exporten steckt (z. B. LiDAR-Blech und Käfig, die beim Umschalten sichtbar bleiben).
  Für neue Teile legt „variante“ in farben-regeln.json das fest. Der LiDAR-Kopf („kopf“) wird wie
  die Farbe aus dem alten Modell übernommen.

Das alte mesh.json wird als mesh-vorher.json aufgehoben.
"""
import argparse
import base64
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

hier = Path(__file__).parent


def lies_stl(pfad):
    d = np.fromfile(pfad, dtype=np.uint8)
    if d[:5].tobytes() == b'solid' and b'facet' in d[:1000].tobytes():
        raise SystemExit(f'{pfad}: ASCII-STL, bitte binär exportieren')
    n = int(np.frombuffer(d[80:84], '<u4')[0])
    rec = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    return np.frombuffer(d[84:], dtype=rec, count=n)['v'].astype(np.float32)


def lies_mesh(pfad):
    out = {}
    for k, (v, i) in json.loads(Path(pfad).read_text()).items():
        pos = np.frombuffer(base64.b64decode(v), '<i2').astype(np.float32).reshape(-1, 3) / 10
        out[k] = (pos, np.frombuffer(base64.b64decode(i), '<u4').reshape(-1, 3))
    return out


def schreibe_mesh(gruppen, pfad):
    m = {k: [base64.b64encode(np.round(p * 10).astype('<i2').tobytes()).decode(),
             base64.b64encode(f.astype('<u4').tobytes()).decode()] for k, (p, f) in gruppen.items()}
    Path(pfad).write_text(json.dumps(m, separators=(',', ':')))


def teile(tri):
    """Zerlegt in zusammenhängende Teile (gemeinsame Eckpunkte, auf 1 µm gerundet)."""
    q = np.round(tri.reshape(-1, 3) * 1000).astype(np.int64) + (1 << 20)
    schluessel = (q[:, 0] << 42) | (q[:, 1] << 21) | q[:, 2]
    _, inv = np.unique(schluessel, return_inverse=True)
    f = inv.reshape(-1, 3)
    nt, nv = len(f), inv.max() + 1
    a = coo_matrix((np.ones(nt * 3), (np.repeat(np.arange(nt), 3), f.ravel() + nt)), shape=(nt + nv, nt + nv))
    _, lab = connected_components(a, directed=False)
    return np.unique(lab[:nt], return_inverse=True)[1]


def signatur(tri):
    """Gleiche Teile in beiden STLs erkennen: Dreieckszahl und Hüllkasten auf 0,1 mm."""
    p = tri.reshape(-1, 3)
    return (len(tri), *np.round(p.min(0), 1), *np.round(p.max(0), 1))


def stichproben(gruppen):
    """Punkte auf den Dreiecken des alten Modells (auch auf großen Flächen), mit Gruppenname."""
    pts, lab, namen = [], [], list(gruppen)
    for gi, k in enumerate(namen):
        p, f = gruppen[k]
        t = p[f]
        a, b, c = t[:, 0], t[:, 1], t[:, 2]
        pts += [t.mean(1), p]
        lab += [np.full(len(f), gi), np.full(len(p), gi)]
        kante = np.maximum.reduce([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)])
        for n in (2, 4, 8, 16, 32):
            s = kante > n
            if not s.any():
                break
            for u in range(n + 1):
                for w in range(n + 1 - u):
                    pts.append((a[s] * u + b[s] * w + c[s] * (n - u - w)) / n)
                    lab.append(np.full(s.sum(), gi))
    return np.concatenate(pts), np.concatenate(lab), namen


def vereinfachen(tri, zelle):
    """Eckpunkte in einem Raster zusammenlegen, entartete und doppelte Dreiecke weg."""
    v = tri.reshape(-1, 3)
    zellen = np.floor(v / zelle).astype(np.int64)
    u, inv = np.unique(zellen, axis=0, return_inverse=True)
    summe = np.zeros((len(u), 3))
    np.add.at(summe, inv, v)
    p = (summe / np.bincount(inv)[:, None]).astype(np.float32)
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    _, erste = np.unique(np.sort(f, axis=1), axis=0, return_index=True)
    f = f[np.sort(erste)]
    benutzt, f = np.unique(f, return_inverse=True)
    return p[benutzt], f.reshape(-1, 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('wettbewerb')
    ap.add_argument('wseminar')
    ap.add_argument('--vorlage', default=hier / 'mesh.json', help='bisheriges Modell, liefert die Farben')
    ap.add_argument('--regeln', default=hier / 'farben-regeln.json')
    ap.add_argument('--zelle', type=float, default=0.8, help='Raster in mm zum Vereinfachen (größer = kleinere Datei)')
    ap.add_argument('--aus', default=hier / 'mesh.json')
    arg = ap.parse_args()

    alt = lies_mesh(arg.vorlage)
    pts, plab, namen = stichproben(alt)
    baum = cKDTree(pts)
    regeln = json.loads(Path(arg.regeln).read_text())['regeln'] if Path(arg.regeln).exists() else []

    stl = {'wett': lies_stl(arg.wettbewerb), 'wsem': lies_stl(arg.wseminar)}
    zerlegt = {v: teile(t) for v, t in stl.items()}
    sig = {v: [signatur(stl[v][zerlegt[v] == c]) for c in range(zerlegt[v].max() + 1)] for v in stl}
    gemeinsam = Counter(sig['wett']) & Counter(sig['wsem'])

    gruppen, neu, bericht = defaultdict(list), [], Counter()
    for v, tri in stl.items():
        frei = gemeinsam.copy()
        dist, j = baum.query(tri.mean(1), workers=-1)
        flaeche = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
        for c in range(zerlegt[v].max() + 1):
            s = sig[v][c]
            beide = frei[s] > 0
            if beide:
                frei[s] -= 1
                if v == 'wsem':
                    continue  # schon aus der Wettbewerbs-STL übernommen
            m = zerlegt[v] == c
            stimmen = Counter()
            for g, a in zip(plab[j[m]][dist[m] < 1.5], flaeche[m][dist[m] < 1.5]):
                if not namen[g].startswith('wsem' if v == 'wett' else 'wett'):
                    stimmen[g] += a
            anteil = sum(stimmen.values()) / max(flaeche[m].sum(), 1e-9)
            teil = 'robot' if beide else v
            if anteil >= 0.25:
                vorher, ort, farbe, art = namen[stimmen.most_common(1)[0][0]].split(' ')
                # Was bisher nur zu einer Variante gehörte, bleibt dort, auch wenn es versehentlich in beiden Exporten steckt
                if vorher != 'robot':
                    teil = vorher
            else:
                p = tri[m].reshape(-1, 3)
                mitte = (p.min(0) + p.max(0)) / 2
                groesse = p.max(0) - p.min(0)
                regel = next((r for r in regeln if all(r['von'][i] <= mitte[i] <= r['bis'][i] for i in range(3))
                              and ('groesse' not in r or np.all(np.abs(groesse - r['groesse']) < 3))), None)
                ort, farbe, art = (regel['ort'], regel['farbe'], regel['art']) if regel else ('rest', '808080', 'matt')
                if regel and regel.get('variante'):
                    teil = regel['variante']
                neu.append((v, mitte.round(1).tolist(), (p.max(0) - p.min(0)).round(1).tolist(), regel['name'] if regel else 'KEINE REGEL'))
            if teil != 'robot' and ort not in ('kopf', 'rest'):
                ort = 'rest'
            gruppen[f'{teil} {ort} {farbe} {art}'].append(tri[m])
            bericht[teil] += 1

    if Path(arg.aus).exists() and Path(arg.aus).resolve() == Path(arg.vorlage).resolve():
        shutil.copy(arg.aus, hier / 'mesh-vorher.json')
    fertig, summe = {}, 0
    for k in sorted(gruppen):
        fertig[k] = vereinfachen(np.concatenate(gruppen[k]), arg.zelle)
        summe += len(fertig[k][1])
    schreibe_mesh(fertig, arg.aus)
    print(f'Teile: {dict(bericht)}, Gruppen: {len(fertig)}, Dreiecke: {summe}, Datei: {Path(arg.aus).stat().st_size / 1e6:.1f} MB')
    if neu:
        print('Neue Teile (Farbe aus farben-regeln.json):')
        for v, mitte, groesse, regel in neu:
            print(f'  {v}  Mitte {mitte}  Größe {groesse}  → {regel}')


if __name__ == '__main__':
    main()
