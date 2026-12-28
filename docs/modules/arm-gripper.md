# Arm and gripper

![Arm unfolding, reaching to the ground, gripping and turning](../bilder/arm.gif)

![Gripper opening and closing](../bilder/greifer.gif)

| | |
|---|---|
| Servos | 6 × Feetech STS3215-C018 (12 V, 1/345, 30 kg·cm): turn, shoulder, elbow, wrist pitch, wrist roll, gripper |
| Turntable | six 624ZZ bearings on 4 mm axle pins, gear ratio 68 : 44 |
| Cables | through the hollow turntable axis, [five moulded holders](../wiring.md#cables-on-the-arm) |
| Gripper | two printed racks on one pinion (module 1, 20 teeth), opening 0 to 60 mm, TPU pads |
| Camera | 160° fisheye in the hand, tilt set by hand with two screws |

| Joint | Range in CAD |
|---|---|
| Turn | ±150° |
| Shoulder | −8° to 180° |
| Elbow | −162° to 5° |
| Wrist pitch | ±91° |
| Wrist roll | ±180° |

The joint limits are not mechanical stops and have to be enforced in software. When folded, the hand rests on two supports on the turntable, so a fall does not load the servo gears.

## Servos and power

The six servos can be bought as a set with a URT-2 adapter board (88.75 € from Feetech on Alibaba, 2026-12-26, without shipping). The adapter sets the servo IDs from a PC.

Supply the servos with 12 V. They must not be connected to the 19.2 V battery directly.

## Design choices

- **Racks instead of a parallel linkage.** A linkage on M3 screws never jams and copes better with sand, but needs about twice the servo rotation and builds 6 mm taller. Each rack runs in its own guide more than 65 mm long, so it does not jam even with high friction.
- **Narrow fingers.** 9 mm thick, so a finger fits between neighbouring pipes. The V holds 25 mm and 50 mm round parts. Closed, both fingers form a probe tip for buttons and small targets.
- **Printing without supports.** The cheeks, floor and bridge of the arm segments end on one plane.
- **Short hand, long forearm.** The reach stays the same and the wrist carries less.

## Limit the grip force

At stall the gripper servo can press with about 147 N per finger (2.9 N·m on a 10 mm pitch radius, shared by two racks). The finger is calculated for 40 N (safety factor 3.1) and would break at stall force. Set the servo torque limit to about 27 % before the first use.
