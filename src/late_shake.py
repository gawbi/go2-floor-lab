"""일정하게 늦는 것과 들쭉날쭉 늦는 것, 뭐가 더 나쁠까?
실행: python src/late_shake.py"""
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import tilt, belly_touches

H = 0.005


def trial(a):
    """늦음이 low~high(ms) 사이에서 흔들릴 때 10초 걷기"""
    low, high, seed = a
    rng = np.random.default_rng(seed)
    m = load(rng.uniform(0.5, 1.0))
    m.body('base').mass[0] += rng.uniform(-1, 3)
    d = mujoco.MjData(m)
    mujoco.mj_setConst(m, d)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    last, now, mail, newest = np.zeros(12), Q0, [], -1
    for i in range(2000):
        if i % 4 == 0:
            last = brain(observe(d, (0.5, 0, 0), last))
            late = round(rng.uniform(low, high) / 1000 / H)
            mail.append((i + late, i, Q0 + 0.25 * last))
        for t, n, goal in mail:        # 도착한 편지 중
            if t <= i and n > newest:  # 제일 새것만
                now, newest = goal, n
        mail = [q for q in mail if q[0] > i]
        q, w = d.qpos[7:], d.qvel[6:]
        d.ctrl[:] = 50 * (now - q) - w
        mujoco.mj_step(m, d)
        if i % 20 == 0 and (belly_touches(m, d)
                            or tilt(d) > 66):
            return False
    return bool(d.qpos[0] > 0.7 * 0.5 * 10)


if __name__ == '__main__':
    plans = [(20, 20), (0, 40), (30, 30), (10, 50),
             (0, 60), (50, 50)]
    jobs = [(a, b, s) for a, b in plans for s in range(40)]
    with Pool(2) as p:
        ok = np.reshape(p.map(trial, jobs, 4), (-1, 40))
    for (a, b), r in zip(plans, ok):
        print(f'늦음 {a}~{b} ms: 40번 중 {r.sum()}번 성공')
