"""모래에서 빨리 걸으면 덜 빠질까, 더 빠질까?
실행: python src/faster_sink.py (2분쯤)"""
import sys
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import observe, brain, Q0
from soil import Soil, load_soft, feel
from fast_soil import FastSoil


def walk(a):
    """speed로 10초. 발자국 깊이와, 실제로 간 빠르기"""
    speed, kind, seed = a
    rng = np.random.default_rng(seed)
    m = load_soft(.6, .0025)
    m.body('base').mass[0] += rng.uniform(-1, 1)
    s = kind(k=75 / .03, mu=.6, c=0)
    deep, push, before = [], s.push, None

    def watch(i, bottom, v):
        if bottom >= 0 and s.deepest[i] > 0:
            deep.append(s.deepest[i])
        return push(i, bottom, v)
    s.push = watch
    before = feel(s)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0 * rng.uniform(.95, 1.05, 12)
    last = np.zeros(12)
    for i in range(500):
        yaw = 2 * np.arctan2(d.qpos[6], d.qpos[3])
        last = brain(observe(d, (speed, 0, -.5 * yaw), last))
        for _ in range(8):
            d.ctrl[:] = 50 * (Q0 + .25 * last - d.qpos[7:]) - d.qvel[6:]
            before(m, d)
            mujoco.mj_step(m, d)
    return 1000 * np.median(deep[20:]), d.qpos[0] / 10, d.qpos[2]


if __name__ == '__main__':
    keep = []
    with Pool(2) as p:
        for speed in (.3, .5, .8, 1.):
            row = [speed]
            for kind in (Soil, FastSoil):
                r = np.array(p.map(walk, [(speed, kind, s)
                                          for s in range(8)], 2))
                row += [r[:, 0].mean(), r[:, 1].mean()]
            keep.append(row)
            print(f'명령 {speed} m/s: 속도 힘 없는 흙 {row[1]:.1f} mm '
                  f'({row[2]:.2f} m/s), 제곱 힘 흙 {row[3]:.1f} mm '
                  f'({row[4]:.2f} m/s)', flush=True)
    np.savez('results/faster_sink.npz', rows=np.array(keep))
