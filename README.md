**English** | [Deutsch](README.de.md)

# LümmelBot

A six-wheeled rescue robot for the RoboCup Rapidly Manufactured Robot Challenge (RMRC), built by the robotics course of Dietrich-Bonhoeffer-Gymnasium. It succeeds the [RockBot](https://github.com/DBG-Robots/RockBot).

![CAD model of the LümmelBot](docs/bilder/robot.png)

| | |
|---|---|
| Size (CAD) | 286 × 412 × 263 mm with the arm folded (league width limit: 300 mm) |
| Mass (CAD estimate) | about 6 kg |
| Drive | 6 × Faulhaber 2232 with 22GPT gearbox, skid steering |
| Suspension | double wishbones beside the frame, 2 dampers (70 mm) per wheel |
| Arm | 6 × Feetech STS3215: 5 axes and a parallel gripper, camera in the hand |
| Computer | Raspberry Pi 5 with EduArt Kinematics Kit |
| Sensors | Livox Mid-360S, 4 × TMF8829 time-of-flight, 2 USB cameras |
| Software | ROS 2 |

## In motion

| ![Suspension](docs/bilder/federung.gif) | ![Gripper](docs/bilder/greifer.gif) |
|---|---|

![Turntable](docs/bilder/drehung.gif)

![Components](docs/bilder/bauteile.png)

## What you can reuse

| Module | Idea |
|---|---|
| [Suspension](docs/modules/suspension.md) | printed double wishbones on 4 mm rods, TPU bumpers without screws |
| [Arm and gripper](docs/modules/arm-gripper.md) | low-cost bus servos, gripper with two racks on one pinion |
| [Sensor head](docs/modules/sensor-head.md) | tilted LiDAR under a rollover cage, time-of-flight sensors for the blind zones |
| [Electronics bay](docs/modules/chassis.md) | bent aluminium base plate with a crash-safe battery tray |

## Contents

| Path | Contents |
|---|---|
| [docs/](docs/README.md) | Module pages, build instructions, wiring, software, results, lessons, team description |
| [cad/](cad/README.md) | Print files, sheet metal files, manufacturer models |
| [BOM.md](BOM.md) | Bill of materials ([CSV](BOM.csv)) |
| [sichtfeld/](sichtfeld/README.md) | Sensor coverage, rendered from the CAD model |
| `software/` | [LuemmelBot-Software](https://github.com/DBG-Robots/LuemmelBot-Software) (submodule) |
| `simulation/` | [LuemmelBot-Sim](https://github.com/DBG-Robots/LuemmelBot-Sim) (submodule) |

```bash
git clone --recurse-submodules https://github.com/DBG-Robots/LuemmelBot.git
```

## License

| Part | License |
|---|---|
| Hardware design files in `cad/` | [CERN-OHL-P-2.0](cad/LICENSE) |
| Documentation in `docs/` and the READMEs | [CC BY 4.0](docs/LICENSE) |
| Code and everything else | [GPL-2.0](LICENSE) |

Third-party material keeps its own license: the Livox models in `cad/herstellermodelle/` and `edu_drive_ros2` in `software/` (BSD-3-Clause).
