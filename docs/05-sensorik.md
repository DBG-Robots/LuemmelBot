# Sensorik und Sichtfeld

Der LümmelBot hat einen Livox Mid-360S und vier EduArt Minipanel mit TMF8829. Der Mid-360S ist noch nicht bestellt. Der LiDAR gibt die Karte und die Lokalisierung, die ToF-Sensoren decken den Boden ab, den der LiDAR nicht sieht. Wie viel jede Anordnung sieht, haben wir geometrisch ausgerechnet und in einer 3D-Ansicht dargestellt: [sichtfeld/](../sichtfeld/README.md).

## Sensoren

| Sensor | Anzahl | Einbau |
|---|--:|---|
| Livox Mid-360S | 1 | je nach Variante, siehe unten |
| EduArt Minipanel mit TMF8829 | 4 | links und rechts: genau zur Seite, 20° nach unten. Hinten: je etwa 30° schräg nach außen, 15° nach unten |

Der TMF8829 hat ein Sichtfeld von etwa 68° × 53° (horizontal × vertikal), bis zu 48 × 32 Messzonen und eine Reichweite bis 11 m. Im Modell rechnen wir mit 2 m. Er ist besser geeignet als der VL53L8CX (45° × 45°), der bei 15 cm Einbauhöhe am Boden nur etwa 0,75 m weit kommt. Die Boards sprechen CAN FD und hängen am Adapterboard.

## Kameras

Zwei USB-Kameras mit Weitwinkel- bzw. Fisheye-Objektiv:

| Kamera | Einbau |
|---|---|
| vorn | fest im Rahmen am Roboter |
| hinten | auf dem Arm, komplett verstellbar, dient als Rückfahrkamera |

Die Kameras sind provisorisch eingebaut und werden noch professionell integriert. Die Kamera auf dem Arm entsteht mit dem Arm. Die Sichtfeld-Visualisierung rechnet ohne Arm und ohne Kameras.

## Zwei Varianten

Wir bauen beide Halterungen. Die Wettbewerbsvariante fährt in den RMRC-Läufen, die W-Seminar-Variante ist für Geländetests (Terra-Tests).

| | Wettbewerb | W-Seminar |
|---|---|---|
| Lage des LiDAR | oben auf dem Frame | kopfüber im Gerüst |
| Neigung | 20° nach vorn | waagrecht |
| Besonderheit | Schutzkäfig | Montagefläche 30 cm über dem Boden |
| Livox-Sichtfeld | −7° bis +52° vertikal | gespiegelt: −52° bis +7° |

Das Livox-Handbuch nennt für die kopfüber-Montage mindestens 50 cm Höhe der Montagefläche. Die 30 cm der W-Seminar-Halterung sind mit Livox abgesprochen.

## Warum der LiDAR allein nicht reicht

Der Mid-360 sieht vertikal nur −7° bis +52°. Geneigt nach vorn sieht er vorn viel vom Boden, aber hinten und seitlich kaum etwas. Die Unterkante seines Sichtfelds liegt etwa bei −7° − Neigung · cos(Winkel zur Fahrtrichtung): vorn sinkt sie, seitlich bleibt sie bei −7°, hinten steigt sie über den Horizont.

Eine frühe Rechnung für 0,5 m Montagehöhe und 25° Neigung ergab: hinten sieht der LiDAR in einem Sektor von etwa 147° nie Boden, seitlich erst ab ungefähr 3,7 m. Beim Vorwärtsfahren landen Seiten und Rückraum aus früheren Scans in der Karte. Unbekannt bleibt der Boden nach dem Drehen auf der Stelle und beim Rückwärtsfahren.

Vier TMF8829 decken diesen Bereich ab: Bei 15 cm Einbauhöhe und nach unten geneigt sehen sie den Boden von etwa 10 cm bis rund 2,6 m. Nach hinten braucht es drei Sensoren (147° ÷ 68°), für den Rundumbereich bis 2 m vier.

## Zahlen aus der Visualisierung

Sichtbarer ebener Boden bis 1 m ab Robotermitte (reine Geometrie mit Verdeckung durch den Roboter, ohne Scanmuster, Reflektivität und Störlicht, ToF-Reichweite 2 m, ohne Arm):

| Sektor | Wettbewerb, nur LiDAR | Wettbewerb, mit ToF | W-Seminar, nur LiDAR | W-Seminar, mit ToF |
|---|--:|--:|--:|--:|
| vorne | 69 % | 69 % | 87 % | 87 % |
| seitlich | 11 % | 81 % | 91 % | 95 % |
| hinten | 0 % | 93 % | 87 % | 93 % |
| gesamt | 22 % | 81 % | 89 % | 93 % |

Rundum sieht der LiDAR eine Wand in 3 m Abstand bis 1 m Höhe zu 70 % (Wettbewerb) bzw. 59 % (W-Seminar).

Die Sichtfelder in der Marsumgebung: LiDAR in Cyan, ToF-Sensoren in Orange.

**Wettbewerb**

![Sichtfeld der Wettbewerbsvariante in der Marsumgebung](../sichtfeld/bilder/mars-wettbewerb.gif)

**W-Seminar**

![Sichtfeld der W-Seminar-Variante in der Marsumgebung](../sichtfeld/bilder/mars-wseminar.gif)

Die Bodenabdeckung (Cyan nur LiDAR, Orange nur ToF, Grün beide) zeigt die interaktive Ansicht [sichtfeld.html](../sichtfeld/sichtfeld.html), siehe [sichtfeld/](../sichtfeld/README.md).

## Was die Varianten bedeuten

- **Wettbewerb:** Der LiDAR sieht vorn gut, seitlich und hinten fast nichts. Ohne ToF-Sensoren ist nur ein Fünftel des Bodens in 1 m Umkreis sichtbar, mit ihnen vier Fünftel. Die ToF-Sensoren sind hier keine Zugabe, sondern nötig.
- **W-Seminar:** Der kopfüber montierte LiDAR sieht den Boden fast rundum, die ToF-Sensoren verbessern vor allem den Nahbereich. Dafür liegen die Punkte fast nur auf dem Boden, und nach oben sieht der LiDAR nur noch 7°. Das Terrain beim Test sollte also nicht zu eben sein, sonst hat die Scan-Zuordnung wenig Halt. Die eingebaute IMU steht kopf, die 180°-Drehung gehört in die Extrinsics.
