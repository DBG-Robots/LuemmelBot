# CAD

Der LümmelBot ist in Autodesk Fusion konstruiert. Die Modelle der Hersteller liegen in [herstellermodelle/](herstellermodelle/).

| Datei | Inhalt |
|---|---|
| `herstellermodelle/mid-360S.stp` | Livox Mid-360S (STEP) |
| `herstellermodelle/mid-360s_fov.stp` | Sichtfeld des Mid-360S als Körper (STEP) |

Das Platinen-Modell der Relocator-Platine liegt im Repo [PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator).

Aus dem Gesamtmodell sind abgeleitet:
- die Netze in [simulation/luemmelbot_sim/meshes](../simulation/luemmelbot_sim/meshes) (STL) für die Simulation,
- `sichtfeld/mesh.json` für die [Sichtfeld-Visualisierung](../sichtfeld/README.md).
