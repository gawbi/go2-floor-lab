"""1조분의 1만 다르게 시작하면? 걷는 로봇과 쏟아지는 달걀
실행: python src/tiny_push.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from egg_test import shapes, pour

TINY = 1e-12


def walk(nudge, seconds=4):
    """무릎 하나를 1조분의 1 라디안만 다르게"""
    m = load()
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    d.qpos[9] += nudge
    last, log = np.zeros(12), []
    for _ in range(seconds * 50):
        last = brain(observe(d, (.5, 0, 0), last))
        for _ in range(4):
            d.ctrl[:] = 50 * (Q0 + .25 * last - d.qpos[7:]) \
                - d.qvel[6:]
            mujoco.mj_step(m, d)
        log.append(d.qpos[7:].copy())
    return np.array(log)


def eggs(nudge):
    """달걀 하나를 1조분의 1미터만 옆으로"""
    log, first = [], [True]

    def each(m, d):
        if first[0]:
            d.qpos[7] += nudge
            first[0] = False
        if len(log) * 10 <= round(d.time / m.opt.timestep):
            log.append(d.xpos[2:].copy())
    pour(shapes('usd/bucket.usda'), seconds=4, each=each)
    return np.array(log)


if __name__ == '__main__':
    print('똑같이 두 번 걸으면 차이:',
          np.abs(walk(0) - walk(0)).max())
    w = np.abs(walk(0) - walk(TINY)).max(1)
    e = np.linalg.norm(eggs(0) - eggs(TINY), axis=2).max(1)
    for s in (.5, 1, 1.5, 2, 3, 4):
        print(f'{s:3.1f}초 뒤   걷기 {w[round(s * 50) - 1]:.0e}   '
              f'달걀 {e[min(round(s * 50), len(e)) - 1]:.0e}')
    np.savez('results/tiny_push.npz', walk=w, eggs=e)
