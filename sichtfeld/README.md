**English** | [Deutsch](README.de.md)

# Field of view and 3D views

3D views generated from the CAD model. They show the state before the LiDAR mount and the arm were revised. Coverage figures: [sensors](../docs/modules/sensor-head.md).

![CAD model with a hole moving through the shell to show the electronics](bilder/scan.gif)

## Views

All files run offline in a browser with a GPU: download and open.

| File | Contents |
|---|---|
| `sichtfeld.html` | Floor seen by LiDAR and ToF sensors, competition and W-Seminar variant |
| `explosion.html` | Exploded view |
| `roentgen.html` | Cut through the shell with the mouse |
| `scan.html` | Animated cut through the robot |
| `mars-*.html` | Rotatable Mars scenes, created by `build.py` |

## Updating from a new CAD version

1. Export the assembly twice as binary STL in mm: competition variant and W-Seminar variant.
2. `python3 modell_aktualisieren.py competition.stl wseminar.stl` rebuilds `mesh.json`. STL has no colours, so each part takes the colour found at the same place in the previous mesh.
3. For parts reported without a rule, add an entry to `farben-regeln.json` and repeat step 2 with `--vorlage mesh-vorher.json`.
4. `python3 build.py` and `python3 vorschau.py`.

## Files

- `*.template.html`: page templates
- `sensoren.js`: sensor positions and coverage calculation
- `vorschau.js`: shared code of the preview pages
- `mesh.json`: robot mesh
- `lib/`: three.js r147 and OrbitControls (MIT)
- `bilder/`: images
