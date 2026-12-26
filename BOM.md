# Bill of materials

Same data as a table for calculations: [BOM.csv](BOM.csv). Motors, wheels, electronics and the Raspberry Pi are reused from the [RockBot](https://github.com/DBG-Robots/RockBot). Prices are what was paid including shipping; US dollars are converted at the ECB rate of the order date.

## Bought

| Part | Qty | Paid | Note |
|---|--:|--:|---|
| [Wheel hubs 17 mm hex (Traxxas E-REVO), set of 2](https://www.aliexpress.com/item/1005005917333291.html) | 2 sets | 12.95 € | |
| [Cap nuts DIN 1587 M6, stainless, 20 pcs](https://www.aliexpress.com/item/1005008234345441.html) | 1 | 5.80 € | |
| [Shaft collars 4 mm, 5 per pack](https://www.aliexpress.com/item/1005012580624664.html) | 2 | 14.34 € | |
| [Linear shaft 4 × 500 mm, 5 pcs](https://www.aliexpress.com/item/1005009384686024.html) | 1 | 11.23 € | |
| [AXSPEED metal dampers, red, set of 4](https://www.aliexpress.com/item/1005009981344201.html) | 3 | 42.80 € | 70 mm eye to eye (listed as 80 mm) |
| [Rocker switch KCD11 10 × 15 mm, 5 pcs](https://www.aliexpress.com/item/1005009143297950.html) | 1 | 5.19 € | |
| [USB camera 160° fisheye, 5 MP, with housing](https://www.aliexpress.com/item/1005007647171855.html) | 1 | 25.85 € | arm camera |
| [WAGO 221-412, 5 pcs](https://www.aliexpress.com/item/1005012151944981.html) | 1 | 6.85 € | |
| [USB camera module with changeable lens](https://www.aliexpress.com/item/1005001630814040.html) | 1 | with the next item | not used |
| [4 MP wide angle USB camera module](https://www.aliexpress.com/item/1005004968030691.html) | 1 | 45.21 € | front camera; price for both modules |
| [MakerBeam Premium Starter Kit black](https://www.makerbeam.com/makerbeam-makerbeam-starter-kit-black-premium.html) | 1 | 145.75 € | list price of 2026-12-12 without shipping |

Total: 315.97 €

## To order

Prices are list prices without shipping, looked up on the date given. Rows without a price have not been priced yet.

### Electronics and sensors

| Part | Qty | Unit price | Notes |
|---|--:|--:|---|
| [Livox Mid-360S](https://funduinoshop.com/en/robotics/livox-lidar/livox-mid360s/livox-mid-360s-lidar) | 1 | 772.95 € | 13.12.2026 |
| M12 cable for the Mid-360S, A-coded, 12-pin, angled, or the Livox 1-to-3 splitter cable | 1 | | sold separately, not in the LiDAR box |
| [EduArt Minipanel TMF8829](https://eduart-robotik.com/de/products/sensorring-vision360.html) | 4 | on request | |
| EduArt Extension Shield for Raspberry Pi 5 (display, servo bus) | 1 | | skip if it comes with the kit |
| USB 3 to Gigabit Ethernet adapter | 1 | | |
| Ethernet cable, robot to laptop | 1 | | length to suit the test field |
| 5 mm status LED with metal bezel | 1 | | 6 mm hole |
| Rocker switch, KCD1, cutout 19.2 × 13 mm | 1 | | fits the front wall |

### Arm

| Part | Qty | Unit price | Notes |
|---|--:|--:|---|
| [Feetech STS3215-C018, 12 V, 30 kg·cm](https://openelab.io/de/collections/feetech-motor) | 6 | 27.78 € | 26.12.2026; horns and cables as delivered |
| [Ball bearing 6808-2RS, 40 × 52 × 7 mm](https://www.ebay.de/itm/374303527909) | 1 | 8.90 € per 2 | 26.12.2026 |

### Mechanical parts and material

| Part | Qty | Notes |
|---|--:|---|
| Base plate, 2 mm Al 5052, bent ([STEP](cad/fertigung/Grundplatte_Alu5052_2mm.step)) | 1 | rear wall engraving: [DXF](cad/fertigung/Grundplatte_Beschriftung_Rueckwand.dxf) |
| LiDAR carrier, 3 mm Al 5052, bent ([STEP](cad/fertigung/LiDAR-Traeger_Alu5052_3mm.step)) | 1 | |
| Head plate, 3 mm Al 5052 ([STEP](cad/fertigung/Kopfplatte_W-Seminar_Alu5052_3mm.step)) | 1 | W-Seminar variant only |
| Acrylic sheet, 3 mm, red translucent, laser cut | 7 panels | or print the panels in PLA |
| Foam sheet, 2 mm | 1 | battery tray lining |
| Strap, 12 mm wide | 1 | holds the battery |
| PETG filament, 1 kg | 2 | |
| TPU 95A filament | 1 | about 150 g needed |
| PLA filament | 1 | motor housings, optional panels |

### Screws and nuts

Counted from the CAD model. The list may be incomplete, so order spares.

| Part | Qty |
|---|--:|
| M6 × 70 carriage bolt DIN 603 | 12 |
| M6 nut DIN 4032 | 6 |
| M5 nut | 6 |
| M4 × 6 set screw (wheel hubs) | 6 |
| M3 × 30 socket head ISO 4762 | 6 |
| M3 × 20 socket head ISO 4762 | 6 |
| M3 × 16 with nut (cage dome) | 1 |
| M3 × 12 (left gripper slider) | 3 |
| M3 × 12 countersunk ISO 10642 (fingers) | 4 |
| M3 × 10 countersunk (battery tray, anchors) | 5 |
| M3 × 8 (gripper bed) | 4 |
| M3 × 6 countersunk (shield carriers) | 4 |
| M3 countersunk, arm base to rails | 6 |
| M3 screws and nuts, servo basket | 4 |
| M3 nut | 12 |
| M3 heat-set insert, 5 mm long (motor mounts) | 12 |
| M3 heat-set insert, 5.7 mm long (battery tray) | 3 |
| M3 slot nuts for MakerBeam | as needed |
| M2 × 5 (gripper cover) | 4 |
| M2 (gripper bed to servo) | 2 |

### Planned extension

Not part of the CAD model yet: a temperature sensor on a GPIO extender and a small display or LEDs on top between arm and LiDAR.

## Reused from the RockBot

Prices and links: [RockBot BOM](https://github.com/DBG-Robots/RockBot/blob/main/BOM.md).

| Part | Qty |
|---|--:|
| Faulhaber 2232U024SR motors with 22GPT gearboxes | 6 |
| Wheels with 17 mm hex | 6 |
| Raspberry Pi 5 | 1 |
| EduArt Kinematics Kit, battery, cables, emergency stop, charging socket | |
| MakerBeam Regular Starter Kit black | 1 |
