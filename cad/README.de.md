[English](README.md) | **Deutsch**

# CAD

Der Roboter ist in Autodesk Fusion konstruiert; überarbeitete Teile sind auf dem Fusion-Export aufgebaut.

| Ordner | Inhalt |
|---|---|
| `druckteile/` | STL der gedruckten Teile, zum Drucken ausgerichtet ([Einstellungen](#druckeinstellungen)) |
| `fertigung/` | Grundplatte und LiDAR-Träger (gebogenes Aluminium), Kopfplatte der W-Seminar-Variante, Zeichnung und Markier-DXF |
| `herstellermodelle/` | Livox Mid-360S und sein Sichtfeld (STEP) |

Die Gesamtmodelle sind zu groß für das Repository. Jedes [Release](https://github.com/DBG-Robots/LuemmelBot/releases) enthält die STEP-Baugruppe beider Varianten, Wettbewerb und W-Seminar. Die Relocator-Platine ist in [PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator) dokumentiert.

## Druckeinstellungen

![Alle Druckteile](../docs/bilder/druckteile.png)

Die STL-Dateien liegen schon auf ihrer Druckfläche, die Zahl im Dateinamen ist die Stückzahl. Massen sind CAD-Schätzungen. TPU-Bohrungen fallen je nach Spule verschieden aus, daher vor dem Druck aller vier Eckbögen einen auf der Stange prüfen.

### Antrieb und Fahrwerk

| Teil | Anzahl | Material | Wände | Füllung | g je Stück |
|---|--:|---|--:|--:|--:|
| [Ausfederpuffer](druckteile/ausfederpuffer_8x_TPU.stl) | 8 | TPU 95A | 3 | 40 % | <1 |
| [Motorgehäuse links](druckteile/motorgehaeuse_links_3x_PLA.stl) | 3 | PLA | 4 | 40 % | 62 |
| [Motorgehäuse rechts](druckteile/motorgehaeuse_rechts_3x_PLA.stl) | 3 | PLA | 4 | 40 % | 62 |
| [Querlenker oben](druckteile/querlenker_oben_6x_PETG.stl) | 6 | PETG | 6 | 100 % | 26 |
| [Querlenker unten](druckteile/querlenker_unten_6x_PETG.stl) | 6 | PETG | 6 | 100 % | 38 |
| [Radgleiter](druckteile/radgleiter_6x_PETG.stl) | 6 | PETG | 4 | 100 % | <1 |
| [Radkappe](druckteile/radkappe_6x_TPU.stl) | 6 | TPU 95A | 4 | 100 % | 6 |
| [Stangenhülse 1,5 mm](druckteile/stangenclip_1_5mm_6x_PETG.stl) | 6 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 2,5 mm](druckteile/stangenclip_2_5mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 2 mm](druckteile/stangenclip_2mm_6x_PETG.stl) | 6 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 3,5 mm](druckteile/stangenclip_3_5mm_8x_PETG.stl) | 8 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 9,5 mm](druckteile/stangenclip_9_5mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 10 mm](druckteile/stangenclip_10mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 12,5 mm](druckteile/stangenclip_12_5mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 13 mm](druckteile/stangenclip_13mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 20 mm](druckteile/stangenclip_20mm_8x_PETG.stl) | 8 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 23 mm](druckteile/stangenclip_23mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 26 mm](druckteile/stangenclip_26mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |
| [Stangenhülse 30,7 mm](druckteile/stangenclip_30_7mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |

### Rahmen, Sensoren und Schutz

| Teil | Anzahl | Material | Wände | Füllung | g je Stück |
|---|--:|---|--:|--:|--:|
| [Akkuanker](druckteile/akkuanker_2x_PETG.stl) | 2 | PETG | 6 | 100 % | 1 |
| [Akkubügel](druckteile/akkubuegel_2x_PETG.stl) | 2 | PETG | 5 | 60 % | 7 |
| [Akkuwanne](druckteile/akkuwanne_1x_PETG.stl) | 1 | PETG | 5 | 100 % | 109 |
| [Eckbogen hinten links](druckteile/eckbogen_hinten_links_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Eckbogen hinten rechts](druckteile/eckbogen_hinten_rechts_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Eckbogen vorn links](druckteile/eckbogen_vorn_links_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Eckbogen vorn rechts](druckteile/eckbogen_vorn_rechts_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Dachgerüst (nur W-Seminar-Variante)](druckteile/geruest_wseminar_1x_PETG.stl) | 1 | PETG | 3 | 20 % |  |
| [Kameraleitungs-Clip](druckteile/kabelclip_9x_PETG.stl) | 9 | PETG | 4 | 100 % | <1 |
| [LiDAR-Käfigkuppel](druckteile/kaefig_krone_1x_TPU.stl) | 1 | TPU 95A | 2 | 12 % | 42 |
| [LiDAR-Käfigbogen, Schlitz oben](druckteile/kaefig_rahmen_schlitz_oben_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 13 |
| [LiDAR-Käfigbogen, Schlitz unten](druckteile/kaefig_rahmen_schlitz_unten_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 13 |
| [Halter Frontkamera](druckteile/kamerahalter_front_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 10 |
| [Deckscheibe (falls nicht aus Acryl)](druckteile/scheibe_deckel_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 13 |
| [Heckscheibe (falls nicht aus Acryl)](druckteile/scheibe_rueckwand_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 17 |
| [Seitenscheibe oben rechts (falls nicht aus Acryl)](druckteile/scheibe_seite_oben_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 11 |
| [Seitenscheibe oben Akkuseite (falls nicht aus Acryl)](druckteile/scheibe_seite_oben_akku_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 9 |
| [Seitenscheibe unten (falls nicht aus Acryl)](druckteile/scheibe_seite_unten_2x_PLA.stl) | 2 | PLA | 4 | 100 % | 11 |
| [Trennwand (falls nicht aus Acryl)](druckteile/scheibe_trennwand_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 19 |
| [Shield-Träger](druckteile/shield_traeger_2x_PETG.stl) | 2 | PETG | 4 | 40 % | 7 |
| [ToF-Halter hinten links](druckteile/tofhalter_hinten_links_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 7 |
| [ToF-Halter hinten rechts](druckteile/tofhalter_hinten_rechts_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 7 |
| [ToF-Halter links](druckteile/tofhalter_links_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 5 |
| [ToF-Halter rechts](druckteile/tofhalter_rechts_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 5 |

### Arm und Greifer

| Teil | Anzahl | Material | Wände | Füllung | g je Stück |
|---|--:|---|--:|--:|--:|
| [Antriebsdeckel Greifer](druckteile/antriebsdeckel_1x_PETG.stl) | 1 | PETG | 3 | 100 % | 8 |
| [Kabelclip Arm](druckteile/armclip_5x_PETG.stl) | 5 | PETG | 4 | 100 % | <1 |
| [Armsockel](druckteile/armsockel_1x_PETG.stl) | 1 | PETG | 4 | 100 % | 68 |
| [Greiferhals links](druckteile/backe_links_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 5 |
| [Schieber rechts](druckteile/backe_rechts_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 10 |
| [Drehkranz](druckteile/drehkranz_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 57 |
| [Drehritzel](druckteile/drehritzel_1x_PETG.stl) | 1 | PETG | 4 | 50 % | 17 |
| [Greiferbett](druckteile/greiferbett_1x_PETG.stl) | 1 | PETG | 4 | 50 % | 15 |
| [Greiffinger](druckteile/greiffinger_2x_PETG.stl) | 2 | PETG | 6 | 100 % | 2 |
| [Fingerpolster](druckteile/greifpolster_2x_TPU.stl) | 2 | TPU | 3 | 100 % | 2 |
| [Greifritzel](druckteile/greifritzel_1x_PETG.stl) | 1 | PETG | 5 | 100 % | 2 |
| [Haltering](druckteile/haltering_1x_PETG.stl) | 1 | PETG | 4 | 100 % | 5 |
| [Hand](druckteile/hand_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 21 |
| [Handwurzel](druckteile/handwurzel_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 41 |
| [Nabenkappe](druckteile/nabenkappe_1x_PETG.stl) | 1 | PETG | 4 | 60 % | 2 |
| [Oberarm](druckteile/oberarm_1x_PETG.stl) | 1 | PETG | 5 | 60 % | 63 |
| [Servokorb](druckteile/servokorb_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 14 |
| [Unterarm](druckteile/unterarm_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 26 |
| [Schieber links](druckteile/zahnstange_links_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 12 |

Lizenz: [CERN-OHL-P-2.0](LICENSE), ausgenommen die Herstellermodelle.
