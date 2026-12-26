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
| LiDAR | M12 connector: power, and Ethernet to the Raspberry Pi |
| USB 3 to Gigabit Ethernet adapter | on the Raspberry Pi; Ethernet cable to the operator laptop |
| 2 cameras | USB |

The LiDAR uses the on-board Ethernet port of the Raspberry Pi and the laptop uses the adapter. Put the two interfaces in separate subnets.

## Cable lengths

Routes in the CAD model, chassis at rest and arm folded. The lengths contain no allowance for suspension travel, arm movement or service loops; add at least 10 % before cutting.

| Cable | Route length (mm) | Available length (mm) |
|---|--:|--:|
| Battery leads to power management | 126 | 150 |
| LiDAR (M12) to the Raspberry Pi |  |  |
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
| USB front camera |  |  |
| USB arm camera |  |  |

The camera cables run in clips along the outside of the upper MakerBeam rails and rear posts, above the travel of springs and wishbones. Lengths without a value have to be measured on the robot.

Assumptions still to check on the robot: which motor goes to which controller header (front and middle to the front headers, rear to the rear headers), and where the CAN and ribbon connectors sit on the adapter board. Wiring inside the arm is not routed yet.
