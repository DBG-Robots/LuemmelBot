# LümmelBot – Kontext für die Gesamtdoku

Faktensammlung (Stand 14.12.2026), keine fertige Doku. Grundlage für eine spätere Gesamtdokumentation, auch für die Website.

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
- Kamera-Arm am Heck (dort saß der Spoiler): 4 Servos, gedruckte Glieder, Kamera A am Ende. Seit 14.12.2026 im CAD, eingeklappt über der Oberseite.

## Elektronik
- Raspberry Pi 5 mit HAT, Motorshields, Power-Management, Zusatzstromversorgung, Lüfter 25 mm (Baugruppe „Eduard Kinematics Kit“).
- Livox Mid-360S (LiDAR, 360° rundum, -7° bis +52°, 65 × 65 × 60 mm, braucht Wärmeableitung über Alu).
- 4 × EduArt Minipanel mit ams TMF8829 (ToF, bis 48 × 32 Zonen, Sichtfeld in der Simulation 68° × 53°). EduArt hat Sensoren in Aussicht gestellt.

| ToF | Richtung | nach unten | Position x/y/z (Boden y = 0) |
|---|---|---|---|
| links / rechts | zur Seite (90°) | 20° | ±52 / 145 / 11 |
| hinten links / rechts | ca. 30° schräg nach außen | 15° | ±30 / 130 / -92 |

Winkel im CAD nachgemessen. Die Halter sind L-Winkel und ersetzen zugleich MakerBeam-Eckwinkel.

## Kameras (bestellt am 15.07.2026 bei AliExpress)
Als Platzhaltermodelle im Fusion-Ordner „Electronics“. Objektivachse = +Z.

Kamera C ist als Frontkamera in Robot eingebaut: Linse bei x = -30, y = 72, z = 230, 20° nach unten, auf dem gedruckten „Kamerahalter“ (ein Teil, PETG). Der Halter hängt mit 2 × M3 von unten (x = -50 und -10) am zusätzlichen 60-mm-MakerBeam direkt über der Kamera (z = 200 bis 210); der Eckwinkel dort sitzt dafür 20 mm weiter hinten; die Platine wird mit 4 × M2 von vorne in die Abstandshalter geschraubt (6 mm, Kernloch 1,7).
Räder im Bild nur, wenn die Kamera wirklich etwa 170° horizontal hat (gerendert, nicht an der echten Kamera geprüft). Vor dem Drucken an die Position halten und das Livebild prüfen.

| Datei | Kamera | Maße im Modell (mm) | Herkunft der Maße |
|---|---|---|---|
| Kamera A 160 Grad Gehaeuse | 160° Fischauge, 1,8 mm, 2560 × 1440, USB (Shop1987458) | 49 × 50 × 46,5 mit Bügel, Gehäuse 40 × 40 × 22 | aus Produktfotos und ähnlichen Gehäusen geschätzt |
| Kamera B DSJ-2062-309 | Platinenkamera M12, USB 2.0 (SFK SECURITY) | Platine 38 × 38 × 1,6, Langlöcher auf 28 × 28, gesamt 25,8 tief | Zeichnung derselben Platinennummer (mktechnic.com), Objektivhöhe geschätzt |
| Kamera C 4MP Fischauge | 4-MP-Weitwinkelmodul mit Mikrofon (SFK SECURITY) | Platine 32 × 32, Löcher 28 × 28, gesamt 30 tief | komplett aus Produktfoto geschätzt |

Vor einem Halter mit dem Messschieber prüfen: bei C Platine und Lochabstand, bei A Gehäuse und Bügel, bei B Objektivhöhe.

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

![Variante für das W-Seminar auf dem Mars: LiDAR kopfüber auf dem Gerüst](bilder/mars-wseminar.gif)

Variante für das W-Seminar auf dem Mars. Die Wettbewerbsvariante steht in der Haupt-README.

![CAD-Modell, ein Loch wandert durch die Hülle und zeigt die Elektronik](bilder/scan.gif)

Blick unter die Hülle (`scan.html`).

| Sektor, Boden bis 1 m | Wettbewerb LiDAR | Wettbewerb mit ToF | W-Seminar LiDAR | W-Seminar mit ToF |
|---|---|---|---|---|
| vorne | 69 % | 69 % | 87 % | 87 % |
| seitlich | 11 % | 81 % | 91 % | 95 % |
| hinten | 0 % | 93 % | 87 % | 93 % |
| gesamt | 22 % | 81 % | 89 % | 93 % |

- LiDAR rundum (Wand in 3 m, bis 1 m hoch): Wettbewerb 70 %, W-Seminar 59 %.
- Reine Geometrie mit Verdeckung durch den Roboter; ohne Scanmuster, Reflektivität, Störlicht und Arm. ToF-Reichweite 2 m angesetzt.
- `sichtfeld.html` (interaktiv, offline, Umschalter für beide Varianten), `mars-wettbewerb.html`, `mars-wseminar.html` (drehbare Mars-Szenen).
- Bilder: `bilder/mars-*.gif`, `bilder/mars-*.png` (Stand 14.12.2026, mit Arm), `bilder/sichtfeld-*.png`.
- Neu bauen: `python3 build.py` (Quellen: `template.html`, `mars.template.html`, `sensoren.js`, `mesh.json`; three.js, MIT).
- `explosion.html`: der Roboter fährt in seine Teile auseinander (Regler, Abspielen). `roentgen.html`: eine flüssige Röhre schneidet sich mit der Maus durch Rahmen, Platten und Räder bis zur Elektronik. `scan.html`: der Roboter schwenkt langsam hin und her, ein Röntgen-Loch wischt wie ein Mauszeiger von links nach rechts durch die Hülle (mit der Maus selbst steuerbar) (`?ohne` blendet den Titel aus, `bilder/scan.gif` ist eine Runde davon). Alle drei brauchen eine Grafikkarte; ohne sie (z. B. headless ohne GPU) ist die Röntgenansicht sehr langsam.

### Neue CAD-Version übernehmen
1. In Fusion die Baugruppe `Robot` zweimal als binäre STL exportieren (mm): einmal mit „LiDAR umschalten“ auf Wettbewerb, einmal auf W-Seminar.
2. `python3 modell_aktualisieren.py Robot_Wettbewerb.stl Robot_W-Seminar.stl` baut `mesh.json` neu. STL hat keine Farben: Jedes Teil erbt die Farbe, die an derselben Stelle im bisherigen `mesh.json` lag. Was bisher nur zu einer Variante gehörte (LiDAR-Blech, Käfig, Gerüst), bleibt dort, auch wenn es in beiden Exporten sichtbar war. Das alte Modell bleibt als `mesh-vorher.json`.
3. Teile, die es vorher nicht gab, listet das Skript unter „Neue Teile“. Steht dort „KEINE REGEL“, in `farben-regeln.json` einen Eintrag ergänzen (Kasten um die Teilmitte, optional Größe, Farbe, Variante) und Schritt 2 mit `--vorlage mesh-vorher.json` wiederholen.
4. `python3 build.py` (Sichtfeld und Mars-Szenen) und `python3 vorschau.py` (Explosion, Röntgen, Scan).
5. GIFs: Mars-Szene mit `?winkel=` bzw. `window.drehe(grad)` pro Bild rendern (headless Chromium mit `--use-angle=gl-egl`, 72 Bilder à 5°).

## Verlauf der Entscheidungen
- Elektronikschutz: grauer Kasten um den HAT → Plexiglasscheiben im Rahmen.
- LiDAR: oben geneigt (20°/30°) → kopfüber getestet (Mast, Dreibein, hoher Bügel) → für den Wettbewerb 20° mit Käfig (niedriger Schwerpunkt, Schutz beim Umfallen, Platz für den Arm), kopfüber nur für das W-Seminar.
- Käfig: Stäbe mit Ring und Nabe verworfen (Optik) → 3 organische Beine.
- Entfernt: Spoiler (Datei bleibt im Ordner Frame), Silikonbumper und alte Pi-Case (liegen in `Archiv`, Fusion lässt sie nicht löschen), ursprüngliche Grundplatte.
- Aufhängung (im CAD gemessen): Querlenker oben und unten je 60 mm, parallel, 59 mm Abstand. Dämpfer 70 mm Auge zu Auge, ca. 17° schräg; oberes Auge auf der oberen Stange, unteres auf einer M3-Schraube 21 mm neben dem unteren Drehpunkt (Übersetzung Dämpfer/Rad ca. 0,29). Zwei Dämpfer je Rad.
- E-Mail an Livox (Frage 20° gegen kopfüber) liegt als Entwurf in Gmail, nicht abgeschickt.
- Generative Design nicht genutzt (nicht per Skript bedienbar), Halterungen von Hand modelliert.

## Elektronikpaket im CAD (13.12.2026)
- In Robot steckt „Eduard Kinematics Kit vereinfacht“ (Ordner Electronics): wie das Original, aber ohne Kupferlagen (4751 Körper weniger) und ohne den Spannungswandler UWS-Q12 auf der obersten Platine (nur für zusätzliche Spannungen, stand einem Arm im Weg) und ohne den Deckel auf dem 12-V-Stecker daneben. Die Originaldatei ist unverändert.
- Aktuelles Relocator-Board mit Bestückungsdruck: „PI5-HAT-relocator 2026-12-11“ (Ordner Electronics, KiCad-Stand d0fb70c), noch nicht in den Stapel eingebaut.

## CAD-Exporte (Ordner cad/)
- Je Variante (Wettbewerb, W-Seminar) STEP, f3z und STL, dazu Druckteil-STL (Bumper oben/unten, LiDAR-Käfig, W-Seminar-Gerüst, Kamerahalter).
- Die Gesamtmodelle sind vom 13.12., 03 Uhr: noch mit altem Elektronikpaket samt Wandler und mit dem alten Kamerahalter samt Balken weiter hinten. Das Druckteil „Kamerahalter Front“ ist aktuell.
