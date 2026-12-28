**English** | [Deutsch](README.de.md)

# CAD

The robot is designed in Autodesk Fusion; revised parts are modelled on top of the Fusion export.

| Folder | Contents |
|---|---|
| `druckteile/` | STL files of the printed parts, oriented for printing ([settings](#print-settings)) |
| `fertigung/` | Base plate and LiDAR carrier (bent aluminium), top plate of the W-Seminar variant, drawing and marking DXF |
| `herstellermodelle/` | Livox Mid-360S and its field of view (STEP) |

Complete assemblies are too large for this repository. Each [release](https://github.com/DBG-Robots/LuemmelBot/releases) contains the STEP assembly of both variants, competition and W-Seminar. The relocator board is documented in [PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator).

## Print settings

![All printed parts](../docs/bilder/druckteile.png)

The STL files are already rotated onto their print face; the number in the file name is the quantity. Masses are CAD estimates. TPU bores vary between spools, so check one bumper on a rod before printing four.

### Drivetrain and suspension

| Part | Qty | Material | Walls | Infill | g each |
|---|--:|---|--:|--:|--:|
| [Down stop](druckteile/ausfederpuffer_8x_TPU.stl) | 8 | TPU 95A | 3 | 40 % | <1 |
| [Motor housing left](druckteile/motorgehaeuse_links_3x_PLA.stl) | 3 | PLA | 4 | 40 % | 62 |
| [Motor housing right](druckteile/motorgehaeuse_rechts_3x_PLA.stl) | 3 | PLA | 4 | 40 % | 62 |
| [Upper wishbone](druckteile/querlenker_oben_6x_PETG.stl) | 6 | PETG | 6 | 100 % | 26 |
| [Lower wishbone](druckteile/querlenker_unten_6x_PETG.stl) | 6 | PETG | 6 | 100 % | 38 |
| [Wheel slider](druckteile/radgleiter_6x_PETG.stl) | 6 | PETG | 4 | 100 % | <1 |
| [Wheel cap](druckteile/radkappe_6x_TPU.stl) | 6 | TPU 95A | 4 | 100 % | 6 |
| [Rod sleeve 1.5 mm](druckteile/stangenclip_1_5mm_6x_PETG.stl) | 6 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 2.5 mm](druckteile/stangenclip_2_5mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 2 mm](druckteile/stangenclip_2mm_6x_PETG.stl) | 6 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 3.5 mm](druckteile/stangenclip_3_5mm_8x_PETG.stl) | 8 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 9.5 mm](druckteile/stangenclip_9_5mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 10 mm](druckteile/stangenclip_10mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 12.5 mm](druckteile/stangenclip_12_5mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 13 mm](druckteile/stangenclip_13mm_2x_PETG.stl) | 2 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 20 mm](druckteile/stangenclip_20mm_8x_PETG.stl) | 8 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 23 mm](druckteile/stangenclip_23mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 26 mm](druckteile/stangenclip_26mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |
| [Rod sleeve 30.7 mm](druckteile/stangenclip_30_7mm_4x_PETG.stl) | 4 | PETG | 4 | 100 % | <1 |

### Frame, sensors and protection

| Part | Qty | Material | Walls | Infill | g each |
|---|--:|---|--:|--:|--:|
| [Battery anchor](druckteile/akkuanker_2x_PETG.stl) | 2 | PETG | 6 | 100 % | 1 |
| [Battery yoke](druckteile/akkubuegel_2x_PETG.stl) | 2 | PETG | 5 | 60 % | 7 |
| [Battery tray](druckteile/akkuwanne_1x_PETG.stl) | 1 | PETG | 5 | 100 % | 109 |
| [Corner bumper rear left](druckteile/eckbogen_hinten_links_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Corner bumper rear right](druckteile/eckbogen_hinten_rechts_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Corner bumper front left](druckteile/eckbogen_vorn_links_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Corner bumper front right](druckteile/eckbogen_vorn_rechts_1x_TPU.stl) | 1 | TPU 95A | 4 | 100 % | 14 |
| [Top frame (W-Seminar variant only)](druckteile/geruest_wseminar_1x_PETG.stl) | 1 | PETG | 3 | 20 % |  |
| [Camera cable clip](druckteile/kabelclip_9x_PETG.stl) | 9 | PETG | 4 | 100 % | <1 |
| [LiDAR cage dome](druckteile/kaefig_krone_1x_TPU.stl) | 1 | TPU 95A | 2 | 12 % | 42 |
| [LiDAR cage arch, slot open at the top](druckteile/kaefig_rahmen_schlitz_oben_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 13 |
| [LiDAR cage arch, slot open at the bottom](druckteile/kaefig_rahmen_schlitz_unten_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 13 |
| [Front camera mount](druckteile/kamerahalter_front_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 10 |
| [Cover panel (if not acrylic)](druckteile/scheibe_deckel_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 13 |
| [Rear panel (if not acrylic)](druckteile/scheibe_rueckwand_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 17 |
| [Upper side panel right (if not acrylic)](druckteile/scheibe_seite_oben_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 11 |
| [Upper side panel battery side (if not acrylic)](druckteile/scheibe_seite_oben_akku_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 9 |
| [Lower side panel (if not acrylic)](druckteile/scheibe_seite_unten_2x_PLA.stl) | 2 | PLA | 4 | 100 % | 11 |
| [Divider panel (if not acrylic)](druckteile/scheibe_trennwand_1x_PLA.stl) | 1 | PLA | 4 | 100 % | 19 |
| [Shield carrier](druckteile/shield_traeger_2x_PETG.stl) | 2 | PETG | 4 | 40 % | 7 |
| [ToF mount rear left](druckteile/tofhalter_hinten_links_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 7 |
| [ToF mount rear right](druckteile/tofhalter_hinten_rechts_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 7 |
| [ToF mount left](druckteile/tofhalter_links_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 5 |
| [ToF mount right](druckteile/tofhalter_rechts_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 5 |

### Arm and gripper

| Part | Qty | Material | Walls | Infill | g each |
|---|--:|---|--:|--:|--:|
| [Gripper drive cover](druckteile/antriebsdeckel_1x_PETG.stl) | 1 | PETG | 3 | 100 % | 8 |
| [Arm cable clip](druckteile/armclip_5x_PETG.stl) | 5 | PETG | 4 | 100 % | <1 |
| [Arm base](druckteile/armsockel_1x_PETG.stl) | 1 | PETG | 4 | 100 % | 68 |
| [Left gripper neck](druckteile/backe_links_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 5 |
| [Right slider](druckteile/backe_rechts_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 10 |
| [Turntable](druckteile/drehkranz_1x_PETG.stl) | 1 | PETG | 4 | 40 % | 57 |
| [Turn pinion](druckteile/drehritzel_1x_PETG.stl) | 1 | PETG | 4 | 50 % | 17 |
| [Gripper bed](druckteile/greiferbett_1x_PETG.stl) | 1 | PETG | 4 | 50 % | 15 |
| [Gripper finger](druckteile/greiffinger_2x_PETG.stl) | 2 | PETG | 6 | 100 % | 2 |
| [Finger pad](druckteile/greifpolster_2x_TPU.stl) | 2 | TPU | 3 | 100 % | 2 |
| [Gripper pinion](druckteile/greifritzel_1x_PETG.stl) | 1 | PETG | 5 | 100 % | 2 |
| [Bearing retainer](druckteile/haltering_1x_PETG.stl) | 1 | PETG | 4 | 100 % | 5 |
| [Hand](druckteile/hand_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 21 |
| [Wrist](druckteile/handwurzel_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 41 |
| [Hub cap](druckteile/nabenkappe_1x_PETG.stl) | 1 | PETG | 4 | 60 % | 2 |
| [Upper arm](druckteile/oberarm_1x_PETG.stl) | 1 | PETG | 5 | 60 % | 63 |
| [Servo basket](druckteile/servokorb_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 14 |
| [Forearm](druckteile/unterarm_1x_PETG.stl) | 1 | PETG | 4 | 35 % | 26 |
| [Left slider](druckteile/zahnstange_links_1x_PETG.stl) | 1 | PETG | 6 | 100 % | 12 |

License: [CERN-OHL-P-2.0](LICENSE), except the manufacturer models.
