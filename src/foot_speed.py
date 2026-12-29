"""발은 땅을 얼마나 빨리 밟을까? 닿기 직전의 속도 재기
실행: python src/foot_speed.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0, FEET

GEOM = mujoco.mjtObj.mjOBJ_GEOM


def steps(speed, sec=8, mu=.8):
    m = load(mu, .0025)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    foot = [m.geom(f).id for f in FEET]
    last, up, down = np.zeros(12), [True] * 4, []
    for i in range(sec * 50):
        last = brain(observe(d, (speed, 0, 0), last))
        for _ in range(8):
            v = np.zeros((4, 6))
            for j, g in enumerate(foot):
                mujoco.mj_objectVelocity(m, d, GEOM, g, v[j], 0)
            d.ctrl[:] = 50 * (Q0 + .25 * last - d.qpos[7:]) \
                - d.qvel[6:]
            mujoco.mj_step(m, d)
            on = {c.geom2 for c in d.contact} | \
                 {c.geom1 for c in d.contact}
            for j, g in enumerate(foot):
                if up[j] and g in on and i > 100:
                    down.append(-v[j, 5])      # 방금 닿았다!
                up[j] = g not in on
    return np.array(down), d.qpos[0] / sec


if __name__ == '__main__':
    for speed in (.3, .5, 1., 1.5):
        v, real = steps(speed)
        v = v[v > .02]
        push = 6.4 * 1600 * .0015 * v ** 2
        print(f'명령 {speed} m/s (실제 {real:.2f}): 내려찍는 속도 '
              f'보통 {np.median(v):.2f}, 빠르면 {np.quantile(v, .9):.2f} m/s '
              f'-> 흙이 더 버티는 힘 {np.median(push):.1f}, '
              f'{np.quantile(push, .9):.1f} N   ({len(v)}번)')
