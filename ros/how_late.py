"""도착한 소식이 몇 ms 늦었는지 계속 재기. 제일 늦은 때를 기억해요
실행: python3 ros/how_late.py        (보내는 쪽도 같이 켜져요)"""
import random
import threading
import time
import rclpy
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.time import Time
from sensor_msgs.msg import JointState


class Listener(Node):
    def __init__(self):
        super().__init__('how_late')
        self.worst, self.seen = 0., 0
        self.create_subscription(JointState, '/joint_states', self.on, 10)

    def on(self, msg):
        now = self.get_clock().now()
        sent = Time.from_msg(msg.header.stamp)
        late = (now - sent).nanoseconds / 1e6
        self.worst = max(.999 * self.worst, late)
        self.seen += 1
        if self.seen % 100 == 0:
            print(f'방금 {late:4.1f} ms, 제일 늦을 때 {self.worst:4.1f} ms',
                  flush=True)


class Sender(Node):
    """도장을 찍고, 일부러 조금씩 늦게 부치는 로봇"""
    def __init__(self):
        super().__init__('robot')
        self.pub = self.create_publisher(JointState, '/joint_states', 10)
        threading.Thread(target=self.go, daemon=True).start()

    def go(self):
        while rclpy.ok():
            msg = JointState()
            msg.header.stamp = self.get_clock().now().to_msg()
            time.sleep(random.uniform(.002, .012))
            self.pub.publish(msg)
            time.sleep(.008)


if __name__ == '__main__':
    rclpy.init()
    ex = MultiThreadedExecutor()
    for n in (Sender(), Listener()):
        ex.add_node(n)
    try:
        ex.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
