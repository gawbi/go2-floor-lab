"""걷기 정책 세 개를 같은 모양의 플러그로 만들기
시험장은 정책 속을 몰라도 된다. act()만 부르면 끝

준비: git clone --depth 1
      https://github.com/fan-ziqi/rl_sar"""
import zipfile
import numpy as np
from walk import brain, to_body

RL_SAR = 'rl_sar/policy/go2/'
STEP = np.array([.125, .25, .25] * 4)


def read(path, shapes):
    """policy.pt는 사실 zip 파일. 숫자만 꺼내기"""
    z = zipfile.ZipFile(path)
    return [np.frombuffer(
        z.read(f'policy/data/{i}'), 'f4').reshape(s).copy()
        for i, s in enumerate(shapes)]


def layers(*sizes):
    out = []
    for a, b in zip(sizes, sizes[1:]):
        out += [(b, a), (b,)]
    return out


def net(w, x):
    for i in range(0, len(w), 2):
        x = w[i] @ x + w[i + 1]
        if i < len(w) - 2:
            x = np.where(x > 0, x, np.expm1(np.minimum(x, 0)))
    return x


class Newton:
    """1편부터 쓰던 정책"""
    kp, kd = 50, 1
    pose = np.array([.1, .8, -1.5, -.1, .8, -1.5,
                     .1, 1., -1.5, -.1, 1., -1.5])

    def reset(self):
        self.last = np.zeros(12)

    def act(self, s):
        """센서 값 s를 받아 목표 각도 12개를 낸다"""
        o = np.concatenate([
            s['vel'], s['gyro'], s['down'], s['cmd'],
            s['q'] - self.pose, s['dq'], self.last])
        self.last = brain(o)
        return self.pose + .25 * self.last


class RobotLab:
    """robot_lab에서 나온 정책. 속도 센서가 없어도 된다"""
    kp, kd = 20, .5
    pose = np.array([0, .8, -1.5] * 4)
    order = np.array([3, 4, 5, 0, 1, 2, 9, 10, 11, 6, 7, 8])
    w = None

    def reset(self):
        self.last = np.zeros(12)
        if self.w is None:
            RobotLab.w = read(RL_SAR + 'robot_lab/policy.pt',
                              layers(45, 512, 256, 128, 12))

    def act(self, s):
        k = self.order
        o = np.concatenate([
            s['gyro'] * .25, s['down'], s['cmd'],
            (s['q'] - self.pose)[k], s['dq'][k] * .05,
            self.last])
        self.last = net(self.w, o)
        goal = np.empty(12)
        goal[k] = self.pose + STEP * self.last
        return goal


class HimLoco:
    """지난 여섯 순간을 기억하는 정책"""
    kp, kd = 40, 1
    pose = Newton.pose
    w = None

    def reset(self):
        self.last = np.zeros(12)
        self.past = None
        if self.w is None:
            HimLoco.w = read(
                RL_SAR + 'himloco/himloco.pt',
                layers(64, 512, 256, 128, 12)
                + layers(270, 128, 64, 19))

    def act(self, s):
        o = np.concatenate([
            s['cmd'] * [2, 2, .25], s['gyro'] * .25,
            s['down'], s['q'] - self.pose,
            s['dq'] * .05, self.last])
        self.past = (np.tile(o, 6) if self.past is None
                     else np.concatenate([o, self.past[:225]]))
        e = net(self.w[8:], self.past)
        z = e[3:] / max(np.linalg.norm(e[3:]), 1e-12)
        self.last = net(self.w[:8], np.concatenate(
            [self.past[:45], e[:3], z]))
        return self.pose + STEP * self.last


ALL = {'newton': Newton, 'robot_lab': RobotLab,
       'himloco': HimLoco}
