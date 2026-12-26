**English** | [Deutsch](README.de.md)

# Field of view

The floor seen by the cameras, the LiDAR and the time-of-flight sensors, calculated from the CAD model. Figures and assumptions: [sensors](../docs/modules/sensor-head.md).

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
