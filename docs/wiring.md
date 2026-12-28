# Electronics and wiring

## Stack

From bottom to top:

1. Raspberry Pi 5
2. EduArt Kinematics Kit adapter board
3. [PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator), turns the upper HAT by 90°
4. EduArt motor controllers (two channels each)
5. EduArt power management

![Electronics stack: Raspberry Pi 5, adapter board, relocator, motor controllers and power management](bilder/electronics-stack.webp)

The drivers come from [edu_drive_ros2](https://github.com/EduArt-Robotik/edu_drive_ros2) by [EduArt Robotik](https://www.eduart-robotik.com).

## Connections

| Device | Connection |
|---|---|
| 6 motors | motor controllers |
| 4 ToF boards | CAN FD to the adapter board |
| EduArt Extension Shield (display, servo bus) | ribbon cable to the adapter board |
| 6 STS3215 servos | serial servo bus, daisy chain |
| LiDAR | M12 connector: power, and Ethernet to the USB adapter |
| USB 2.0 to Ethernet adapter | USB port of the Raspberry Pi, carries the LiDAR data |
| Operator laptop | Ethernet cable to the on-board port |
| 2 cameras | USB |

The LiDAR uses the USB adapter and the laptop uses the on-board Ethernet port of the Raspberry Pi. Put the two interfaces in separate subnets.

The STS3215 servos connect through the URT-2 adapter on a USB port. The cameras use the two USB 3 ports.

## Cable lengths

Routes in the CAD model, chassis at rest and arm folded. The lengths contain no allowance for suspension travel, arm movement or service loops; add at least 10 % before cutting.

| Cable | Route length (mm) | Available length (mm) |
|---|--:|--:|
| Battery leads to power management | 126 | 150 |
| Ribbon cable, extension shield | 105 | 300 |
| Emergency stop, switch, charging socket | 224 |  |
| Motor front left | 227 | 280 |
| Motor middle left | 120 | 280 |
| Motor rear left | 64 | 280 |
| Motor front right | 245 | 280 |
| Motor middle right | 189 | 280 |
| Motor rear right | 64 | 280 |
| ToF left | 80 |  |
| ToF right | 108 |  |
| ToF rear left | 98 |  |
| ToF rear right | 98 |  |

The camera cables run in clips along the outside of the upper MakerBeam rails and rear posts, above the travel of springs and wishbones.

## Cables on the arm

Three cables run along the arm: the servo bus, the arm camera's USB cable and a sensor lead. They enter from below through the hollow turntable axis and are held side by side by five holders moulded into the arm parts (turntable, upper arm twice, forearm, wrist). Push the cables past the small lip into each holder.

Leave a loop at every joint so that no cable is pulled tight at the end stops:

| Joint | Extra length |
|---|--:|
| Shoulder | 35 mm |
| Elbow | 30 mm |
| Wrist | 35 mm |
| Hand roll, ±180° | a loose turn around the roll axis |

After mounting, move every joint by hand through its full range before powering the servos.
