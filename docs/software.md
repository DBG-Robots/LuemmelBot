# Software and simulation

| Repository | Contents |
|---|---|
| [LuemmelBot-Software](https://github.com/DBG-Robots/LuemmelBot-Software) | driver for motors, adapter board and power management (ROS 2), fork of [edu_drive_ros2](https://github.com/EduArt-Robotik/edu_drive_ros2) by [EduArt Robotik](https://www.eduart-robotik.com) |
| [LuemmelBot-Sim](https://github.com/DBG-Robots/LuemmelBot-Sim) | Gazebo simulation, RMRC-style test tracks, SLAM |

Both are submodules of this repository:

```bash
git submodule update --init
```

The robot is driven by an operator on a laptop, connected by Ethernet cable.

## Drive

The fork adds joystick controller profiles, a configurable velocity topic, a battery state estimate for the 16-cell NiMH pack and the parameters for six wheels with skid steering. Installation and setup of the Raspberry Pi are described in the upstream repository.

```bash
ros2 launch edu_drive_ros2 edu_drive.launch.py
```

The drive is disabled after start until the `enable` service is called.

## State

The simulation targets Ubuntu 24.04, ROS 2 Jazzy and Gazebo Harmonic. It has been checked in MuJoCo and by file checks, not yet in Gazebo, and its model predates the current chassis and arm. Software for the arm, the LiDAR and the operator view does not exist yet.
