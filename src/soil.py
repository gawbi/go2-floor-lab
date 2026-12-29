"""꺼지는 바닥. 발이 들어간 깊이로 힘을 계산해요."""
import numpy as np, mujoco
from walk import load, FEET

FOOT_R = 0.022                      # 발 반지름 2.2 cm


class Soil:
    def __init__(self, k, mu=0.6, c=60,
                 slow=0.1, memory=True):
        self.k = k            # 단단함 (N/m)
        self.mu = mu          # 마찰
        self.c = c            # 감쇠
        self.slow = slow      # 마찰을 부드럽게
        self.memory = memory  # 흙이면 True
        self.deepest = np.zeros(4)

    def push(self, i, bottom, v):
        """발 i에 줄 힘 (x, y, z)"""
        depth = -bottom
        if depth <= 0:        # 발이 땅 위에
            self.deepest[i] = 0
            return np.zeros(3)

        top = max(self.deepest[i], depth)
        self.deepest[i] = top

        up = self.k * depth   # 스프링이면 끝
        if self.memory:       # 흙은 다르다
            back = top - depth
            up = self.k * top - 4 * self.k * back
            up = max(up, 0)
        if v[2] < 0:          # 들어갈 때만
            up += self.c * -v[2]

        side = np.hypot(v[0], v[1])
        side = max(side, self.slow)
        grip = self.mu * up / side
        return np.array([-grip * v[0],
                         -grip * v[1], up])


def load_soft(mu=0.6, dt=0.0025):
    """발이 딱딱한 바닥과 안 부딪치는 로봇."""
    m = load(mu, dt)
    for f in FEET:
        m.geom(f).contype[0] = 0
        m.geom(f).conaffinity[0] = 0
    return m


GEOM = mujoco.mjtObj.mjOBJ_GEOM


def feel(soil, fresh=True):
    """물리 계산 직전마다 불리는 함수"""
    def before(m, d):
        if fresh:         # 지금 자세로 새로 계산
            mujoco.mj_forward(m, d)
        d.xfrc_applied[:] = 0
        for i, name in enumerate(FEET):
            g = m.geom(name).id
            body = m.geom_bodyid[g]
            foot = d.geom_xpos[g]
            v = np.zeros(6)
            mujoco.mj_objectVelocity(
                m, d, GEOM, g, v, 0)
            F = soil.push(
                i, foot[2] - FOOT_R, v[3:])
            arm = foot - d.xipos[body]
            d.xfrc_applied[body, :3] += F
            d.xfrc_applied[body, 3:] += np.cross(arm, F)
    return before
