"""걸음 크기를 반으로 줄여도 같은 답일까? (수렴 시험)
실행: python src/step_check.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0


def far(dt, mu=.6, sec=5):
    """정책은 늘 1초에 50번. 물리만 더 잘게"""
    m, n = load(mu, dt), round(.02 / dt)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last = np.zeros(12)
    for _ in range(sec * 50):
        last = brain(observe(d, (.5, 0, 0), last))
        for _ in range(n):
            d.ctrl[:] = 50 * (Q0 + .25 * last - d.qpos[7:]) \
                - d.qvel[6:]
            mujoco.mj_step(m, d)
    return d.qpos[0]


if __name__ == '__main__':
    old = None
    for dt in (.02, .01, .005, .0025, .00125, .000625):
        try:
            x = far(dt)
        except Exception as e:
            x = float('nan')
        more = '' if old is None else f'   앞과 {100 * abs(x / old - 1):4.1f}% 다름'
        print(f'한 걸음 {1000 * dt:6.3f} ms: {x:.3f} m{more}')
        old = x
