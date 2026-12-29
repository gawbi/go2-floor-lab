"""1 m 가는 동안 발이 얼마나 헛도나.
실행: python src/slip.py"""
import numpy as np
import mujoco
from walk import load, walk, FEET


def slipped(mu):
    m = load(mu)
    feet = [m.geom(f).id for f in FEET]
    total, v = [0.0], np.zeros(6)

    def each(step, d):
        for c in d.contact[:d.ncon]:
            for g in feet:
                if g in (c.geom1, c.geom2):
                    # 땅에 닿은 발이 옆으로 움직인 속도
                    mujoco.mj_objectVelocity(
                        m, d, mujoco.mjtObj.mjOBJ_GEOM,
                        g, v, 0)
                    total[0] += np.hypot(*v[3:5]) * 0.02
    d = walk(m, 20, each=each)
    go = np.hypot(*d.qpos[:2])
    return total[0] / 4 / go, go


if __name__ == '__main__':
    for mu in (0.1, 0.2, 0.3, 0.5, 1.0):
        s, go = slipped(mu)
        print(f'마찰 {mu:.1f}: {go:4.1f} m 감, 1 m마다 '
              f'발 하나가 {100 * s:3.0f} cm 헛돎')
