"""네 가지를 한꺼번에 바꿨더니 넘어졌다. 범인은 누구?
실행: python src/one_at_a_time.py (1분쯤)"""
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import shake, heading, tilt

BASE = dict(mu=.8, kg=0.0, dt=.0025, late=0)
NEW = dict(mu=.6, kg=2.0, dt=.004, late=40)
NAMES = dict(mu='마찰 0.8 → 0.6', kg='짐 2 kg 더하기',
             dt='계산 간격 2.5 → 4 ms', late='명령 40 ms 늦음')


def walk(seed, mu, kg, dt, late, seconds=10):
    rng = np.random.default_rng(seed)
    m = load(mu, dt)
    d = mujoco.MjData(m)
    speed, _, pushes = shake(rng, d)
    m.body('base').mass[0] += kg
    mujoco.mj_setConst(m, mujoco.MjData(m))   # 무게가 바뀐 걸 알리기
    n = round(.02 / dt)
    line, last = [Q0] * (round(late / 1000 / dt) + 1), np.zeros(12)
    for i in range(seconds * 50):
        cmd = (speed, 0, -.5 * heading(d))
        last = brain(observe(d, cmd, last))
        for _ in range(n):
            line.append(Q0 + .25 * last)
            goal = line[-1 - round(late / 1000 / dt)]
            d.ctrl[:] = 50 * (goal - d.qpos[7:]) - d.qvel[6:]
            mujoco.mj_step(m, d)
        if i in pushes:
            d.qvel[:2] += pushes[i]
        if tilt(d) > 60:
            return False
    return True


def job(a):
    seed, change = a
    return walk(seed, **{**BASE, **change})


if __name__ == '__main__':
    with Pool() as pool:
        def score(**change):
            return sum(pool.map(job, [(s, change) for s in range(40)]))
        print(f'아무것도 안 바꿈: {score()}/40')
        print(f'넷을 한꺼번에:    {score(**NEW)}/40')
        for k in NEW:
            print(f'하나만, {NAMES[k]}: {score(**{k: NEW[k]})}/40')
