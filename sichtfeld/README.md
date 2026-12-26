**English** | [Deutsch](README.de.md)

# Field of view and 3D views

3D views generated from the CAD model. They show the state before the LiDAR mount and the arm were revised. Coverage figures: [sensors](../docs/modules/sensor-head.md).

![Floor seen by the cameras](bilder/sichtfeld-kameras.png)

![Floor seen by LiDAR and time-of-flight sensors](bilder/sichtfeld-lidar-tof.png)

![Floor seen with the LiDAR upside down](bilder/sichtfeld-lidar-kopfueber.png)

## Pictures for each release

Attach both STEP exports to the release (`*Wettbewerb*.step` and `*W-Seminar*.step`). The workflow `.github/workflows/bilder.yml` then renders these pictures and those of the [suspension](../docs/modules/suspension.md) and [dimensions](../docs/modules/chassis.md) and commits them.

To render locally:

```
pip install -r tools/requirements.txt
python3 tools/bilder.py LuemmelBot-Wettbewerb.step LuemmelBot-W-Seminar.step
```

Sensor angles, fields of view and part names are set in [tools/sensoren.json](../tools/sensoren.json). Positions are read from the model.

## Views

All files run offline in a browser with a GPU: download and open.

| File | Contents |
|---|---|
| `sichtfeld.html` | Floor seen by LiDAR and ToF sensors, competition and W-Seminar variant |
| `explosion.html` | Exploded view |
| `roentgen.html` | Cut through the shell with the mouse |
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
