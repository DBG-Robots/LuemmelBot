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
