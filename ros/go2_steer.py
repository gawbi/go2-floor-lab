"""방향 노드: 삐뚤어진 만큼 되돌려서 똑바로 가게 해요
정책도 시뮬레이터도 안 고치고, 노드 하나만 더해요"""
import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from go2_sim import FAST


class Steer(Node):
    def __init__(self):
        super().__init__('go2_steer')
        self.speed = self.declare_parameter('speed', .5).value
        self.k = self.declare_parameter('k', 1.0).value
        self.create_subscription(
            Odometry, '/odom', self.on_odom, FAST)
        self.out = self.create_publisher(
            Twist, '/cmd_vel', FAST)

    def on_odom(self, msg):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y),
                         1 - 2 * (q.y ** 2 + q.z ** 2))
        cmd = Twist()
        cmd.linear.x = self.speed
        w = -self.k * yaw - self.k * p.y   # 방향, 그리고 옆으로 샌 거리
        cmd.angular.z = max(-1.0, min(1.0, w))
        self.out.publish(cmd)


def main():
    rclpy.init()
    try:
        rclpy.spin(Steer())
    except (KeyboardInterrupt,
            rclpy.executors.ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
