[English](README.md) | **Deutsch**

# LümmelBot

Rettungsroboter mit sechs Rädern für die RoboCup Rapidly Manufactured Robot Challenge (RMRC), gebaut vom Robotik-Wahlfach des Dietrich-Bonhoeffer-Gymnasiums. Nachfolger des [RockBots](https://github.com/DBG-Robots/RockBot).

![CAD-Modell des LümmelBots](docs/bilder/robot.png)

| | |
|---|---|
| Maße (CAD) | 286 × 412 × 263 mm mit eingeklapptem Arm (Liga-Grenze: 300 mm Breite) |
| Masse (Schätzung aus dem CAD) | etwa 6 kg |
| Antrieb | 6 × Faulhaber 2232 mit Getriebe 22GPT, Panzerlenkung |
| Fahrwerk | Doppelquerlenker neben dem Frame, 2 Dämpfer (70 mm) pro Rad |
| Arm | 6 × Feetech STS3215: 5 Achsen und Parallelgreifer, Kamera in der Hand |
| Rechner | Raspberry Pi 5 mit EduArt Kinematics Kit |
| Sensoren | Livox Mid-360S, 4 × TMF8829 (Time of Flight), 2 USB-Kameras |
| Software | ROS 2 |

Der Entwurf in diesem Repository ist weiter als der gebaute Roboter: Der Arm und die meisten aktuellen Teilestände sind noch nicht gebaut oder probegedruckt.

## Was sich übernehmen lässt

| Modul | Idee |
|---|---|
| [Fahrwerk](docs/modules/suspension.md) | gedruckte Doppelquerlenker auf 4-mm-Stangen, TPU-Bumper ohne Schrauben |
| [Arm und Greifer](docs/modules/arm-gripper.md) | günstige Bus-Servos, Greifer mit zwei Zahnstangen an einem Ritzel |
| [Sensorkopf](docs/modules/sensor-head.md) | geneigter LiDAR unter einem Überrollkäfig, ToF-Sensoren für die toten Winkel |
| [Elektronikraum](docs/modules/chassis.md) | gebogene Alu-Grundplatte mit sturzfester Akkuwanne |

## Inhalt

| Pfad | Inhalt |
|---|---|
| [docs/](docs/README.de.md) | Modulseiten, Bauanleitung, Verkabelung, Software, Ergebnisse, Erfahrungen, Teambeschreibung (auf Englisch) |
| [cad/](cad/README.de.md) | Druckdateien, Blechteile, Herstellermodelle |
| [BOM.md](BOM.md) | Stückliste ([CSV](BOM.csv)) |
| [sichtfeld/](sichtfeld/README.de.md) | Interaktive 3D-Ansichten der Sensorabdeckung |
| `software/` | [LuemmelBot-Software](https://github.com/DBG-Robots/LuemmelBot-Software) (Submodul) |
| `simulation/` | [LuemmelBot-Sim](https://github.com/DBG-Robots/LuemmelBot-Sim) (Submodul) |

```bash
git clone --recurse-submodules https://github.com/DBG-Robots/LuemmelBot.git
```

## Lizenz

| Teil | Lizenz |
|---|---|
| Hardware-Entwurfsdateien in `cad/` | [CERN-OHL-P-2.0](cad/LICENSE) |
| Dokumentation in `docs/` und die READMEs | [CC BY 4.0](docs/LICENSE) |
| Code und alles Übrige | [GPL-2.0](LICENSE) |

Material Dritter behält seine eigene Lizenz: die Livox-Modelle in `cad/herstellermodelle/`, three.js in `sichtfeld/lib/` (MIT) und `edu_drive_ros2` in `software/` (BSD-3-Clause).
