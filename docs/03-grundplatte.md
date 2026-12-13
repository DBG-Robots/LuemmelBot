# Grundplatte und Frame

## Frame

Der Frame besteht aus MakerBeam-Profilen (10 × 10 mm, schwarz). Wir nutzen das Starter Kit vom RockBot und ein zusätzliches Premium Starter Kit, siehe [Stückliste](../BOM.md).

## Grundplatte aus Aluminium

Die Platte ist als Blechteil in Fusion 360 entworfen (Sheet Metal, Flange-Feature):

- Aluminium, 2 mm, gefaltet.
- Vorne und hinten hochgeklappte Wände von etwa 38 mm für Steifigkeit und das Anschlussfeld. Die Wandhöhe richtet sich nach dem nächsten Befestigungspunkt am Frame, nicht nach der vollen Gehäusehöhe. Kollisionen mit der Bewegung der Querlenker sind zu prüfen.
- Biege-Reliefs an beiden Flanschen.
- Ausschnitte von 10 × 10 mm am oberen und unteren Rand, etwa alle 90 mm, für die Anbindung der MakerBeam-Profile.
- Elektronik wird über Abstandshalter und Luftspalt isoliert, nicht mit Klebeband.

### Raspberry Pi auf der Platte

| | |
|---|---|
| Bohrbild | 58 × 49 mm |
| Lochdurchmesser | 2,7–2,75 mm |
| Abstandshalter | 8–10 mm hoch |
| Reserve nach oben | etwa 11 mm für das Motor-HAT |

## Stand

Die Alu-Grundplatte ist entworfen, aber noch nicht gefertigt. Bis dahin hängt die Elektronik provisorisch im Frame.
