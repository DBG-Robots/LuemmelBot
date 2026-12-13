#!/usr/bin/env python3
"""Give the sim's wheel odometry and IMU honest covariances so the EKF can weigh them.

Gazebo's diff-drive odometry has all-zero covariances, which an EKF reads as "perfect".
/odom -> /odom_wheel : forward speed is fairly good, turn rate is poor (skid steer slips).
/imu  -> /imu_fused  : the gyro is trusted for turn rate.
"""
import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Imu

WHEEL_VX_VAR = 0.01        # (0.1 m/s)^2
WHEEL_VYAW_VAR = 1.0       # (1 rad/s)^2, skid steer slip makes wheel yaw rate unreliable
GYRO_VYAW_VAR = 0.0004     # (0.02 rad/s)^2


def main():
    rclpy.init()
    node = Node('sensor_covariance')
    odom_pub = node.create_publisher(Odometry, 'odom_wheel', 10)
    imu_pub = node.create_publisher(Imu, 'imu_fused', 10)

    def on_odom(msg):
        cov = [0.0] * 36
        cov[0] = WHEEL_VX_VAR          # vx
        cov[7] = 1e6                   # vy is not measured
        cov[35] = WHEEL_VYAW_VAR       # yaw rate
        msg.twist.covariance = cov
        odom_pub.publish(msg)

    def on_imu(msg):
        cov = [0.0] * 9
        cov[0] = cov[4] = 1e6
        cov[8] = GYRO_VYAW_VAR
        msg.angular_velocity_covariance = cov
        msg.orientation_covariance = [-1.0] + [0.0] * 8   # orientation not provided
        msg.linear_acceleration_covariance = [-1.0] + [0.0] * 8
        imu_pub.publish(msg)

    node.create_subscription(Odometry, 'odom', on_odom, 10)
    node.create_subscription(Imu, 'imu', on_imu, qos_profile_sensor_data)
    rclpy.spin(node)


if __name__ == '__main__':
    main()
