# CAD

Der LümmelBot ist in Autodesk Fusion konstruiert. Die Modelle der Hersteller liegen in [herstellermodelle/](herstellermodelle/).

## Modell in Fusion

- Projekt „RMRC-Robot“, oberste Baugruppe `Robot`, Ordner Chassis, Electronics, Frame, Test und Archiv.
- Koordinaten in `Robot` (mm): x quer (Frame −70 bis 10, Mitte −30), y hoch (Boden −20, obere Schienen 105 bis 115), z längs (vorn positiv, Frame −72 bis 232).
- Zwischen Wettbewerb und W-Seminar schaltet das Fusion-Skript „LiDAR umschalten“ (Umschalt+S).
- Keine Fusion-Konfigurationen benutzen: Unter Linux/Wine gibt es damit Initialisierungsfehler.

## Dateien

| Datei | Inhalt |
|---|---|
| `herstellermodelle/mid-360S.stp` | Livox Mid-360S (STEP) |
| `herstellermodelle/mid-360s_fov.stp` | Sichtfeld des Mid-360S als Körper (STEP) |

| `fertigung/` | Fertigungsdateien für die Alu-Teile: Grundplatte (STEP, Zeichnung, Gravur-DXF) und LiDAR-Blech (STEP) |
| `druckteile/` | STL der gedruckten Teile: Arm (9 Teile), Frontkamera-Halter, LiDAR-Käfig, Gerüst für das W-Seminar, Bumper-Kappen |

Die Gesamtmodelle (mehr als 100 MB je Variante) liegen nicht im Repo.

Das Platinen-Modell der Relocator-Platine liegt im Repo [PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator).

Aus dem Gesamtmodell sind abgeleitet:
- die Netze in [simulation/meshes](../simulation/meshes) (STL) für die Simulation,
- `sichtfeld/mesh.json` für die [Sichtfeld-Visualisierung](../sichtfeld/README.md).
