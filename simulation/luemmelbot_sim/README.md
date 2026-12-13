# luemmelbot_sim

Six-wheel double-wishbone rover generated from `Robot.step`, with selectable LiDAR, RMRC test lanes and SLAM.
**Tested in MuJoCo and by file checks, not in Gazebo or ROS. Run the verification step first.**

## Setup (Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic)

1. Install ROS 2 Jazzy using the official guide, then the dependencies:

```bash
sudo apt install ros-dev-tools ros-jazzy-ros-gz ros-jazzy-rtabmap-ros ros-jazzy-slam-toolbox ros-jazzy-robot-state-publisher ros-jazzy-rviz2 ros-jazzy-teleop-twist-keyboard
```

2. Put this folder in `~/ros2_ws/src/luemmelbot_sim` and build it:

```bash
source /opt/ros/jazzy/setup.bash && cd ~/ros2_ws && colcon build && source install/setup.bash
```

3. Verify on flat ground. In one terminal:

```bash
ros2 launch luemmelbot_sim sim.launch.py course:=flat lidar:=mid360s slam:=false rviz:=false
```

In a second terminal, after `source ~/ros2_ws/install/setup.bash`:

```bash
ros2 run luemmelbot_sim verify_sim.py mid360s
```

Repeat with `a1` in both commands to check the other LiDAR.

## Running

```bash
ros2 launch luemmelbot_sim sim.launch.py lidar:=mid360s course:=labyrinth
```

Drive it from another terminal:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

| Argument | Values |
|---|---|
| `lidar` | `mid360s` (3D, RTAB-Map) or `a1` (2D, slam_toolbox) |
| `course` | `flat`, `terrain`, or an RMRC course below |
| `setting` | See the table below. The first is the default |
| `seed` | A number re-randomises `elevated_ramps` and `labyrinth`. The same number repeats the same layout |
| `gui`, `slam`, `rviz` | `true` or `false` |
| `x`, `y`, `z`, `yaw` | Override the spawn pose |

| Course | Settings |
|---|---|
| `incline_center` | `horizontal`, `incline15` |
| `ramps_crossover` | `continuous`, `pinwheel` |
| `elevated_ramps` | `horizontal`, random with `seed` |
| `stairs` | `horizontal` |
| `align` | `horizontal` |
| `k_rails` | `flat`, `crossover` |
| `hurdle_terrain` | `single`, `double` |
| `labyrinth` | `flat`, `k_rail`, random with `seed` |

Example, a new elevated ramps layout with the A1:

```bash
ros2 launch luemmelbot_sim sim.launch.py lidar:=a1 course:=elevated_ramps seed:=42
```

On `course:=terrain`, `ros2 run luemmelbot_sim drive_demo.py` drives a loop for SLAM.

Slow, or no GPU? Add `gui:=false`.

## Course dimensions

The rulebooks state the lane width (30 cm), bottleneck rule, incline, Align rule, hurdle pipes, stair and elevated ramp ranges. Everything else
was estimated from rulebook photos, because the Arena Construction Guide could not be fetched. Those values are marked `(est.)` in `DIM`
at the top of `scripts/rmrc_courses.py`. QR sheets are blank placeholders, and the sensor crate is a plain box.

## Topics

| Topic | Content |
|---|---|
| `/lidar/points` | Point cloud, frame `lidar_link` |
| `/scan` | A1 only: 2D laser scan |
| `/imu` | HAT IMU, frame `imu_link`, 200 Hz |
| `/odom` | Wheel odometry. Expect it to drift on turns, as skid steer slips |
| `/ground_truth` | True pose, for scoring SLAM |
| `/cmd_vel` | Drive command |
| `/cloud_map`, `/map` | SLAM map, 3D or 2D |

Frames: `map -> odom -> base_link -> lidar_link, imu_link, suspension links`. x forward, y left, z up. `base_link` is on the middle axle.

## Changing things

Sensors, masses and springs are at the top of `tools/build_model.py`. From the folder containing `tools/`, run `build_model.py`, `build_terrain.py`
and `build_ros.py` in that order, then `check_model.py` and `check_courses.py`. `build_model.py` needs `build/parts.json` and `build/parts.npz`,
made from `Robot.step` by `extract_parts.py`, and it replaces the `luemmelbot_sim` folder.

## Known simplifications

- Gazebo's default DART engine has no mimic joints or closed loops, so each corner in `models/*.sdf` is a vertical sliding joint with a fitted spring. Arms and shocks are drawn at the rest pose and do not animate in Gazebo. RViz shows them moving, through the URDF.
- Wheels are drawn with real width. RMRC courses and `flat` collide as true cylinders, as spheres would stick out past the tyres. `terrain` uses spheres for stable contact on its mesh.
- The sliding joint ignores the arm's sideways scrub, about 10 mm from rest to full droop.
- The Mid-360S scans in a non-repeating pattern. In sim it is a grid with the same field of view and point rate.
- The HAT IMU is simulated. The Mid-360S also has its own IMU, which is not modelled.
