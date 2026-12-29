"""무엇이 틀렸을 때 제일 많이 달라질까? 하나씩 조금씩 틀어봐요.
실행: python src/tornado.py"""
from collections import deque
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import heading

BASE = dict(mu=0.35, kg=0.0, kp=50.0, kd=1.0, late=0,
            arm=0.1, noise=0.0, weak=1.0)
TRY = dict(mu=(0.30, 0.40), kg=(-1.5, 1.5),
           kp=(40, 60), kd=(0.8, 1.2), late=(0, 4),
           arm=(0.05, 0.15), noise=(0.0, 0.1),
           weak=(0.8, 1.2))
NAME = dict(mu='마찰 ±0.05', kg='무게 ±1.5kg',
            kp='스프링 ±20%', kd='브레이크 ±20%',
            late='늦음 20ms', arm='모터 무게감 ±50%',
            noise='센서 잡음', weak='모터 힘 ±20%')
LIMIT = np.array([23.7, 23.7, 45.4] * 4)


def go(a):
    """20초 걷고, 시킨 거리의 몇 배 갔는지"""
    c, seed = dict(BASE, **a[0]), a[1]
    rng = np.random.default_rng(seed)
    m = load(c['mu'])
    m.body('base').mass[0] += c['kg']
    m.dof_armature[6:] = c['arm']
    d = mujoco.MjData(m)
    mujoco.mj_setConst(m, d)
    d.qpos[2] = 0.36
    d.qpos[7:] = Q0 * rng.uniform(.95, 1.05, 12)
    last = np.zeros(12)
    line = deque([Q0] * (c['late'] + 1), c['late'] + 1)
    for _ in range(1000):
        obs = observe(d, (0.5, 0, -0.5 * heading(d)), last)
        obs[:36] += c['noise'] * rng.normal(size=36)
        last = brain(obs)
        for k in range(4):
            line.append(Q0 + 0.25 * last)   # 줄 서서 늦게
            t = c['kp'] * (line[0] - d.qpos[7:]) \
                - c['kd'] * d.qvel[6:]
            top = c['weak'] * LIMIT
            d.ctrl[:] = np.clip(t, -top, top)
            mujoco.mj_step(m, d)
        if d.qpos[2] < 0.18:
            break
    return d.qpos[0] / 10


if __name__ == '__main__':
    seeds = range(10)
    with Pool() as pool:
        mean = lambda ch: np.mean(pool.map(
            go, [(ch, s) for s in seeds]))
        base = mean({})
        print(f'기준: {base:.3f}배')
        rows = []
        for key, (lo, hi) in TRY.items():
            a, b = mean({key: lo}), mean({key: hi})
            rows.append((max(abs(a - base), abs(b - base)),
                         NAME[key], a - base, b - base))
        for size, name, a, b in sorted(rows)[::-1]:
            print(f'{name:12s} {a:+.3f} / {b:+.3f}')
