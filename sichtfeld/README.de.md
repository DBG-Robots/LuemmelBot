[English](README.md) | **Deutsch**

# Sichtfeld

Was Kameras, LiDAR und ToF-Sensoren vom Boden sehen, aus dem CAD-Modell berechnet. Zahlen und Annahmen: [Sensorik](../docs/modules/sensor-head.md).

![Vom Boden, was die Kameras sehen](bilder/sichtfeld-kameras.png)

![Vom Boden, was LiDAR und ToF-Sensoren sehen](bilder/sichtfeld-lidar-tof.png)

![Vom Boden, was mit kopfüber montiertem LiDAR sichtbar ist](bilder/sichtfeld-lidar-kopfueber.png)

## Bilder zu jedem Release

Beide STEP-Exporte an das Release anhängen (`*Wettbewerb*.step` und `*W-Seminar*.step`). Der Workflow `.github/workflows/bilder.yml` rendert dann diese Bilder sowie die zu [Fahrwerk](../docs/modules/suspension.md) und [Maßen](../docs/modules/chassis.md) und committet sie.

Lokal rendern:

```
pip install -r tools/requirements.txt
python3 tools/bilder.py LuemmelBot-Wettbewerb.step LuemmelBot-W-Seminar.step
```

Winkel, Öffnungswinkel und Teilenamen der Sensoren stehen in [tools/sensoren.json](../tools/sensoren.json). Die Positionen werden aus dem Modell gelesen.
