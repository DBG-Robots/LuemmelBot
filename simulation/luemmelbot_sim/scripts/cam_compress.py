#!/usr/bin/env python3
"""JPEG-compress one simulated camera, like the real robot's usb_cam does.

/<camera>/image_sim (sensor_msgs/Image, from the Gazebo bridge)  ->  /<camera>/image_raw/compressed (CompressedImage)
cam1 looks forward and cam0 backward (the cam_switcher defaults), so cam_switcher works against the sim unchanged.
Parameters: camera (cam0 | cam1), quality (JPEG, 1-100). The header frame is <camera>_link, the URDF frame, because
Gazebo labels the frames with its own scoped name.
"""
import cv2
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CompressedImage, Image

ENCODINGS = {'rgb8': (3, cv2.COLOR_RGB2BGR), 'bgr8': (3, None), 'rgba8': (4, cv2.COLOR_RGBA2BGR),
             'bgra8': (4, cv2.COLOR_BGRA2BGR), 'mono8': (1, None)}


class CamCompress(Node):
    def __init__(self):
        super().__init__('cam_compress')
        cam = self.declare_parameter('camera', 'cam0').value
        self.quality = int(self.declare_parameter('quality', 80).value)
        self.frame_id = f'{cam}_link'
        self.pub = self.create_publisher(CompressedImage, f'/{cam}/image_raw/compressed', qos_profile_sensor_data)
        self.create_subscription(Image, f'/{cam}/image_sim', self.on_image, qos_profile_sensor_data)

    def on_image(self, msg):
        if msg.encoding not in ENCODINGS:
            self.get_logger().error(f'unsupported encoding {msg.encoding}', throttle_duration_sec=5.0)
            return
        channels, convert = ENCODINGS[msg.encoding]
        img = np.frombuffer(msg.data, np.uint8).reshape(msg.height, msg.step)[:, :msg.width * channels]
        img = img.reshape(msg.height, msg.width, channels) if channels > 1 else img
        if convert is not None:
            img = cv2.cvtColor(img, convert)
        ok, jpeg = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, self.quality])
        if not ok:
            return
        out = CompressedImage()
        out.header = msg.header
        out.header.frame_id = self.frame_id
        out.format = 'jpeg' if channels == 1 else 'bgr8; jpeg compressed bgr8'
        out.data = jpeg.tobytes()
        self.pub.publish(out)


def main():
    rclpy.init()
    try:
        rclpy.spin(CamCompress())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
