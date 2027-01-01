# Build instructions

Parts are listed in the [bill of materials](../../BOM.md). Aluminium parts are in `cad/fertigung/`, printed parts in `cad/druckteile/`.

## Printed parts

The [parts list with print settings](../../cad/README.md#print-settings) covers every STL file. Print the wishbones, battery tray and fingers first as test pieces: they carry the highest loads.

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

Wheels, wheel caps with sliders. On the four corner wheels lay the ring on the rim before the cap goes on.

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
