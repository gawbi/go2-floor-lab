"""준비가 끝나야만 켜지는 노드 (ROS 2의 생명주기)
실행: python3 ros/careful_node.py
다른 창에서: ros2 lifecycle set /policy configure
             ros2 lifecycle set /policy activate"""
import os
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.lifecycle import LifecycleNode, TransitionCallbackReturn
from std_msgs.msg import Float32MultiArray

OK, NO = TransitionCallbackReturn.SUCCESS, \
    TransitionCallbackReturn.FAILURE


class Policy(LifecycleNode):
    def __init__(self):
        super().__init__('policy')
        self.declare_parameter('file', 'policy.onnx')
        self.seen = 0

    def on_configure(self, state):
        """준비: 파일이 있나? 몸 상태는 오나?"""
        name = self.get_parameter('file').value
        if not os.path.exists(name):
            self.get_logger().error(f'정책 파일이 없어요: {name}')
            return NO
        self.sub = self.create_subscription(
            Float32MultiArray, '/joints', self.on_body, 1)
        self.pub = self.create_lifecycle_publisher(
            Float32MultiArray, '/goal', 1)
        return OK

    def on_activate(self, state):
        """출발: 몸 상태를 열 번은 받아봤어야 해요"""
        if self.seen < 10:
            self.get_logger().error(f'몸 상태가 {self.seen}번뿐이에요')
            return NO
        return super().on_activate(state)

    def on_body(self, msg):
        self.seen += 1
        if self.pub.is_activated:        # 켜졌을 때만 명령
            self.pub.publish(msg)


if __name__ == '__main__':
    rclpy.init()
    try:
        rclpy.spin(Policy())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
