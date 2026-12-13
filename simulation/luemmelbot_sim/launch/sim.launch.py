"""Gazebo, the chosen LiDAR and course, robot_state_publisher, SLAM and RViz.

ros2 launch luemmelbot_sim sim.launch.py lidar:=mid360s course:=labyrinth
  lidar:=mid360s | a1                  3D with RTAB-Map, or 2D with slam_toolbox
  course:=terrain | flat | incline_center | ramps_crossover | elevated_ramps | stairs | align |
          k_rails | hurdle_terrain | labyrinth
  setting:=<see rmrc_courses.py --list>   seed:=<number> re-randomises elevated_ramps and labyrinth
  gui:=true|false  slam:=true|false  rviz:=true|false  fuse:=true|false (a1: EKF of wheel odom + gyro)  x:= y:= z:= yaw:=  override the spawn pose
"""
import importlib.util, json, math, os, tempfile
from ament_index_python.packages import get_package_prefix, get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument, EmitEvent, ExecuteProcess, LogInfo,
                            OpaqueFunction, RegisterEventHandler)
from launch.events import matches_action
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import LifecycleNode, Node
from launch_ros.event_handlers import OnStateTransition
from launch_ros.events.lifecycle import ChangeState
from lifecycle_msgs.msg import Transition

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
    fuse = lidar == 'a1' and get('fuse').lower() == 'true'
    # server and GUI are separate processes: a combined `gz sim` forks its server, which survives Ctrl+C
    # and keeps serving the old course (same world name) to the next launch
    server_flags = ['-r', '-s', '-v', '3'] + ([] if gui else ['--headless-rendering'])
    pose = [item for key, flag in POSE_FLAGS.items() for item in (flag, f'{spawn[key]:.5f}')]
    actions = [
        LogInfo(msg=f'luemmelbot_sim: lidar {lidar}, course {course}, wheels {wheels}, spawn {json.dumps(spawn)}'),
        ExecuteProcess(cmd=['gz', 'sim'] + server_flags + [world], output='screen', sigterm_timeout='15', sigkill_timeout='10'),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-world', 'dbg_world', '-name', 'luemmelBot', '-file', os.path.join(share, 'models', f'{lidar}_{wheels}.sdf')] + pose),
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
             parameters=[dict(config_file=os.path.join(share, 'config', f'bridge_{lidar}.yaml'))],
             # with fusion the EKF owns odom -> base_link, so the raw wheel TF must stay off /tf
             remappings=[('/tf', '/wheel_tf')] if fuse else []),
        Node(package='robot_state_publisher', executable='robot_state_publisher', parameters=[sim, dict(robot_description=urdf)]),
        Node(package='luemmelbot_sim', executable='joint_state_relay.py', parameters=[sim]),
    ]
    # JPEG-compress the cameras to /cam0/image_raw/compressed and /cam1/image_raw/compressed, as the real robot's usb_cam does
    # (cam1 looks forward, cam0 backward, the cam_switcher defaults)
    actions += [Node(package='luemmelbot_sim', executable='cam_compress.py', name=f'{cam}_compress',
                     parameters=[sim, dict(camera=cam)]) for cam in ('cam0', 'cam1')]
    if gui:
        actions.append(ExecuteProcess(cmd=['gz', 'sim', '-g', '-v', '3'], output='screen'))
    if fuse:
        actions += [
            Node(package='luemmelbot_sim', executable='sensor_covariance.py', parameters=[sim]),
            Node(package='robot_localization', executable='ekf_node', name='ekf_filter_node', output='screen',
                 parameters=[os.path.join(share, 'config', 'ekf.yaml')]),
        ]
    if get('slam').lower() == 'true':
        if lidar == 'mid360s':
            icp = {
                # 2D ICP on the wall-only scan (wall_scan.py): the 3D cloud is mostly floor, which gives ICP nothing to hold on to.
                # The wheel odometry (wheel_odom -> base_link) is only the motion guess; ICP publishes the correction
                # odom -> wheel_odom, so a robot pushing against a wall or slipping is pulled back by what the LiDAR sees.
                'frame_id': 'base_link', 'odom_frame_id': 'odom', 'wait_for_transform': 0.2, 'expected_update_rate': 20.0,
                'guess_frame_id': 'wheel_odom',
                'subscribe_scan': True, 'subscribe_scan_cloud': False, 'Reg/Force3DoF': 'true',
                'Icp/PointToPlane': 'false', 'Icp/Iterations': '50', 'Icp/VoxelSize': '0', 'Icp/Epsilon': '0.001',
                'Icp/MaxTranslation': '0.5', 'Icp/MaxCorrespondenceDistance': '0.1', 'Icp/OutlierRatio': '0.7',
                'Icp/CorrespondenceRatio': '0.05', 'Odom/ScanKeyFrameThr': '0.9', 'OdomF2M/ScanSubtractRadius': '0.02',
                'OdomF2M/ScanMaxSize': '2000', 'OdomF2M/BundleAdjustment': 'false',
            }
            mapping = {
                'frame_id': 'base_link', 'subscribe_depth': False, 'subscribe_rgb': False, 'subscribe_odom_info': True,
                'subscribe_scan_cloud': True, 'approx_sync': True, 'wait_for_transform': 0.2,
                'RGBD/ProximityBySpace': 'false', 'RGBD/ProximityMaxGraphDepth': '0', 'RGBD/ProximityPathMaxNeighbors': '1', 'RGBD/AngularUpdate': '0.05',
                'RGBD/LinearUpdate': '0.05', 'RGBD/CreateOccupancyGrid': 'false', 'Mem/NotLinkedNodesKept': 'false',
                'Mem/STMSize': '30', 'Mem/LaserScanNormalK': '20', 'Reg/Strategy': '1', 'Icp/VoxelSize': '0.05',
                'Icp/PointToPlaneK': '20', 'Icp/PointToPlaneRadius': '0', 'Icp/PointToPlane': 'true', 'Icp/Iterations': '10',
                'Icp/Epsilon': '0.001', 'Icp/MaxTranslation': '3', 'Icp/MaxCorrespondenceDistance': '0.5',
                'Icp/OutlierRatio': '0.7', 'Icp/CorrespondenceRatio': '0.2',
            }
            # in the 30 cm lanes only the lane itself counts: scenery seen over the 20 cm walls must not steer the scan matcher
            lane = course not in ('labyrinth', 'terrain', 'flat')
            wall_scan = dict(lateral_gate=0.30 if lane else 0.0, range_max=3.0 if lane else 12.0)
            # the bridged wheel /odom must not share a topic with the ICP odometry: both would reach RTAB-Map
            icp_topics = [('odom', '/icp_odom'), ('odom_info', '/icp_odom_info')]
            remaps = [('scan_cloud', '/lidar/points'), ('imu', '/imu')]
            actions += [
                Node(package='luemmelbot_sim', executable='wall_scan.py', output='screen', parameters=[sim, wall_scan]),
                Node(package='rtabmap_odom', executable='icp_odometry', output='screen', parameters=[sim, icp],
                     remappings=[('scan', '/wall_scan'), ('imu', '/imu')] + icp_topics),
                Node(package='rtabmap_slam', executable='rtabmap', output='screen', arguments=['-d'], parameters=[sim, mapping],
                     remappings=remaps + icp_topics),
            ]
        else:
            # slam_toolbox is a lifecycle node on Jazzy: it must be configured, then activated
            slam_node = LifecycleNode(package='slam_toolbox', executable='async_slam_toolbox_node', name='slam_toolbox',
                namespace='', output='screen', parameters=[sim, dict(
                    odom_frame='odom', map_frame='map', base_frame='base_link', scan_topic='/scan', mode='mapping',
                    resolution=0.03, minimum_travel_distance=0.1, minimum_travel_heading=0.1, max_laser_range=12.0)])
            actions += [
                slam_node,
                EmitEvent(event=ChangeState(lifecycle_node_matcher=matches_action(slam_node),
                                            transition_id=Transition.TRANSITION_CONFIGURE)),
                RegisterEventHandler(OnStateTransition(
                    target_lifecycle_node=slam_node, start_state='configuring', goal_state='inactive',
                    entities=[EmitEvent(event=ChangeState(lifecycle_node_matcher=matches_action(slam_node),
                                                          transition_id=Transition.TRANSITION_ACTIVATE))])),
            ]
    if get('rviz').lower() == 'true':
        actions.append(Node(package='rviz2', executable='rviz2', arguments=['-d', os.path.join(share, 'config', 'slam.rviz')], parameters=[sim]))
    return actions


def generate_launch_description():
    share = get_package_share_directory('luemmelbot_sim')
    defaults = dict(lidar='mid360s', course='terrain', setting='', seed='', gui='true', slam='true', rviz='true', fuse='true', x='', y='', z='', yaw='')
    return LaunchDescription(
        [DeclareLaunchArgument(name, default_value=value) for name, value in defaults.items()]
        # model://luemmelbot_sim resolves to this package's share folder
        + [AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.dirname(share)), OpaqueFunction(function=setup)])
