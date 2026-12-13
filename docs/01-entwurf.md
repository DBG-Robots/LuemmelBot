# Entwurf und Entscheidungen

## Ausgangspunkt: der RockBot

Der RockBot hatte ein Rocker-Bogie-Fahrwerk. Auf den German Open 2026 in Köln haben wir gemerkt:

- Der Roboter war zu breit für den Parcours.
- Mehrere Bauteile brachen häufig, vor allem die Differential- und Radhalterungen.
- Andere Teams hatten das Rocker-Bogie-Fahrwerk wegen der hohen Komplexität schon aufgegeben.

Deshalb haben wir uns für ein einfacheres Fahrwerk entschieden: sechs Räder, jedes an einem Doppelquerlenker, ohne Lenkung.

## Doppelquerlenker neben dem Frame

Bei den meisten Teams sitzt die Aufhängung unter dem Frame. Wir setzen sie daneben:

- Der Schwerpunkt wird niedriger, der Roboter sollte stabiler fahren.
- Der Preis ist Breite: Die Liga erlaubt 300 mm, und die Aufhängung nimmt davon außen etwas weg. Der Frame bleibt dadurch schmal, und der obere Teil des Raspberry-Pi-HATs passte nicht mehr hinein. Dafür gibt es die [Relocator-Platine](04-elektronik.md).

## Teile vom RockBot übernommen

Motoren und Getriebe, Räder, Raspberry Pi und die EduArt-Elektronik stammen vom RockBot. Details und Preise stehen in der [Stückliste](../BOM.md).

## Gebaut in neun Tagen

Der LümmelBot ist auf der Consumenta 2026 (31.10.–08.11.2026) aus Entwürfen und vorab gedruckten Chassis-Teilen entstanden. Er fuhr, war aber noch nicht wettbewerbssicher: Das Oberteil des HATs, Not-Aus, Ladebuchse und Schalter hingen mit Kabelbindern im Frame. Am letzten Wettbewerbstag sind wir drei Läufe gefahren, andere Teams fuhren zweistellig viele pro Tag. Das war der Preis der knappen Vorbereitung.

## Zwei Sensorvarianten

Wir bauen zwei Halterungen für den LiDAR und drucken beide: Die Wettbewerbsvariante für die RMRC-Läufe, die kopfüber montierte Variante für Geländetests. Siehe [Sensorik](05-sensorik.md).
