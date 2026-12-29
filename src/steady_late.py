"""들쭉날쭉 늦는 것과 한결같이 늦는 것, 뭐가 나을까?
실행: python src/steady_late.py (5분쯤)"""
from collections import deque
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import tilt, belly_touches
from predict_delay import blurry, H


def trial(a):
    """명령마다 늦음이 lo~hi ms. hold면 제일 늦은 때에 맞춰 기다린다"""
    lo, hi, hold, think, seed = a
    rng = np.random.default_rng(seed)
    m, dream = load(rng.uniform(.5, 1.)), load(.8)
    m.body('base').mass[0] += rng.uniform(-1, 3)
    d, dd = mujoco.MjData(m), mujoco.MjData(dream)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last, goal = np.zeros(12), Q0.copy()
    sent = deque([goal] * 80, 80)
    road, now, newest = [], goal, -1         # 오는 중인 명령들
    for i in range(2000):
        if i % 4 == 0:
            see = blurry(dd, d, rng)
            for old in list(sent)[80 - round(think / 1000 / H):]:
                see.ctrl[:] = 50 * (old - see.qpos[7:]) - see.qvel[6:]
                mujoco.mj_step(dream, see)
            last = brain(observe(see, (.5, 0, 0), last))
            goal = Q0 + .25 * last
            late = hi if hold else rng.uniform(lo, hi)
            road.append((i + round(late / 1000 / H), i, goal))
        sent.append(goal)
        for r in [r for r in road if r[0] <= i]:
            road.remove(r)
            if r[1] > newest:                # 늦게 온 옛날 명령은 버린다
                newest, now = r[1], r[2]
        d.ctrl[:] = 50 * (now - d.qpos[7:]) - d.qvel[6:]
        mujoco.mj_step(m, d)
        if i % 20 == 0 and (belly_touches(m, d) or tilt(d) > 66):
            return False
    return bool(d.qpos[0] > .7 * .5 * 10)


if __name__ == '__main__':
    N, out = 40, []
    with Pool(2) as p:
        for name, a in (
                ('한결같이 100 ms', (100, 100, 0, 100)),
                ('80~120 ms 들쭉날쭉, 100으로 내다보기', (80, 120, 0, 100)),
                ('40~160 ms 들쭉날쭉, 100으로 내다보기', (40, 160, 0, 100)),
                ('0~200 ms 들쭉날쭉, 100으로 내다보기', (0, 200, 0, 100)),
                ('0~200 ms를 전부 200에 맞추기', (0, 200, 1, 200))):
            ok = sum(p.map(trial, [(*a, s) for s in range(N)], 4))
            out.append(ok)
            print(f'{name}: {ok} / {N}', flush=True)
    np.savez('results/steady_late.npz', ok=out)
