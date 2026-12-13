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

EXPECTED_BASE_Z = {'mid360s': 0.079, 'a1': 0.0806}    # metres, from the analytic suspension model
SPAWN_Z = 0.0860            # in case the odometry plugin reports relative to its start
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
    seen['susp'] = {n: p for n, p in zip(m.name, m.position) if n.endswith('_suspension')}
    seen['wheels'] = sum(n.endswith('_wheel_joint') for n in m.name)


node.create_subscription(PointCloud2, 'lidar/points', on_cloud, qos_profile_sensor_data)
node.create_subscription(LaserScan, 'scan', lambda m: seen.update(scan=len(m.ranges)), qos_profile_sensor_data)
node.create_subscription(Imu, 'imu', on_imu, qos_profile_sensor_data)
node.create_subscription(JointState, 'joint_states', on_joints, 10)
# With use_sim_time the clock reads 0 until the first /clock message arrives. If the sim has been running
# for a while, taking `start` before that would make the first message jump past WAIT_S and end the loop.
while rclpy.ok() and node.get_clock().now().nanoseconds == 0:
    rclpy.spin_once(node, timeout_sec=0.1)
start = node.get_clock().now()
while rclpy.ok() and (node.get_clock().now() - start).nanoseconds < WAIT_S * 1e9:
    rclpy.spin_once(node, timeout_sec=0.1)

fails = 0


def check(name, ok, detail):
    global fails
    fails += not ok
    print(('PASS ' if ok else 'FAIL ') + name + f'  [{detail}]')


z = seen['z']
check('robot settled at the predicted height', z is not None and min(abs(z - expected_z), abs(z - (expected_z - SPAWN_Z))) < TOLERANCE_Z,
      f'{z} m, expected {expected_z} or {expected_z - SPAWN_Z:.4f} if relative to the start')
check('LiDAR publishes points', seen['cloud'] > 1000, f"{seen['cloud']} points")
check('LiDAR frame is lidar_link', seen['frame'] == 'lidar_link', seen['frame'])
if lidar == 'a1':
    check('A1 publishes a laser scan on /scan', seen['scan'] > 1000, f"{seen['scan']} ranges")
check('IMU reads gravity', seen['imu'] is not None and abs(seen['imu'] - 9.81) < 0.3, f"{seen['imu']} m/s2")
check('IMU frame is imu_link', seen['imu_frame'] == 'imu_link', seen['imu_frame'])
check('six suspension joints relayed', len(seen['susp']) == 6, str(len(seen['susp'])))
check('six wheel joints relayed', seen['wheels'] == 6, str(seen['wheels']))
check('suspension is between the stops', bool(seen['susp']) and all(-0.1430 < p < 0.7430 for p in seen['susp'].values()),
      ', '.join(f'{n}={p:.3f}' for n, p in sorted(seen['susp'].items())))
print('all checks passed' if not fails else f'{fails} checks failed')
sys.exit(1 if fails else 0)
