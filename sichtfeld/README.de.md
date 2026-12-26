[English](README.md) | **Deutsch**

# Sichtfeld und 3D-Ansichten

3D-Ansichten des LümmelBots aus dem CAD-Modell. Sie zeigen den Stand vor dem Umbau von LiDAR-Halterung und Arm. Die Zahlen zur Bodenabdeckung und die beiden Mars-Szenen stehen in [Sensorik](../docs/modules/sensor-head.md).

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

## Ansichten

Alle Dateien laufen offline im Browser: herunterladen und öffnen. Sie brauchen eine Grafikkarte.

| Datei | Inhalt |
|---|---|
| `sichtfeld.html` | Was LiDAR und ToF-Sensoren vom Boden sehen, Umschalter Wettbewerb / W-Seminar |
| `mars-wettbewerb.html`, `mars-wseminar.html` | Drehbare Mars-Szenen (werden mit `build.py` erzeugt, nicht im Repo) |
| `explosion.html` | Der Roboter fährt in seine Teile auseinander |
| `roentgen.html` | Eine Röhre schneidet sich mit der Maus durch die Hülle bis zur Elektronik |

## Neue CAD-Version übernehmen

1. In Fusion die Baugruppe `Robot` zweimal als binäre STL exportieren (mm): einmal mit „LiDAR umschalten“ auf Wettbewerb, einmal auf W-Seminar.
2. `python3 modell_aktualisieren.py Robot_Wettbewerb.stl Robot_W-Seminar.stl` baut `mesh.json` neu. STL hat keine Farben: Jedes Teil erbt die Farbe, die an derselben Stelle im bisherigen `mesh.json` lag. Was bisher nur zu einer Variante gehörte (LiDAR-Blech, Käfig, Gerüst), bleibt dort, auch wenn es in beiden Exporten sichtbar war. Das alte Modell bleibt als `mesh-vorher.json` (nicht im Repo).
3. Teile, die es vorher nicht gab, listet das Skript unter „Neue Teile“. Steht dort „KEINE REGEL“, in `farben-regeln.json` einen Eintrag ergänzen (Kasten um die Teilmitte, optional Größe, Farbe, Variante) und Schritt 2 mit `--vorlage mesh-vorher.json` wiederholen.
4. `python3 build.py` (Sichtfeld und Mars-Szenen) und `python3 vorschau.py` (Explosion, Röntgen).
5. GIFs: Mars-Szene pro Bild mit `window.drehe(grad)` rendern (z. B. headless Chromium mit `--use-angle=gl-egl`).

## Dateien

- `template.html`, `mars.template.html`, `explosion.template.html`, `roentgen.template.html`: Vorlagen
- `sensoren.js`: Sensorpositionen und Sichtfeld-Berechnung, `vorschau.js`: gemeinsamer Teil der Vorschauen
- `mesh.json`: Roboter-Modell (Koordinaten der Baugruppe `Robot`, mm)
- `lib/`: three.js r147 und OrbitControls (MIT, siehe `lib/LICENSE`)
- `bilder/`: Bilder und GIFs
