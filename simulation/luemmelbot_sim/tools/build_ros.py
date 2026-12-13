"""Write the ROS 2 package files around the generated model: courses, launch, bridges, RViz, scripts, README."""
import json, math, os, re, textwrap

rep = json.load(open('build/report.json'))
for d in ('launch', 'config', 'scripts'):
    os.makedirs(f'luemmelbot_sim/{d}', exist_ok=True)


def write(path, text):
    open(f'luemmelbot_sim/{path}', 'w', newline='\n').write(textwrap.dedent(text).lstrip())
    if path.startswith('scripts/'):
        os.chmod(f'luemmelbot_sim/{path}', 0o755)


# the course generator, with this robot's real numbers
courses = open('tools/rmrc_courses.py').read()
robot = f"ROBOT = dict(length={rep['robot_length_m']:.4f}, width_level={rep['robot_width_level_m']:.4f}, wheel_outer_y={rep['wheel_outer_y_rest_m']:.4f})"
courses, n = re.subn(r'^ROBOT = dict\(.*$', robot + '   # from the CAD, written by build_ros.py', courses, flags=re.M)
assert n == 1
open('luemmelbot_sim/scripts/rmrc_courses.py', 'w', newline='\n').write(courses)
os.chmod('luemmelbot_sim/scripts/rmrc_courses.py', 0o755)

write('package.xml', '''
    <?xml version="1.0"?>
    <package format="3">
      <name>luemmelbot_sim</name><version>0.3.0</version>
      <description>DBG-Robots six-wheel rover: description, Gazebo simulation, RMRC courses and SLAM launch</description>
      <maintainer email="noreply@example.com">DBG-Robots</maintainer><license>TODO</license>
      <buildtool_depend>ament_cmake</buildtool_depend>
      <exec_depend>ros_gz_sim</exec_depend><exec_depend>ros_gz_bridge</exec_depend>
      <exec_depend>robot_state_publisher</exec_depend><exec_depend>rtabmap_odom</exec_depend>
      <exec_depend>rtabmap_slam</exec_depend><exec_depend>slam_toolbox</exec_depend><exec_depend>rviz2</exec_depend>
      <exec_depend>rclpy</exec_depend><exec_depend>sensor_msgs</exec_depend><exec_depend>nav_msgs</exec_depend>
      <exec_depend>geometry_msgs</exec_depend>
      <export><build_type>ament_cmake</build_type></export>
    </package>
''')
write('CMakeLists.txt', '''
    cmake_minimum_required(VERSION 3.8)
    project(luemmelbot_sim)
    find_package(ament_cmake REQUIRED)
    install(DIRECTORY meshes models urdf launch config worlds DESTINATION share/${PROJECT_NAME})
    install(FILES model.sdf model.config world.sdf DESTINATION share/${PROJECT_NAME})
    install(PROGRAMS scripts/joint_state_relay.py scripts/drive_demo.py scripts/verify_sim.py scripts/rmrc_courses.py DESTINATION lib/${PROJECT_NAME})
    ament_package()
''')
COMMON = '''
    # Gazebo <-> ROS 2 topics
    - {ros_topic_name: /clock, gz_topic_name: /clock, ros_type_name: rosgraph_msgs/msg/Clock, gz_type_name: gz.msgs.Clock, direction: GZ_TO_ROS}
    - {ros_topic_name: /lidar/points, gz_topic_name: /lidar/points, ros_type_name: sensor_msgs/msg/PointCloud2, gz_type_name: gz.msgs.PointCloudPacked, direction: GZ_TO_ROS}
    - {ros_topic_name: /imu, gz_topic_name: /imu, ros_type_name: sensor_msgs/msg/Imu, gz_type_name: gz.msgs.IMU, direction: GZ_TO_ROS}
    - {ros_topic_name: /odom, gz_topic_name: /odom, ros_type_name: nav_msgs/msg/Odometry, gz_type_name: gz.msgs.Odometry, direction: GZ_TO_ROS}
    - {ros_topic_name: /ground_truth, gz_topic_name: /ground_truth, ros_type_name: nav_msgs/msg/Odometry, gz_type_name: gz.msgs.Odometry, direction: GZ_TO_ROS}
    - {ros_topic_name: /joint_states_raw, gz_topic_name: /joint_states_raw, ros_type_name: sensor_msgs/msg/JointState, gz_type_name: gz.msgs.Model, direction: GZ_TO_ROS}
    - {ros_topic_name: /cmd_vel, gz_topic_name: /cmd_vel, ros_type_name: geometry_msgs/msg/Twist, gz_type_name: gz.msgs.Twist, direction: ROS_TO_GZ}
'''
write('config/bridge_mid360s.yaml', COMMON)
write('config/bridge_a1.yaml', COMMON + '''
    # 2D SLAM needs a laser scan, and takes odom -> base_link from the wheels
    - {ros_topic_name: /scan, gz_topic_name: /lidar, ros_type_name: sensor_msgs/msg/LaserScan, gz_type_name: gz.msgs.LaserScan, direction: GZ_TO_ROS}
    - {ros_topic_name: /tf, gz_topic_name: /wheel_tf, ros_type_name: tf2_msgs/msg/TFMessage, gz_type_name: gz.msgs.Pose_V, direction: GZ_TO_ROS}
''')
write('config/slam.rviz', '''
    Panels:
      - Class: rviz_common/Displays
        Name: Displays
    Visualization Manager:
      Global Options: {Fixed Frame: map, Frame Rate: 30}
      Displays:
        - {Class: rviz_default_plugins/Grid, Name: Grid, Enabled: true, Reference Frame: map}
        - Class: rviz_default_plugins/RobotModel
          Name: Robot
          Enabled: true
          Description Source: Topic
          Description Topic: {Value: /robot_description}
        - Class: rviz_default_plugins/PointCloud2
          Name: Live 3D scan
          Enabled: true
          Topic: {Value: /lidar/points}
          Size (m): 0.02
          Style: Points
        - Class: rviz_default_plugins/LaserScan
          Name: Live 2D scan
          Enabled: true
          Topic: {Value: /scan}
          Size (m): 0.02
        - Class: rviz_default_plugins/PointCloud2
          Name: 3D SLAM map
          Enabled: true
          Topic: {Value: /cloud_map}
          Size (m): 0.03
          Style: Squares
          Color Transformer: AxisColor
        - {Class: rviz_default_plugins/Map, Name: 2D SLAM map, Enabled: true, Topic: {Value: /map}}
      Tools:
        - {Class: rviz_default_plugins/MoveCamera}
      Views:
        Current: {Class: rviz_default_plugins/Orbit, Distance: 3, Pitch: 0.9, Target Frame: base_link}
''')
write('launch/sim.launch.py', '''
    """Gazebo, the chosen LiDAR and course, robot_state_publisher, SLAM and RViz.

    ros2 launch luemmelbot_sim sim.launch.py lidar:=mid360s course:=labyrinth
      lidar:=mid360s | a1                  3D with RTAB-Map, or 2D with slam_toolbox
      course:=terrain | flat | incline_center | ramps_crossover | elevated_ramps | stairs | align |
              k_rails | hurdle_terrain | labyrinth
      setting:=<see rmrc_courses.py --list>   seed:=<number> re-randomises elevated_ramps and labyrinth
      gui:=true|false  slam:=true|false  rviz:=true|false  x:= y:= z:= yaw:=  override the spawn pose
    """
    import importlib.util, json, math, os, tempfile
    from ament_index_python.packages import get_package_prefix, get_package_share_directory
    from launch import LaunchDescription
    from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, ExecuteProcess, LogInfo, OpaqueFunction
    from launch.substitutions import LaunchConfiguration
    from launch_ros.actions import Node

    SPAWN_Z = 0.086
    BUILT_IN = dict(
        flat=dict(world='world.sdf', spawn=dict(x=0.0, y=0.0, z=SPAWN_Z, roll=0.0, pitch=0.0, yaw=0.0), wheels='cylinder'),
        terrain=dict(world='worlds/slam_terrain.sdf', spawn=dict(x=4.2, y=0.0, z=SPAWN_Z, roll=0.0, pitch=0.0, yaw=math.pi / 2), wheels='sphere'),
    )
    POSE_FLAGS = dict(x='-x', y='-y', z='-z', roll='-R', pitch='-P', yaw='-Y')


    def load_courses():
        path = os.path.join(get_package_prefix('luemmelbot_sim'), 'lib', 'luemmelbot_sim', 'rmrc_courses.py')
        spec = importlib.util.spec_from_file_location('rmrc_courses', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module


    def setup(context):
        share = get_package_share_directory('luemmelbot_sim')
        get = lambda name: LaunchConfiguration(name).perform(context)
        lidar, course = get('lidar'), get('course')
        if lidar not in ('mid360s', 'a1'):
            raise ValueError(f'lidar:= must be mid360s or a1, not {lidar!r}')
        if course in BUILT_IN:
            info = BUILT_IN[course]
            world, spawn, wheels = os.path.join(share, info['world']), dict(info['spawn']), info['wheels']
        else:
            rmrc = load_courses()
            seed = int(get('seed')) if get('seed') else None
            generated = rmrc.generate(course, get('setting'), seed)
            world = os.path.join(tempfile.mkdtemp(prefix='luemmelbot_sim_'), f'{course}.sdf')
            with open(world, 'w') as out:
                out.write(rmrc.world_sdf(generated))
            spawn, wheels = generated.spawn, 'cylinder'
        for key in ('x', 'y', 'z', 'yaw'):
            if get(key):
                spawn[key] = float(get(key))
        sim = dict(use_sim_time=True)
        with open(os.path.join(share, 'urdf', f'luemmelbot_sim_{lidar}.urdf')) as urdf_file:
            urdf = urdf_file.read()
        gui = get('gui').lower() == 'true'
        flags = ['-r', '-v', '3'] + ([] if gui else ['-s', '--headless-rendering'])
        pose = [item for key, flag in POSE_FLAGS.items() for item in (flag, f'{spawn[key]:.5f}')]
        actions = [
            LogInfo(msg=f'luemmelbot_sim: lidar {lidar}, course {course}, wheels {wheels}, spawn {json.dumps(spawn)}'),
            ExecuteProcess(cmd=['gz', 'sim'] + flags + [world], output='screen'),
            Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-world', 'dbg_world', '-name', 'luemmelbot_sim', '-file', os.path.join(share, 'models', f'{lidar}_{wheels}.sdf')] + pose),
            Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
                 parameters=[dict(config_file=os.path.join(share, 'config', f'bridge_{lidar}.yaml'))]),
            Node(package='robot_state_publisher', executable='robot_state_publisher', parameters=[sim, dict(robot_description=urdf)]),
            Node(package='luemmelbot_sim', executable='joint_state_relay.py', parameters=[sim]),
        ]
        if get('slam').lower() == 'true':
            if lidar == 'mid360s':
                icp = {
                    'frame_id': 'base_link', 'odom_frame_id': 'odom', 'wait_for_transform': 0.2, 'expected_update_rate': 15.0,
                    'Icp/PointToPlane': 'true', 'Icp/Iterations': '10', 'Icp/VoxelSize': '0.05', 'Icp/Epsilon': '0.001',
                    'Icp/PointToPlaneK': '20', 'Icp/PointToPlaneRadius': '0', 'Icp/MaxTranslation': '2',
                    'Icp/MaxCorrespondenceDistance': '0.5', 'Icp/OutlierRatio': '0.7', 'Icp/CorrespondenceRatio': '0.01',
                    'Odom/ScanKeyFrameThr': '0.4', 'OdomF2M/ScanSubtractRadius': '0.05', 'OdomF2M/ScanMaxSize': '15000',
                    'OdomF2M/BundleAdjustment': 'false',
                }
                mapping = {
                    'frame_id': 'base_link', 'subscribe_depth': False, 'subscribe_rgb': False, 'subscribe_odom_info': True,
                    'subscribe_scan_cloud': True, 'approx_sync': True, 'wait_for_transform': 0.2,
                    'RGBD/ProximityMaxGraphDepth': '0', 'RGBD/ProximityPathMaxNeighbors': '1', 'RGBD/AngularUpdate': '0.05',
                    'RGBD/LinearUpdate': '0.05', 'RGBD/CreateOccupancyGrid': 'false', 'Mem/NotLinkedNodesKept': 'false',
                    'Mem/STMSize': '30', 'Mem/LaserScanNormalK': '20', 'Reg/Strategy': '1', 'Icp/VoxelSize': '0.05',
                    'Icp/PointToPlaneK': '20', 'Icp/PointToPlaneRadius': '0', 'Icp/PointToPlane': 'true', 'Icp/Iterations': '10',
                    'Icp/Epsilon': '0.001', 'Icp/MaxTranslation': '3', 'Icp/MaxCorrespondenceDistance': '0.5',
                    'Icp/OutlierRatio': '0.7', 'Icp/CorrespondenceRatio': '0.2',
                }
                remaps = [('scan_cloud', '/lidar/points'), ('imu', '/imu')]
                actions += [
                    Node(package='rtabmap_odom', executable='icp_odometry', output='screen', parameters=[sim, icp], remappings=remaps),
                    Node(package='rtabmap_slam', executable='rtabmap', output='screen', arguments=['-d'], parameters=[sim, mapping], remappings=remaps),
                ]
            else:
                actions.append(Node(package='slam_toolbox', executable='async_slam_toolbox_node', output='screen', parameters=[sim, dict(
                    odom_frame='odom', map_frame='map', base_frame='base_link', scan_topic='/scan', mode='mapping',
                    resolution=0.03, minimum_travel_distance=0.1, minimum_travel_heading=0.1, max_laser_range=12.0)]))
        if get('rviz').lower() == 'true':
            actions.append(Node(package='rviz2', executable='rviz2', arguments=['-d', os.path.join(share, 'config', 'slam.rviz')], parameters=[sim]))
        return actions


    def generate_launch_description():
        share = get_package_share_directory('luemmelbot_sim')
        defaults = dict(lidar='mid360s', course='terrain', setting='', seed='', gui='true', slam='true', rviz='true', x='', y='', z='', yaw='')
        return LaunchDescription(
            [DeclareLaunchArgument(name, default_value=value) for name, value in defaults.items()]
            # model://luemmelbot_sim resolves to this package's share folder
            + [AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.dirname(share)), OpaqueFunction(function=setup)])
''')
write('scripts/joint_state_relay.py', f'''
    #!/usr/bin/env python3
    """Turn Gazebo's joint states into the URDF's joints.

    The SDF suspension is a sliding joint in metres (+ is wheel up, 0 is the pose drawn in CAD).
    The URDF joint is the lower arm's angle in radians (+ is droop), and its mimic joints follow it.
    """
    import math

    ARM_M = {rep['arm_mm'] / 1000}
    Z_SHIFT_M = {rep['z_shift_mm'] / 1000:.5f}     # wheel height with level arms
    SUFFIX = '_suspension_slide'


    def convert(names, positions):
        """Return (names, positions) for the URDF. Pure function, so it can be tested without ROS."""
        out_names, out_positions = [], []
        for name, pos in zip(names, positions):
            if name.endswith(SUFFIX):
                out_names.append(name[:-len(SUFFIX)] + '_suspension')
                out_positions.append(math.asin(max(-1.0, min(1.0, (Z_SHIFT_M - pos) / ARM_M))))
            else:
                out_names.append(name)
                out_positions.append(pos)
        return out_names, out_positions


    def main():
        import rclpy
        from rclpy.node import Node
        from sensor_msgs.msg import JointState

        rclpy.init()
        node = Node('joint_state_relay')
        pub = node.create_publisher(JointState, 'joint_states', 10)

        def relay(msg):
            out = JointState(header=msg.header)
            out.name, out.position = convert(msg.name, msg.position)
            pub.publish(out)

        node.create_subscription(JointState, 'joint_states_raw', relay, 10)
        rclpy.spin(node)


    if __name__ == '__main__':
        main()
''')
write('scripts/drive_demo.py', '''
    #!/usr/bin/env python3
    """Drive a slow loop through the clear ring in the terrain world, so SLAM gets a loop closure.

    Steers from /ground_truth, because a skid-steer robot reaches only part of the commanded turn
    rate. This is only the test driver: SLAM itself never sees the ground truth.
    """
    import math

    SPEED, RADIUS = 0.25, 4.2
    HEADING_GAIN, RADIUS_GAIN, MAX_TURN = 1.5, 0.8, 1.0


    def circle_command(x, y, yaw, cx, cy):
        """Turn rate that holds an anticlockwise circle around (cx, cy). No ROS, so it can be tested alone."""
        rx, ry = x - cx, y - cy
        tangent = math.atan2(ry, rx) + math.pi / 2
        heading_error = math.atan2(math.sin(tangent - yaw), math.cos(tangent - yaw))
        radius_error = math.hypot(rx, ry) - RADIUS
        turn = SPEED / RADIUS + HEADING_GAIN * heading_error + RADIUS_GAIN * radius_error
        return max(-MAX_TURN, min(MAX_TURN, turn))


    def main():
        import rclpy
        from geometry_msgs.msg import Twist
        from nav_msgs.msg import Odometry
        from rclpy.node import Node

        rclpy.init()
        node = Node('drive_demo')
        pub = node.create_publisher(Twist, 'cmd_vel', 10)
        centre = []

        def on_pose(msg):
            p, q = msg.pose.pose.position, msg.pose.pose.orientation
            yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y**2 + q.z**2))
            if not centre:   # the robot starts on the circle, so the centre is RADIUS to its left
                centre[:] = [p.x - RADIUS * math.sin(yaw), p.y + RADIUS * math.cos(yaw)]
            cmd = Twist()
            cmd.linear.x, cmd.angular.z = SPEED, circle_command(p.x, p.y, yaw, *centre)
            pub.publish(cmd)

        node.create_subscription(Odometry, 'ground_truth', on_pose, 10)
        try:
            rclpy.spin(node)
        except KeyboardInterrupt:
            pub.publish(Twist())


    if __name__ == '__main__':
        main()
''')
expected = {k: round(v['rest_base_z_m'], 4) for k, v in rep['variants'].items()}
low, high = math.radians(rep['bump_deg']) - .01, math.radians(rep['droop_deg']) + .01
write('scripts/verify_sim.py', f'''
    #!/usr/bin/env python3
    """Run with the sim up and the robot parked on flat ground: checks what could not be tested without Gazebo.

    ros2 launch luemmelbot_sim sim.launch.py course:=flat lidar:=mid360s slam:=false rviz:=false
    ros2 run luemmelbot_sim verify_sim.py mid360s
    """
    import math, sys
    import rclpy
    from nav_msgs.msg import Odometry
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Imu, JointState, LaserScan, PointCloud2

    EXPECTED_BASE_Z = {expected!r}    # metres, from the analytic suspension model
    SPAWN_Z = {rep['spawn_z_m']:.4f}            # in case the odometry plugin reports relative to its start
    TOLERANCE_Z = 0.010                # front/rear pitch moves base_link a little
    WAIT_S = 15.0

    lidar = sys.argv[1] if len(sys.argv) > 1 else 'mid360s'
    expected_z = EXPECTED_BASE_Z[lidar]
    seen = dict(z=None, cloud=0, frame='', imu=None, imu_frame='', susp=dict(), wheels=0, scan=0)
    rclpy.init()
    node = Node('verify_sim', parameter_overrides=[rclpy.parameter.Parameter('use_sim_time', value=True)])
    node.create_subscription(Odometry, 'ground_truth', lambda m: seen.update(z=m.pose.pose.position.z), 10)


    def on_cloud(m):
        seen.update(cloud=m.width * m.height, frame=m.header.frame_id)


    def on_imu(m):
        a = m.linear_acceleration
        seen.update(imu=math.sqrt(a.x**2 + a.y**2 + a.z**2), imu_frame=m.header.frame_id)


    def on_joints(m):
        seen['susp'] = {{n: p for n, p in zip(m.name, m.position) if n.endswith('_suspension')}}
        seen['wheels'] = sum(n.endswith('_wheel_joint') for n in m.name)


    node.create_subscription(PointCloud2, 'lidar/points', on_cloud, qos_profile_sensor_data)
    node.create_subscription(LaserScan, 'scan', lambda m: seen.update(scan=len(m.ranges)), qos_profile_sensor_data)
    node.create_subscription(Imu, 'imu', on_imu, qos_profile_sensor_data)
    node.create_subscription(JointState, 'joint_states', on_joints, 10)
    start = node.get_clock().now()
    while rclpy.ok() and (node.get_clock().now() - start).nanoseconds < WAIT_S * 1e9:
        rclpy.spin_once(node, timeout_sec=0.1)

    fails = 0


    def check(name, ok, detail):
        global fails
        fails += not ok
        print(('PASS ' if ok else 'FAIL ') + name + f'  [{{detail}}]')


    z = seen['z']
    check('robot settled at the predicted height', z is not None and min(abs(z - expected_z), abs(z - (expected_z - SPAWN_Z))) < TOLERANCE_Z,
          f'{{z}} m, expected {{expected_z}} or {{expected_z - SPAWN_Z:.4f}} if relative to the start')
    check('LiDAR publishes points', seen['cloud'] > 1000, f"{{seen['cloud']}} points")
    check('LiDAR frame is lidar_link', seen['frame'] == 'lidar_link', seen['frame'])
    if lidar == 'a1':
        check('A1 publishes a laser scan on /scan', seen['scan'] > 1000, f"{{seen['scan']}} ranges")
    check('IMU reads gravity', seen['imu'] is not None and abs(seen['imu'] - 9.81) < 0.3, f"{{seen['imu']}} m/s2")
    check('IMU frame is imu_link', seen['imu_frame'] == 'imu_link', seen['imu_frame'])
    check('six suspension joints relayed', len(seen['susp']) == 6, str(len(seen['susp'])))
    check('six wheel joints relayed', seen['wheels'] == 6, str(seen['wheels']))
    check('suspension is between the stops', bool(seen['susp']) and all({low:.4f} < p < {high:.4f} for p in seen['susp'].values()),
          ', '.join(f'{{n}}={{p:.3f}}' for n, p in sorted(seen['susp'].items())))
    print('all checks passed' if not fails else f'{{fails}} checks failed')
    sys.exit(1 if fails else 0)
''')
write('README.md', f'''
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
    - The sliding joint ignores the arm's sideways scrub, about {rep['scrub_mm']['full_droop_from_rest']:.0f} mm from rest to full droop.
    - The Mid-360S scans in a non-repeating pattern. In sim it is a grid with the same field of view and point rate.
    - The HAT IMU is simulated. The Mid-360S also has its own IMU, which is not modelled.
''')
print('ros files written')
