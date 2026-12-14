# Grundplatte und Frame

## Frame

Der Frame besteht aus MakerBeam-Profilen (10 × 10 mm, schwarz), etwa 80 mm breit und 304 mm lang, verbunden mit Eckwinkeln. Wir nutzen das Starter Kit vom RockBot und ein zusätzliches Premium Starter Kit, siehe [Stückliste](../BOM.md).

## Plexiglas im hinteren Drittel

Die Elektronik im hinteren Drittel ist mit rotem Plexiglas (3 mm) eingefasst, nach dem Vorbild unseres SML-Roboters. Vorher war ein grauer Kasten um den HAT geplant.

- Deckel und Rückwand (beginnt über USB und LAN)
- Trennwand mit Löchern für Kabel und einem seitlichen Schlitz für den Akkustecker
- je Seite eine obere und eine untere Scheibe mit Aussparungen für Dämpfer und Querlenker

| Teil | Zuschnitt (mm) | Anzahl |
|---|---|--:|
| Deckel | 65,6 × 97,8 | 1 |
| Seite oben | 34,8 × 90,6 | 2 |
| Seite unten | 49,5 × 90,6 | 2 |
| Rückwand | 65,6 × 73,8 | 1 |
| Trennwand | 65,6 × 96,8 | 1 |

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

### Fertigungsstand (14.12.2026)

Die Platte ist als gebogenes Blechteil bei JLCCNC bestellfertig vorbereitet: Aluminium 5052, 2 mm, U-Form aus Bodenplatte mit Vorder- und Rückwand (zwei Biegungen von 90°, Innenradius 2 mm), Außenmaße 304 × 80 × 56,5 mm.

- 10 Senkungen (90°, Ø 6,3 mm) für Senkkopfschrauben, gesenkt von der Innenseite. Alle anderen Löcher Ø 3,4 mm ohne Senkung.
- Lasergravur „DBG-Robots“ (etwa 71 × 9 mm) außen auf der Rückwand, zwischen den vier Wandlöchern.
- Die Frontplatte ist 6,5 mm höher als zuvor und trägt mittig den Not-Aus (Loch Ø 22,3 mm) über dem Kippschalter, siehe [Arm](07-arm.md).

Dateien in [cad/fertigung/](../cad/fertigung/): `Grundplatte_Alu5052_2mm.step`, die Zeichnung `Grundplatte_Alu5052_2mm.pdf` mit den Senkungen und die Gravur `Grundplatte_Beschriftung_Rueckwand.dxf`.

## Stand

Die Alu-Grundplatte ist entworfen und zur Fertigung vorbereitet, aber noch nicht gefertigt. Bis dahin hängt die Elektronik provisorisch im Frame.
