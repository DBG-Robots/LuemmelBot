# Build instructions

Parts are listed in the [bill of materials](../../BOM.md). Aluminium parts are in `cad/fertigung/`, printed parts in `cad/druckteile/`.

## Print settings

The STL files are already rotated onto their print face. The number in the file name is the quantity. Masses are CAD estimates.

### Chassis

| File (in `cad/druckteile/`) | Part | Qty | Material | Walls | Infill | g each |
|---|---|--:|---|--:|--:|--:|
| ausfederpuffer_8x_TPU.stl | Down stop | 8 | TPU 95A | 3 | 40 % | <1 |
| eckbogen_vorn_links_1x_TPU.stl | Corner bumper front left | 1 | TPU 95A | 4 | 100 % | 14 |
| eckbogen_vorn_rechts_1x_TPU.stl | Corner bumper front right | 1 | TPU 95A | 4 | 100 % | 14 |
| eckbogen_hinten_links_1x_TPU.stl | Corner bumper rear left | 1 | TPU 95A | 4 | 100 % | 14 |
| eckbogen_hinten_rechts_1x_TPU.stl | Corner bumper rear right | 1 | TPU 95A | 4 | 100 % | 14 |
| querlenker_oben_6x_PETG.stl | Upper wishbone | 6 | PETG | 6 | 100 % | 26 |
| querlenker_unten_6x_PETG.stl | Lower wishbone | 6 | PETG | 6 | 100 % | 38 |
| radgleiter_6x_PETG.stl | Wheel slider | 6 | PETG | 4 | 100 % | <1 |
| radkappe_6x_TPU.stl | Wheel cap | 6 | TPU 95A | 4 | 100 % | 6 |
| stangenclip_1_5mm_6x_PETG.stl | Rod sleeve 1.5 mm | 6 | PETG | 4 | 100 % | <1 |
| stangenclip_2mm_6x_PETG.stl | Rod sleeve 2 mm | 6 | PETG | 4 | 100 % | <1 |
| stangenclip_2_5mm_4x_PETG.stl | Rod sleeve 2.5 mm | 4 | PETG | 4 | 100 % | <1 |
| stangenclip_3_5mm_8x_PETG.stl | Rod sleeve 3.5 mm | 8 | PETG | 4 | 100 % | <1 |
| stangenclip_9_5mm_2x_PETG.stl | Rod sleeve 9.5 mm | 2 | PETG | 4 | 100 % | <1 |
| stangenclip_10mm_2x_PETG.stl | Rod sleeve 10 mm | 2 | PETG | 4 | 100 % | <1 |
| stangenclip_12_5mm_2x_PETG.stl | Rod sleeve 12.5 mm | 2 | PETG | 4 | 100 % | <1 |
| stangenclip_13mm_2x_PETG.stl | Rod sleeve 13 mm | 2 | PETG | 4 | 100 % | <1 |
| stangenclip_20mm_8x_PETG.stl | Rod sleeve 20 mm | 8 | PETG | 4 | 100 % | <1 |
| stangenclip_23mm_4x_PETG.stl | Rod sleeve 23 mm | 4 | PETG | 4 | 100 % | <1 |
| stangenclip_26mm_4x_PETG.stl | Rod sleeve 26 mm | 4 | PETG | 4 | 100 % | <1 |
| stangenclip_30_7mm_4x_PETG.stl | Rod sleeve 30.7 mm | 4 | PETG | 4 | 100 % | <1 |
| kabelclip_9x_PETG.stl | Camera cable clip | 9 | PETG | 4 | 100 % | <1 |

### Frame and protection

| File (in `cad/druckteile/`) | Part | Qty | Material | Walls | Infill | g each |
|---|---|--:|---|--:|--:|--:|
| akkuanker_2x_PETG.stl | Battery anchor | 2 | PETG | 6 | 100 % | 1 |
| akkubuegel_2x_PETG.stl | Battery yoke | 2 | PETG | 5 | 60 % | 7 |
| akkuwanne_1x_PETG.stl | Battery tray | 1 | PETG | 5 | 100 % | 109 |
| kaefig_krone_1x_TPU.stl | LiDAR cage dome | 1 | TPU 95A | 2 | 12 % | 42 |
| kaefig_rahmen_schlitz_oben_1x_PETG.stl | LiDAR cage arch, slot open at the top | 1 | PETG | 6 | 100 % | 13 |
| kaefig_rahmen_schlitz_unten_1x_PETG.stl | LiDAR cage arch, slot open at the bottom | 1 | PETG | 6 | 100 % | 13 |
| shield_traeger_2x_PETG.stl | Shield carrier | 2 | PETG | 4 | 40 % | 7 |

### Arm and gripper

| File (in `cad/druckteile/`) | Part | Qty | Material | Walls | Infill | g each |
|---|---|--:|---|--:|--:|--:|
| antriebsdeckel_1x_PETG.stl | Gripper drive cover | 1 | PETG | 3 | 100 % | 8 |
| armsockel_1x_PETG.stl | Arm base | 1 | PETG | 4 | 100 % | 67 |
| backe_links_1x_PETG.stl | Left gripper neck | 1 | PETG | 6 | 100 % | 5 |
| backe_rechts_1x_PETG.stl | Right slider | 1 | PETG | 6 | 100 % | 10 |
| drehkranz_1x_PETG.stl | Turntable | 1 | PETG | 4 | 40 % | 54 |
| drehritzel_1x_PETG.stl | Turn pinion | 1 | PETG | 4 | 50 % | 17 |
| greiferbett_1x_PETG.stl | Gripper bed | 1 | PETG | 4 | 50 % | 14 |
| greiffinger_2x_PETG.stl | Gripper finger | 2 | PETG | 6 | 100 % | 2 |
| greifpolster_2x_TPU.stl | Finger pad | 2 | TPU | 3 | 100 % | 2 |
| greifritzel_1x_PETG.stl | Gripper pinion | 1 | PETG | 5 | 100 % | 2 |
| haltering_1x_PETG.stl | Bearing retainer | 1 | PETG | 4 | 100 % | 4 |
| hand_1x_PETG.stl | Hand | 1 | PETG | 4 | 35 % | 21 |
| handwurzel_1x_PETG.stl | Wrist | 1 | PETG | 4 | 35 % | 41 |
| nabenkappe_1x_PETG.stl | Hub cap | 1 | PETG | 4 | 60 % | 2 |
| oberarm_1x_PETG.stl | Upper arm | 1 | PETG | 5 | 60 % | 63 |
| servokorb_1x_PETG.stl | Servo basket | 1 | PETG | 4 | 35 % | 14 |
| unterarm_1x_PETG.stl | Forearm | 1 | PETG | 4 | 35 % | 26 |
| zahnstange_links_1x_PETG.stl | Left slider | 1 | PETG | 6 | 100 % | 12 |

### Other printed parts

| File | Qty | Material |
|---|--:|---|
| motorgehaeuse_links, motorgehaeuse_rechts | 3 each | PLA |
| kamerahalter_front | 1 | PETG |
| tofhalter_links, tofhalter_rechts, tofhalter_hinten_links, tofhalter_hinten_rechts | 1 each | PETG |
| scheibe_* (only if not laser-cut from acrylic) | see file name | PLA, 4 walls, 100 % |
| geruest_wseminar (W-Seminar variant only) | 1 | PETG, 3 walls, 20 % |

Print the wishbones, battery tray and fingers first as test pieces: they carry the highest loads. TPU bores vary between spools, so check one bumper on a rod before printing four.

## Assembly order

Parts added in a step are shown in colour, earlier ones are pale. Screws are not drawn.

### 1. Frame

Frame from MakerBeam profiles, then the base plate with countersunk screws.

![Step 1: frame](../bilder/schritt-1.png)

### 2. Battery tray

Heat-set nuts into the battery tray, tray onto the base plate from below with M3 × 10 countersunk.

![Step 2: battery tray](../bilder/schritt-2.png)

### 3. Suspension and drive

Rods, wishbones, motor housings, dampers, rod sleeves ([order](../modules/suspension.md#rod-sleeves)).

![Step 3: suspension and drive](../bilder/schritt-3.png)

### 4. Wheels

Wheels, wheel caps with sliders.

![Step 4: wheels](../bilder/schritt-4.png)

### 5. Electronics

Electronics stack and shield carriers, then the cables ([wiring](../wiring.md)).

![Step 5: electronics](../bilder/schritt-5.png)

### 6. Panels and sensors

Panels, LiDAR carrier, LiDAR, cage.

![Step 6: panels and sensors](../bilder/schritt-6.png)

### 7. Arm

Arm from the base upwards. Fit each servo cable before closing the next part.

![Step 7: arm](../bilder/schritt-7.png)

### 8. Bumpers

Corner bumpers last.

![Step 8: bumpers](../bilder/schritt-8.png)

## Screws by joint

| Joint | Screw |
|---|---|
| Base plate to rails | 10 × M3 × 6 countersunk in slot nuts |
| Base plate end walls to posts | 8 × M3 × 6 in slot nuts |
| Battery tray to base plate | 3 × M3 × 10 countersunk into heat-set nuts |
| Shield carrier to rail | M3 × 6 countersunk in slot nuts |
| Cage dome to arch | 1 × M3 × 16 with nut |
| Gripper drive cover | 4 × M3 × 8 |
| Each finger | 2 × M3 × 12 countersunk |
| Left slider to neck | 3 × M3 × 12 |
| Gripper bed to hand | 4 × M3 × 8, plus 2 × M2 into the servo |
| Camera to hand | 2 × M2 × 5, one socket head and one countersunk |
