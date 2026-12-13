# LümmelBot – Kontext für die Gesamtdoku

Faktensammlung (Stand 13.12.2026), keine fertige Doku. Grundlage für eine spätere Gesamtdokumentation, auch für die Website.

## Projekt
- Team DBG-Robots (Robotik-Wahlfach, Dietrich-Bonhoeffer-Gymnasium). Roboter: „LümmelBot“, für RoboCup Rescue (RMRC).
- Zweiter Zweck: Plattform für das W-Seminar des Projektleiters (LiDAR-SLAM, Terrainerkennung, Thema Mars-Rover).
- Für die Website: Mars-Rover / W-Seminar nur nach Freigabe des Projektleiters öffentlich, keine Erfolge erfinden (Regeln in der CLAUDE.md des Repos DBG-Webpage).

## CAD
- Fusion-Projekt „RMRC-Robot“, Top-Baugruppe `Robot`. Ordner: Chassis, Electronics, Frame, Test, Archiv.
- Koordinaten in `Robot` (mm): x quer (Frame -70 bis 10, Mitte -30), y hoch (Boden -20, obere Schienen 105 bis 115), z längs (vorne +, Frame -72 bis 232).
- Umschalten Wettbewerb / W-Seminar: Fusion-Skript „LiDAR umschalten“ (Umschalt+S).
- Keine Fusion-Konfigurationen benutzen (Initialisierungsfehler unter Linux/Wine).

## Mechanik
- Gesamtmaße laut CAD mit W-Seminar-Halterung: ca. 297 mm breit, 309 mm hoch, 396 mm lang.
- Rahmen: MakerBeam-Aluprofile 10 × 10 mm, ca. 80 mm breit, 304 mm lang, Eckwinkel.
- 6 Räder (Ø 112 mm), Radachsen bei z = -57, 80, 217; Radhüllkurve z = -113 bis 273.
- Einzelradaufhängung mit Doppelquerlenkern (schwarzes PETG) und 80-mm-Stoßdämpfern; 6 Motoren in Haltern aus rotem PLA.
- 4 durchgehende Stangen Ø 4 mm, 372 mm lang, 8 mm Überstand je Ende. Positionen (x, y): -65,2/68,5 · -65,2/10 · 5,2/68,5 · 5,2/10.
- 8 TPU-Kappen (schwarz, Ø 14, flache Stirn, Bohrung Ø 3,8 × 8, hält durch Reibung). Unten 15 mm lang (bündig mit den Rädern), oben 20 mm (5 mm über die Räder hinaus).
  - Grund: Hindernisse, die höher als die halben Räder sind, schafft der Roboter ohnehin nicht. Die oberen Kappen stoßen zuerst an, damit er nicht hochfährt und kippt.
  - Weichheit über wenig Infill (15–20 % Gyroid), nicht über Löcher.
- Frontplatte Alu (`Baseplate Loecher neu`): Ausschnitte im Dreieck: 11 mm rund bei (-47, 43), 6 mm rund bei (-13, 43), Wippschalter 17,2 × 12,7 mm (x -38,6 bis -21,4, y 17,65 bis 30,35).
- Plexiglas rot, 3 mm, im hinteren Drittel: Deckel, Rückwand (beginnt über USB/LAN), Trennwand (mit Löchern für Kabel und seitlichem Schlitz für den Batteriestecker), je Seite eine obere und untere Scheibe mit Aussparungen für Dämpfer und Querlenker. Vorbild: SML-Roboter („TinyBot“). Zuschnitte (mm): Deckel 65,6 × 97,8 · Seite oben 34,8 × 90,6 (2×) · Seite unten 49,5 × 90,6 (2×) · Rückwand 65,6 × 73,8 · Trennwand 65,6 × 96,8.
- Akku-Dummy 145,6 × 36 × 67,5 mm.
- Not-Aus (Pilztaster) auf eigener Alu-Platte 80 × 36 × 3 mm (rot eloxiert) auf den oberen Schienen, z = 122 bis 158. Weiter vorne als früher, damit der eingeklappte Arm vorbeikommt.
- Geplant, noch nicht im CAD: Servo-Roboterarm am Heck (dort saß der Spoiler), faltbar über die Oberseite, Schwerpunkt niedrig.

## Elektronik
- Raspberry Pi 5 mit HAT, Motorshields, Power-Management, Zusatzstromversorgung, Lüfter 25 mm (Baugruppe „Eduard Kinematics Kit“).
- Livox Mid-360S (LiDAR, 360° rundum, -7° bis +52°, 65 × 65 × 60 mm, braucht Wärmeableitung über Alu).
- 4 × EduArt Minipanel mit ams TMF8829 (ToF, bis 48 × 32 Zonen, Sichtfeld in der Simulation 68° × 53°). EduArt hat Sensoren in Aussicht gestellt.

| ToF | Richtung | nach unten | Position x/y/z (Boden y = 0) |
|---|---|---|---|
| links / rechts | zur Seite (90°) | 20° | ±52 / 145 / 11 |
| hinten links / rechts | ca. 30° schräg nach außen | 15° | ±30 / 130 / -92 |

Winkel im CAD nachgemessen. Die Halter sind L-Winkel und ersetzen zugleich MakerBeam-Eckwinkel.

## Kameras (bestellt am 15.07.2026 bei AliExpress, noch nicht im CAD)
Kein passendes 3D-Modell gefunden (Downloads-Ordner und Websuche), also selbst modellieren.

| Kamera | Bauform | Bekannt | Offen |
|---|---|---|---|
| 160° Fischauge, 1,8 mm, 4/5 MP, USB (Shop1987458) | kleines Metallgehäuse mit U-Haltebügel | 2560 × 1440, 30 fps | alle Maße |
| Platinenkamera „DSJ-2062-309“, USB 2.0 (SFK SECURITY) | nackte Platine mit M12-Objektiv, 4 Langlöcher | Platine 38 × 38 mm (laut Händlerliste gleicher Baureihe) | bestelltes Objektiv, Lochabstand, Höhe |
| 4-MP-Weitwinkelmodul, USB (SFK SECURITY) | nackte Platine mit großem Fischauge, 4 Löcher, Mikrofon | Objektiv 1,7, 1,8 oder 2,1 mm | bestellte Brennweite, alle Maße |

Vor dem Modellieren mit dem Messschieber messen: Platine, Lochabstand, Objektivdurchmesser und Gesamthöhe.

## LiDAR, Variante Wettbewerb (`LiDAR Halterung`)
- Vorne oben, 20° nach vorne geneigt.
- 3-mm-Alublech (Al 5052, rot eloxiert), seitlich an die Profile geschraubt, leitet die Wärme ab.
- Schutzkäfig: 3 organisch geschwungene PETG-Beine, die sich über der Kuppel treffen, ohne Ring; Querschnitt trapezförmig (7 mm radial, 3,5/1,4 mm breit), ca. 7 cm³. Endet 3 mm hinter der Vorderkante der Räder.

## LiDAR, Variante W-Seminar (`LiDAR Halterung W-Seminar`)
- Kopfüber, waagrecht, Montagefläche ca. 30 cm über dem Boden.
- Ein PETG-Gerüst (ca. 114 cm³): 4 geschwungene Beine, oben Ring, unten je Seite eine Fußleiste an den oberen Profilen (je 3 M3 seitlich, 2 M3 von oben).
- Alu-Kopfplatte Ø 100 × 3 mm, 4 M3 in den Ring; LiDAR mit 4 M3 darunter.
- Offen: Kanten nicht verrundet, Festigkeit nicht berechnet. Livox erlaubt kopfüber laut Handbuch erst ab 50 cm Höhe (bekannte Abweichung).
- Argument für die W-Arbeit: Ein Rover, der auf LiDAR setzt, bräuchte einen Sensor, der in normaler Lage den Boden sieht; mit den vorhandenen Mitteln ist das nur kopfüber nachstellbar. (Curiosity und Perseverance navigieren mit Stereokameras.)

## Sichtfeld-Simulation (dieser Ordner)

| Sektor, Boden bis 1 m | Wettbewerb LiDAR | Wettbewerb mit ToF | W-Seminar LiDAR | W-Seminar mit ToF |
|---|---|---|---|---|
| vorne | 69 % | 69 % | 87 % | 87 % |
| seitlich | 11 % | 81 % | 91 % | 95 % |
| hinten | 0 % | 93 % | 87 % | 93 % |
| gesamt | 22 % | 81 % | 89 % | 93 % |

- LiDAR rundum (Wand in 3 m, bis 1 m hoch): Wettbewerb 70 %, W-Seminar 59 %.
- Reine Geometrie mit Verdeckung durch den Roboter; ohne Scanmuster, Reflektivität, Störlicht und Arm. ToF-Reichweite 2 m angesetzt.
- `sichtfeld.html` (interaktiv, offline, Umschalter für beide Varianten), `mars-wettbewerb.html`, `mars-wseminar.html` (drehbare Mars-Szenen).
- Bilder: `bilder/mars-*.gif`, `bilder/mars-*.png`, `bilder/sichtfeld-*.png`.
- Neu bauen: `python3 build.py` (Quellen: `template.html`, `mars.template.html`, `sensoren.js`, `mesh.json`; three.js, MIT).

## Verlauf der Entscheidungen
- Elektronikschutz: grauer Kasten um den HAT → Plexiglasscheiben im Rahmen.
- LiDAR: oben geneigt (20°/30°) → kopfüber getestet (Mast, Dreibein, hoher Bügel) → für den Wettbewerb 20° mit Käfig (niedriger Schwerpunkt, Schutz beim Umfallen, Platz für den Arm), kopfüber nur für das W-Seminar.
- Käfig: Stäbe mit Ring und Nabe verworfen (Optik) → 3 organische Beine.
- Entfernt: Spoiler (Datei bleibt im Ordner Frame), Silikonbumper und alte Pi-Case (liegen in `Archiv`, Fusion lässt sie nicht löschen), ursprüngliche Grundplatte.
- Offen, Federn: Die Augen der Dämpfer sollten auf den Stangen sitzen. Im CAD reichen die sichtbaren Dämpfer von y = -3,3 bis 64,5, die obere Stange liegt bei 68,5. Vor der Doku am Modell prüfen.
- E-Mail an Livox (Frage 20° gegen kopfüber) liegt als Entwurf in Gmail, nicht abgeschickt.
- Generative Design nicht genutzt (nicht per Skript bedienbar), Halterungen von Hand modelliert.
