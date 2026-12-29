"""시뮬 속 시간은 진짜보다 몇 배 빨리 갈까?
실행: python src/clocks.py"""
import time
import numpy as np
import mujoco
from walk import load, observe, brain, Q0


def run(dt, sim_seconds=10):
    """물리 간격 dt로 걷게 하고, 몇 배속인지 재기"""
    m = load(0.8, dt)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    skip = round(0.02 / dt)         # 생각 한 번에 물리 몇 번
    last, think, phys = np.zeros(12), 0.0, 0.0
    for _ in range(round(sim_seconds / 0.02)):
        t = time.perf_counter()
        last = brain(observe(d, (0.5, 0, 0), last))
        think += time.perf_counter() - t
        t = time.perf_counter()
        for _ in range(skip):
            d.ctrl[:] = 50 * (Q0 + 0.25 * last
                              - d.qpos[7:]) - d.qvel[6:]
            mujoco.mj_step(m, d)
        phys += time.perf_counter() - t
    return skip, sim_seconds / (think + phys), think, phys


if __name__ == '__main__':
    for dt in (0.005, 0.0025, 0.001):
        skip, fast, a, b = run(dt)
        print(f'간격 {1000 * dt:.1f} ms: 생각 한 번에 물리 '
              f'{skip:2d}번, {fast:4.0f}배속 '
              f'(생각 {a:.2f}초, 물리 {b:.2f}초)')
