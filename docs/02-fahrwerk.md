# Fahrwerk

30 × 40 × 20 cm, sechs Räder, keine Lenkung.

## Aufhängung

- Pro Rad ein Doppelquerlenker (Double Wishbone), neben dem Frame montiert. Querlenker aus schwarzem PETG, Motorhalter aus rotem PLA.
- Pro Rad zwei Öl-Stoßdämpfer, 80 mm, Eye-to-Eye, am Querlenker befestigt (AXSPEED, Variante 80 mm rot, 12 Stück, siehe [Stückliste](../BOM.md)).
- Die Dämpfer nehmen nur Axiallast auf, keine Querkräfte.
- Montagewinkel der Dämpfer: etwa 30° zum Boden.
- Anlenkpunkte am Querlenker: Schulterschrauben. Gekaufte Kleinteile wie Wellen, Klemmringe und Muttern stehen in der [Stückliste](../BOM.md).

## Federn

| | |
|---|---|
| Kraft bei nahezu voller Kompression | 1500–1700 g (Messung nahe Blockmaß, oberer Schätzwert) |
| Federweg | 20 mm |
| Federrate (berechnet) | etwa 75–85 g/mm |

Die tatsächliche Rate im normalen Betrieb ist vermutlich etwas niedriger.

## Gewichtsbudget

| | |
|---|---|
| Trockenbau ohne Greifarm (grobe Schätzung) | 3,6–5,6 kg |
| Realistische Traglast der Federung (40–60 % der Maximalkraft, mit Restfederweg) | 4–6 kg |
| Absolutes Maximum (Federn auf Block) | 9–10 kg |

## Räder und Naben

Räder: Pentagramm-Felgen mit Reifen, 17 mm Sechskant (vom RockBot). Dazu 17-mm-Radnaben mit Sechskant, die wir neu gekauft haben.

## Motorhalterung

- Faulhaber-Motor mit fünf Gewindelöchern an der Stirnseite.
- Eine dünne Metallplatte wird mit zwei Schrauben am Motor befestigt. Der Motor sitzt im Gehäuserohr nur mit Presssitz zur radialen Führung.
- Das Drehmoment läuft formschlüssig über die Schrauben. Ein Clamshell-Gehäuse ist nicht nötig.
- Die Presspassung eng wählen, weil der Motor hinten als Kragarm sitzt.

## Stangen und Bumper-Kappen

Vier durchgehende Stangen (Ø 4 mm, 372 mm lang) stehen an jedem Ende 8 mm über. Positionen (x / y in mm, Koordinaten wie in [cad/](../cad/README.md)): −65,2 / 68,5, −65,2 / 10, 5,2 / 68,5 und 5,2 / 10.

Auf den Enden stecken acht Kappen aus schwarzem TPU (Ø 14 mm, flache Stirn, Bohrung Ø 3,8 × 8 mm, halten durch Reibung):

- unten 15 mm lang, bündig mit den Rädern,
- oben 20 mm lang, 5 mm über die Räder hinaus. Hindernisse über halber Radhöhe schafft der Roboter ohnehin nicht. Die oberen Kappen stoßen deshalb zuerst an, damit er nicht hochfährt und kippt.

Weich werden die Kappen über wenig Füllung (15–20 % Gyroid), nicht über Löcher. STL: [oben](../cad/druckteile/Druckteil%20Bumper%20Kappe%20oben.stl), [unten](../cad/druckteile/Druckteil%20Bumper%20Kappe%20unten.stl).

## Maße im CAD

| | |
|---|---|
| Räder | 6 × Ø 112 mm, Achsen bei z = −57, 80 und 217 mm, Hüllkurve z = −113 bis 273 mm |
| Gesamtmaße mit W-Seminar-Halterung | etwa 297 mm breit, 309 mm hoch, 396 mm lang |
| Querlenker | oben und unten je 60 mm, parallel, 59 mm Abstand |
| Dämpfer im Modell | 70 mm Auge zu Auge in der gezeichneten Lage, etwa 17° schräg. Oberes Auge auf der oberen Stange, unteres auf einer M3-Schraube 21 mm neben dem unteren Drehpunkt. Übersetzung Dämpfer zu Rad etwa 0,29 |

Gekauft sind die 80-mm-Dämpfer (Bestellung vom 15.07.2026). Im Modell beträgt der Augenabstand 70 mm. Ob das Modell eingefedert ist oder ein kürzerer Dämpfer gezeichnet wurde, ist noch zu prüfen. Auch der Winkel ist offen: geplant waren etwa 30°, im Modell sind es etwa 17°.
