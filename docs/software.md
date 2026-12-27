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

## Gazebo model

Every release has `LuemmelBot-Gazebo.zip`, generated from its STEP files by [tools/gazebo.py](../tools/gazebo.py): SDF and URDF of both variants with masses, sprung wheels and the sensors (LiDAR, IMU, cameras, ToF). Unpack it and start a flat test world in Gazebo Harmonic:

```bash
GZ_SIM_RESOURCE_PATH=$PWD gz sim -r world_wettbewerb.sdf    # or world_wseminar.sdf
gz topic -t /cmd_vel -m gz.msgs.Twist -p 'linear: {x: 0.3}'
```

For ROS 2, `bridge.yaml` configures `ros_gz_bridge`. RViz needs file paths in the URDF:

```bash
sed "s#model://#file://$PWD/#" luemmelbot_wettbewerb/luemmelbot.urdf > luemmelbot.urdf
```

Each wheel moves on a vertical spring joint. Wishbones and dampers are drawn at ride height.

## Simulation

The simulation targets Ubuntu 24.04, ROS 2 Jazzy and Gazebo Harmonic.
