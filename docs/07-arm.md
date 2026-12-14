# Kamera-Arm

Der Arm ist ein Entwurf (Stand 14.12.2026, seit diesem Tag im CAD), noch nichts davon ist gedruckt oder gebaut. Er soll am Heck sitzen, dort wo vorher ein Spoiler vorgesehen war, und eine Kamera tragen, die man vom Roboter aus frei ausrichten kann. Eingeklappt liegt er über dem Deck, ausgeklappt schaut die Kamera über den Roboter oder nach hinten.

![CAD-Entwurf mit ausgestrecktem Arm, Rendering aus Fusion](bilder/cad-arm-ausgefahren.webp)

Der blaue Kasten am Ende steht für die Kamera.

![Erste Skizze des Arms mit den Stellungen](bilder/arm-entwurf.png)

## Aufbau

| | |
|---|---|
| Achsen | 4: Drehen (Basis), Schulter, Ellbogen, Handgelenk (Neigen) |
| Servos | 4 × Feetech STS3215, 12 V, Bus-Servo, 30 kg·cm, 55 g, Gehäuse 45,4 × 24,8 × 31,8 mm |
| Glieder | Oberarm 168 mm, Unterarm 87 mm, gedruckt (PETG) |
| Drehachse | Lager 6808 (40 × 52 × 7 mm), Antrieb 20 Z : Zwischenrad 30 Z : Drehteller 60 Z (Übersetzung 1:3, Modul 1,25) |
| Antriebsservo | hängt vor der Elektronikbox im Frame, Welle nach oben, 87,5 mm vor der Drehachse |
| Kamera | Kamera A (160°-Fischauge, siehe [Sensorik](05-sensorik.md)), im Modell noch ein Klotz mit Bügel |

Die Servo-Scheiben werden mit 4 × M3 im Quadrat (9,8 × 9,8 mm) befestigt, die Gehäuse mit M2-Schrauben in die vorhandenen Löcher. Das Servo-Modell stammt aus dem Projekt [SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) von TheRobotStudio.

## Gewicht der gedruckten Teile

Gerechnet aus dem CAD, voll gefüllt, PETG:

| Teil | g |
|---|--:|
| Sockel | 77 |
| Drehteller | 32 |
| Oberarm | 65 |
| Unterarm | 49 |
| Kamerahalter | 20 |
| Zwischenrad | 10 |
| Ritzel | 4 |
| Deckel, Scheibe | je 1 |

Die STL-Dateien liegen in [cad/druckteile/](../cad/druckteile/).

## Maße im Roboter

- Eingeklappt: höchster Punkt 63 mm über dem Deck (y = 178 im Roboterkoordinatensystem), vorne bis z = 140.
- Inspektionsstellung: höchster Punkt y = 297, vorne bis z = 226.
- Drehen geht rundum frei, wenn der Oberarm bei 50° oder 75° steht. Flacher stößt der Arm an den LiDAR-Käfig, eingeklappt an die seitlichen ToF-Halter. Der Antrieb ist beim Drehen nie im Weg.
- Die Kollisionsprüfung lief im CAD (Open Cascade) ohne Treffer. Eingesetzt ist der Arm in der Hauptbaugruppe und in der Variante mit 52-mm-Lenkern.

## Not-Aus

Der Not-Aus sitzt mittig auf der Frontplatte über dem Kippschalter (Loch Ø 22,3 mm). Die Platte ist dafür 6,5 mm höher, das 11er- und das 6er-Loch sind nach außen gerückt. Die frühere Lösung, den Not-Aus auf einer eigenen Platte hinter dem LiDAR zu montieren, entfällt damit.

## Offen

- Erst ein Gelenk probedrucken: Sitz der Scheiben, M2-Löcher, Einschieben des Servos.
- Montagereihenfolge der geklemmten Servos und Kabelweg durch die Gelenke.
- Kameraschrauben fehlen im Modell, Kamera A muss noch gewogen werden.
- Stromaufnahme der Servos im Datenblatt prüfen.
- Die Anschläge der Gelenke sind im Modell nicht eingebaut.
