# LümmelBot

RMRC-Roboter des Robotik-Wahlfachs am Dietrich-Bonhoeffer-Gymnasium, Nachfolger des [RockBots](https://github.com/DBG-Robots/RockBot). Sechs Räder mit Doppelquerlenker-Aufhängung, die neben dem Frame sitzt statt darunter.

![Sichtfeld des LümmelBots in der Wettbewerbsvariante, Marsumgebung](sichtfeld/bilder/mars-wettbewerb.gif)

| | |
|---|---|
| Liga | RoboCup RMRC (Rapidly Manufactured Robot Challenge) |
| Maße | 30 × 40 × 20 cm (Liga-Grenze: 300 mm Breite) |
| Fahrwerk | 6 Räder, Doppelquerlenker neben dem Frame, keine Lenkung |
| Rechner | Raspberry Pi 5 (8 GB) |
| Antrieb | 6 × Faulhaber-Motor mit Planetengetriebe |
| Sensoren | Livox Mid-360S, 4 × EduArt Minipanel (TMF8829), 2 USB-Kameras (vorn fest, hinten auf dem Arm) |
| Software | ROS 2, Python und C++, Simulation |
| Gebaut | auf der Consumenta 2026 (31.10.–08.11.2026) |

## Inhalt

1. [Entwurf und Entscheidungen](docs/01-entwurf.md): warum der Roboter so aussieht, was wir vom RockBot gelernt haben
2. [Fahrwerk](docs/02-fahrwerk.md): Aufhängung, Dämpfer, Federn, Motorhalterung, Gewichtsbudget
3. [Grundplatte und Frame](docs/03-grundplatte.md)
4. [Elektronik](docs/04-elektronik.md): Raspberry Pi, EduArt-Stapel, Platine zum Drehen des HAT-Oberteils
5. [Sensorik und Sichtfeld](docs/05-sensorik.md): LiDAR, ToF-Sensoren, zwei Montagevarianten mit Zahlen
6. [Simulation](docs/06-simulation.md): ROS-2-Paket für Gazebo und SLAM (Submodul `simulation/`)
7. [Kamera-Arm](docs/07-arm.md): erster Entwurf mit vier Achsen
8. [Stückliste](BOM.md) ([BOM.csv](BOM.csv))
9. [Sichtfeld-Visualisierung](sichtfeld/README.md): interaktive Ansicht und Quellen, dazu zwei 3D-Vorschauen zum Herunterladen und lokal Öffnen: [Explosionsansicht](sichtfeld/explosion.html), [Blick ins Innere](sichtfeld/roentgen.html) und [Scan](sichtfeld/scan.html)
10. [CAD](cad/README.md): Hersteller-Modelle, Fertigungsdateien, Druckteile

## Weitere Repos

- [LuemmelBot-Sim](https://github.com/DBG-Robots/LuemmelBot-Sim): Simulation in Gazebo, hier als Ordner `simulation/` eingebunden (Submodul)

- [LuemmelBot-Software](https://github.com/DBG-Robots/LuemmelBot-Software): unser Fork des EduArt-Treibers `edu_drive_ros2`, hier als Ordner `software/` eingebunden (Submodul). Klonen mit `git clone --recurse-submodules`. Das Repo enthält nur den Treiber

- [PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator): Platine, die das Oberteil des Pi-HATs um 90° dreht (KiCad)
- [RockBot](https://github.com/DBG-Robots/RockBot): Vorgänger
- [edu_drive_ros2](https://github.com/EduArt-Robotik/edu_drive_ros2): ursprünglicher Treiber für die EduArt-Elektronik
- [EduArt Robotik](https://www.eduart-robotik.com): Sponsor der Elektronik

## Lizenz

Alles in diesem Repo steht unter der GPL Version 2 ([LICENSE](LICENSE)). Ausnahmen mit eigener Lizenz: die Hersteller-Modelle in `cad/herstellermodelle/` (Livox), three.js unter `sichtfeld/lib/` (MIT) und das EduArt-Paket `edu_drive_ros2` in `software/` (BSD-3-Clause).

## Stand

Der LümmelBot fährt (drei Läufe am letzten Wettbewerbstag der Consumenta 2026). Die Sensorik ist im CAD eingebaut und in beiden Varianten ausgewertet. Die Kameras sind provisorisch eingebaut, für die Frontkamera gibt es einen Halter im CAD, die Heckkamera am Arm ist in Planung. Der Arm (vier Achsen) ist als Entwurf fertig, aber nicht gedruckt ([Arm](docs/07-arm.md)). Die LiDAR-Halterung der Wettbewerbsvariante (Alublech mit Schutzkäfig) und die Alu-Grundplatte sind zur Fertigung vorbereitet, noch nicht gefertigt. Der LiDAR ist noch nicht bestellt (siehe [Elektronik](docs/04-elektronik.md) und [Sensorik](docs/05-sensorik.md)).
