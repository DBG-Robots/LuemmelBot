# Sensorik und Sichtfeld

Der LümmelBot hat einen Livox Mid-360S und vier EduArt Minipanel mit TMF8829. Der Mid-360S ist noch nicht bestellt. Der LiDAR gibt die Karte und die Lokalisierung, die ToF-Sensoren decken den Boden ab, den der LiDAR nicht sieht. Wie viel jede Anordnung sieht, haben wir geometrisch ausgerechnet und in einer 3D-Ansicht dargestellt: [sichtfeld/](../sichtfeld/README.md).

## Sensoren

| Sensor | Anzahl | Einbau |
|---|--:|---|
| Livox Mid-360S | 1 | je nach Variante, siehe unten |
| EduArt Minipanel mit TMF8829 | 4 | links und rechts: genau zur Seite, 20° nach unten. Hinten: je etwa 30° schräg nach außen, 15° nach unten |

Einbaupositionen der ToF-Sensoren im CAD (mm, x ab Rahmenmitte, Boden bei y = 0): seitlich x = ±52, y = 145, z = 11; hinten x = ±30, y = 130, z = −92. Ihre Halter sind L-Winkel und ersetzen zugleich MakerBeam-Eckwinkel.

Der Mid-360S misst 65 × 65 × 60 mm und sieht 360° rundum, vertikal −7° bis +52°. Er braucht Wärmeableitung über Aluminium.

Der TMF8829 hat ein Sichtfeld von etwa 68° × 53° (horizontal × vertikal), bis zu 48 × 32 Messzonen und eine Reichweite bis 11 m. Im Modell rechnen wir mit 2 m. Er ist besser geeignet als der VL53L8CX (45° × 45°), der bei 15 cm Einbauhöhe am Boden nur etwa 0,75 m weit kommt. Die Boards sprechen CAN FD und hängen am Adapterboard.

## Kameras

Zwei USB-Kameras mit Weitwinkel- bzw. Fisheye-Objektiv:

| Kamera | Einbau |
|---|---|
| vorn | fest im Rahmen am Roboter |
| hinten | auf dem Arm, komplett verstellbar, dient als Rückfahrkamera |

Die Kameras sind provisorisch eingebaut und werden noch professionell integriert. Die Sichtfeld-Visualisierung rechnet ohne Arm und ohne Kameras.

### Frontkamera (im CAD eingebaut)

Als Frontkamera ist das 4-MP-Weitwinkelmodul eingeplant (Platine 32 × 32 mm, Löcher 28 × 28 mm). Die Linse sitzt bei x = −30, y = 72, z = 230 und blickt 20° nach unten. Ziel: Die Räder sollen im Bild zu sehen sein, das stimmt bisher nur in der Rechnung und nur, wenn die Kamera wirklich etwa 170° horizontal hat. Vor dem Drucken die Kamera an die Position halten und das Livebild prüfen.

Der gedruckte Kamerahalter (ein Teil, PETG, [STL](../cad/druckteile/Druckteil%20Kamerahalter%20Front.stl)) hängt mit 2 × M3 von unten (x = −50 und −10) an einem zusätzlichen 60-mm-MakerBeam direkt über der Kamera. Dafür sitzt der Eckwinkel dort 20 mm weiter hinten. Die Platine wird mit 4 × M2 von vorn auf 6-mm-Abstandshalter geschraubt (Kernloch 1,7 mm).

### Heckkamera am Arm (in Planung)

Die zweite Kamera sitzt am Ende des [Arms](07-arm.md). Im Modell ist es Kamera A (160°-Fischauge, 2560 × 1440, USB) mit gedrucktem Halter, bisher als Klotz aus geschätzten Maßen (49 × 50 × 46,5 mm mit Bügel). Das Gehäuse und der Bügel müssen noch mit dem Messschieber geprüft werden.

### Kameramodelle im CAD

Bestellt haben wir drei Kameras (15.07.2026, AliExpress). Im Fusion-Ordner „Electronics“ liegen sie als Platzhalter, Objektivachse +Z.

| Modell | Kamera | Maße im Modell (mm) | Herkunft der Maße |
|---|---|---|---|
| Kamera A | 160°-Fischauge, 1,8 mm, 2560 × 1440, USB | 49 × 50 × 46,5 mit Bügel, Gehäuse 40 × 40 × 22 | aus Produktfotos und ähnlichen Gehäusen geschätzt |
| Kamera B | Platinenkamera DSJ-2062-309 mit M12-Objektiv, USB 2.0 | Platine 38 × 38 × 1,6, Langlöcher auf 28 × 28, gesamt 25,8 tief | Zeichnung derselben Platinennummer, Objektivhöhe geschätzt |
| Kamera C | 4-MP-Weitwinkelmodul mit Mikrofon (Frontkamera) | Platine 32 × 32, Löcher 28 × 28, gesamt 30 tief | aus Produktfoto geschätzt |

Vor einem neuen Halter mit dem Messschieber prüfen: bei A Gehäuse und Bügel, bei B die Objektivhöhe, bei C Platine und Lochabstand.

## Zwei Varianten

Wir bauen beide Halterungen. Die Wettbewerbsvariante fährt in den RMRC-Läufen, die W-Seminar-Variante ist für Geländetests (Terra-Tests).

| | Wettbewerb | W-Seminar |
|---|---|---|
| Lage des LiDAR | oben auf dem Frame | kopfüber im Gerüst |
| Neigung | 20° nach vorn | waagrecht |
| Besonderheit | Schutzkäfig | Montagefläche 30 cm über dem Boden |
| Livox-Sichtfeld | −7° bis +52° vertikal | gespiegelt: −52° bis +7° |

### Halterung der Wettbewerbsvariante

- Der LiDAR sitzt vorn oben auf dem Frame, 20° nach vorn geneigt, auf einem gebogenen Alublech (Al 5052, 3 mm), das seitlich an die Profile geschraubt ist und die Wärme ableitet. Das Livox-Handbuch verlangt dafür mindestens 3 mm Metall und 10 000 mm² freie Fläche. Datei: [cad/fertigung/LiDAR-Blech_Alu5052_3mm.step](../cad/fertigung/LiDAR-Blech_Alu5052_3mm.step) (86 × 61,5 mm Grundfläche, Biegeteil). Vor der Bestellung ist noch zu prüfen, wie die Käfigschrauben zur Biegung liegen.
- Darüber sitzt ein Schutzkäfig aus drei geschwungenen PETG-Beinen, die sich über der Kuppel treffen (kein Ring, trapezförmiger Querschnitt, etwa 7 cm³). Er endet 3 mm hinter der Vorderkante der Räder, damit nichts über sie hinaussteht. STL: [Druckteil LiDAR Kaefig](../cad/druckteile/Druckteil%20LiDAR%20Kaefig.stl).
- Verworfen wurden Käfige aus Stäben mit Ring und Nabe (Optik) sowie ein Dreibein und höhere Bügel (wirkten wacklig, kein Platz für den Arm).

### Halterung der W-Seminar-Variante

Ein PETG-Gerüst (etwa 114 cm³) mit vier Beinen, oben ein Ring, unten je Seite eine Fußleiste an den oberen Profilen (je 3 × M3 seitlich, 2 × M3 von oben). Der LiDAR hängt mit 4 × M3 unter einer Alu-Kopfplatte (Ø 100 × 3 mm). Kanten sind noch nicht verrundet, die Festigkeit ist nicht berechnet. STL: [Gerüst W-Seminar](../cad/druckteile/Druckteil%20Geruest%20W-Seminar.stl).

Warum kopfüber: Ein Rover, der auf LiDAR setzt, bräuchte einen Sensor, der in normaler Lage den Boden sieht. Mit den vorhandenen Teilen lässt sich das nur kopfüber nachstellen. (Curiosity und Perseverance navigieren mit Stereokameras.)

Das Livox-Handbuch nennt für die kopfüber-Montage mindestens 50 cm Höhe der Montagefläche. Wir haben beim Livox-Support nachgefragt (Antwort vom 14.12.2026):

- Beide Lagen, 20° geneigt und kopfüber, sind zulässig und kommen bei anderen Kunden vor. Livox empfiehlt keine von beiden, wir sollen die prüfen, die zu unseren Anforderungen passt.
- Die 50-cm-Grenze gibt es nur, weil bei zu geringer Höhe der Boden das Sichtfeld verdeckt. 30 cm sind auch machbar. Abzuwägen ist zwischen Bodenabdeckung und gesamtem Sichtfeld.
- Dünne Streben im Sichtfeld, wie Käfig und Gerüst, sind kein Problem und bei Kunden üblich.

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
