#!/usr/bin/env python3
"""Turn Gazebo's joint states into the URDF's joints.

The SDF suspension is a sliding joint in metres (+ is wheel up, 0 is the pose drawn in CAD).
The URDF joint is the lower arm's angle in radians (+ is droop), and its mimic joints follow it.
"""
import math

ARM_M = 0.06
Z_SHIFT_M = 0.00247     # wheel height with level arms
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
