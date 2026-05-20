#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import termios
import tty
import select

# Настройки скорости
LINEAR_STEP = 0.1
ANGULAR_STEP = 0.8
MAX_LINEAR = 1.0
MAX_ANGULAR = 1.8

class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop_node')
        
        self.declare_parameter('cmd_vel_topic', '/cmd_vel_raw')
        cmd_vel_topic = self.get_parameter('cmd_vel_topic').value

        self.cmd_pub = self.create_publisher(Twist, cmd_vel_topic, 10)

        self.get_logger().info(f'Key Control publishing to: {cmd_vel_topic}')

        self.v = 0.0
        self.w = 0.0

        self.get_logger().info(
            "Keyboard Teleop Ready:\n"
            "W/S: вперед/назад, A/D: поворот, Z/C: разворот на месте, Q: стоп"
        )

        self.settings = termios.tcgetattr(sys.stdin)
        self.timer = self.create_timer(0.05, self.update)

    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        key = ''
        if rlist:
            key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def update(self):
        key = self.get_key()
        twist = Twist()

        if key.lower() == 'w':
            self.v += LINEAR_STEP
        elif key.lower() == 's':
            self.v -= LINEAR_STEP
        elif key.lower() == 'a':
            self.w += ANGULAR_STEP
        elif key.lower() == 'd':
            self.w -= ANGULAR_STEP
        elif key.lower() == 'z':
            self.v = 0.0
            self.w = MAX_ANGULAR
        elif key.lower() == 'c':
            self.v = 0.0
            self.w = -MAX_ANGULAR
        elif key.lower() == 'q':
            self.v = 0.0
            self.w = 0.0
        elif key == '\x03':
            self.get_logger().info("Exiting Teleop")
            rclpy.shutdown()
            return

        self.v = max(-MAX_LINEAR, min(MAX_LINEAR, self.v))
        self.w = max(-MAX_ANGULAR, min(MAX_ANGULAR, self.w))

        twist.linear.x = self.v
        twist.angular.z = self.w

        self.cmd_pub.publish(twist)


def main():
    rclpy.init()
    node = KeyboardTeleop()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
