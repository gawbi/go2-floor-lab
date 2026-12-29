"""정책 노드: 상태를 받아 다음 자세를 정해요
시뮬레이터인지 진짜 로봇인지는 몰라요"""
import numpy as np
import onnxruntime as ort
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from go2_sim import Q0, FAST, SURE

POLICY = ('newton-assets/unitree_go2/'
          'rl_policies/mjw_go2.onnx')


def down(q):
    """몸에서 본 아래쪽 방향"""
    return np.array([
        2 * (q.w * q.y - q.x * q.z),
        -2 * (q.w * q.x + q.y * q.z),
        2 * (q.x ** 2 + q.y ** 2) - 1])


class Policy(Node):
    def __init__(self):
        super().__init__('go2_policy')
        self.speed = self.declare_parameter(
            'speed', .5).value
        self.declare_parameter('delay_ms', 0.)
        o = ort.SessionOptions()
        o.intra_op_num_threads = 1
        self.net = ort.InferenceSession(
            POLICY, o,
            providers=['CPUExecutionProvider'])
        self.last, self.body = np.zeros(12), None
        self.want = [self.speed, 0, 0]   # 앞, 옆, 돌기

        self.create_subscription(
            Odometry, '/odom', self.on_odom, FAST)
        self.create_subscription(
            JointState, '/joint_states',
            self.on_joint, FAST)
        self.create_subscription(    # 조종은 남이 해도 된다
            Twist, '/cmd_vel', self.on_cmd, FAST)
        self.out = self.create_publisher(
            JointState, '/joint_targets', SURE)

    def on_cmd(self, msg):
        self.want = [msg.linear.x, msg.linear.y, msg.angular.z]

    def on_odom(self, msg):
        self.body = msg           # 제일 새 것만 기억

    def on_joint(self, msg):
        """관절 상태가 올 때마다 생각하기"""
        if self.body is None:
            return
        t = self.body.twist.twist
        q = self.body.pose.pose.orientation
        obs = np.concatenate([
            [t.linear.x, t.linear.y, t.linear.z],
            [t.angular.x, t.angular.y, t.angular.z],
            down(q),
            self.want,
            np.array(msg.position) - Q0,
            msg.velocity,
            self.last]).astype('f4')
        self.last = self.net.run(
            None, {'observation': obs[None]})[0][0]

        cmd = JointState()
        cmd.header = msg.header   # 받은 시각을 그대로
        cmd.name = msg.name
        cmd.position = (Q0 + .25 * self.last).tolist()
        late = self.get_parameter('delay_ms').value
        if late > 0:              # 실험: 일부러 늦추기
            once = self.create_timer(
                late / 1000,
                lambda: (once.cancel(),
                         self.out.publish(cmd)))
        else:
            self.out.publish(cmd)


def main():
    rclpy.init()
    try:
        rclpy.spin(Policy())
    except (KeyboardInterrupt,
            rclpy.executors.ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
