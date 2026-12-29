"""대각선으로 걸으면 바닥이 더 미끄러울까?
마찰의 모양(네모, 동그라미)만 바꿔서 걸어봐요
실행: python src/diagonal.py"""
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import tilt, belly_touches


def trial(a):
    """0 = 네모, 1 = 동그라미. 10초 동안 간 거리"""
    cone, way, mu, seed = a
    rng = np.random.default_rng(seed)
    m = load(mu)
    m.opt.cone = cone
    m.opt.impratio = 1
    m.body('base').mass[0] += rng.uniform(-1, 3)
    d = mujoco.MjData(m)
    d.qpos[2] = .36
    d.qpos[7:] = Q0 * rng.uniform(.9, 1.1, 12)
    r = np.radians(way)
    cmd = np.array([np.cos(r), np.sin(r), 0]) * .5
    last = np.zeros(12)
    for i in range(500):
        yaw = 2 * np.arctan2(d.qpos[6], d.qpos[3])
        cmd[2] = -.5 * yaw
        last = brain(observe(d, cmd, last))
        goal = Q0 + .25 * last
        for _ in range(4):
            q, w = d.qpos[7:], d.qvel[6:]
            d.ctrl[:] = 50 * (goal - q) - w
            mujoco.mj_step(m, d)
        if belly_touches(m, d) or tilt(d) > 66:
            return False, 0
    go = d.qpos[:2] @ cmd[:2] / .5
    return True, go / 5


if __name__ == '__main__':
    N = 30
    with Pool(2) as p:
        for mu in (.6,):
            for way in (0, 45):
                row = []
                for cone in (0, 1):
                    r = p.map(trial, [(cone, way, mu, s)
                              for s in range(N)], 3)
                    far = np.mean([q[1] for q in r])
                    row.append(f'{100 * far:4.0f}%')
                print(f'방향 {way:2d}도:  네모 {row[0]}'
                      f'   동그라미 {row[1]}')
