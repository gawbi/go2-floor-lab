"""시뮬레이터 노드: 진짜 Go2 자리에 앉아 있어요
물리는 1초에 200번, 상태는 1초에 50번 보내요"""
import numpy as np
import mujoco
import rclpy
from rclpy.node import Node
from rclpy.qos import (QoSProfile,
                       ReliabilityPolicy as Rel)
from rclpy.time import Time
from sensor_msgs.msg import JointState
from nav_msgs.msg import Odometry
from safe_stop import safe_stop

ROBOT = 'mujoco_menagerie/unitree_go2/scene.xml'
Q0 = np.array([.1, .8, -1.5, -.1, .8, -1.5,
               .1, 1., -1.5, -.1, 1., -1.5])
FAST = QoSProfile(depth=1,
                  reliability=Rel.BEST_EFFORT)
SURE = QoSProfile(depth=1,
                  reliability=Rel.RELIABLE)


class Sim(Node):
    def __init__(self):
        super().__init__('go2_sim')
        self.guard = self.declare_parameter(
            'watchdog', True).value
        self.file = self.declare_parameter(
            'log', '').value

        self.m = mujoco.MjModel.from_xml_path(ROBOT)
        self.m.opt.timestep = .005
        self.m.dof_armature[6:] = .1
        self.m.dof_damping[6:] = 0
        self.m.dof_frictionloss[6:] = 0
        self.d = mujoco.MjData(self.m)
        self.d.qpos[2], self.d.qpos[7:] = .36, Q0
        self.names = [self.m.joint(i).name
                      for i in range(1, 13)]
        self.target = Q0.copy()
        self.heard = None         # 마지막 명령 시각
        self.quiet = 0.0          # 끊긴 뒤 흐른 시간
        self.late, self.path = [], []

        self.joint = self.create_publisher(
            JointState, '/joint_states', FAST)
        self.odom = self.create_publisher(
            Odometry, '/odom', FAST)
        self.create_subscription(
            JointState, '/joint_targets',
            self.on_target, SURE)
        self.count = 0
        self.create_timer(.005, self.tick)

    def on_target(self, msg):
        """명령이 도착했을 때"""
        now = self.get_clock().now()
        sent = Time.from_msg(msg.header.stamp)
        self.late.append(
            (now - sent).nanoseconds / 1e6)
        self.target = np.array(msg.position)
        self.heard = now

    def silent(self):
        """명령이 0.1초 넘게 안 왔나?"""
        if not self.guard or self.heard is None:
            return False
        gap = self.get_clock().now() - self.heard
        return gap.nanoseconds > 1e8

    def tick(self):
        """0.005초에 한 번: 물리 한 걸음"""
        d = self.d
        q, w = d.qpos[7:], d.qvel[6:]
        if self.silent():         # 서고, 그다음 앉기
            self.quiet += .005
            d.ctrl[:] = safe_stop(q, w, self.quiet)
        else:                     # 제일 새 명령으로
            self.quiet = 0.0
            d.ctrl[:] = 50 * (self.target - q) - w
        if self.heard:            # 첫 명령부터 출발
            mujoco.mj_step(self.m, d)

        self.count += 1
        if self.count % 4 == 0:   # 네 걸음에 한 번
            self.path.append(d.qpos.copy())
            self.send()

    def send(self):
        now = self.get_clock().now().to_msg()
        d = self.d
        o = Odometry()
        o.header.stamp = now
        o.header.frame_id = 'odom'
        o.child_frame_id = 'base'
        p, r = o.pose.pose.position, o.pose.pose
        p.x, p.y, p.z = map(float, d.qpos[:3])
        r = r.orientation
        r.w, r.x, r.y, r.z = map(float, d.qpos[3:7])
        back, v = np.zeros(4), np.zeros(3)
        mujoco.mju_negQuat(back, d.qpos[3:7])
        mujoco.mju_rotVecQuat(v, d.qvel[:3], back)
        t = o.twist.twist
        t.linear.x, t.linear.y, t.linear.z = map(
            float, v)
        a = t.angular
        a.x, a.y, a.z = map(float, d.qvel[3:6])
        self.odom.publish(o)

        j = JointState()
        j.header.stamp = now
        j.name = self.names
        j.position = d.qpos[7:].tolist()
        j.velocity = d.qvel[6:].tolist()
        self.joint.publish(j)


def main():
    rclpy.init()
    node = Sim()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt,
            rclpy.executors.ExternalShutdownException):
        pass
    if node.file:
        np.savez(node.file, late=node.late,
                 path=node.path)


if __name__ == '__main__':
    main()
