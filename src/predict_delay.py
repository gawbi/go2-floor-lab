"""명령이 늦으면, 늦는 만큼 미리 내다보면 되지 않을까?
로봇 속에 작은 시뮬레이터를 하나 더 넣어봐요
실행: python src/predict_delay.py"""
import sys
from collections import deque
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import tilt, belly_touches

H = .005


def blurry(dd, d, rng):
    """센서로 본 몸. 진짜와 조금씩 달라요"""
    n = lambda size, k: rng.uniform(-size, size, k)
    dd.qpos[:], dd.qvel[:] = d.qpos, d.qvel
    dd.qpos[7:] += n(.01, 12)     # 관절 각도
    dd.qvel[6:] += n(1.5, 12)     # 관절 속도
    dd.qvel[:3] += n(.1, 3)       # 몸 속도
    dd.qvel[3:6] += n(.2, 3)      # 회전 속도
    return dd


def look_ahead(dream, dd, queue):
    """이미 보낸 명령들로, 도착할 때의 몸을 미리 계산"""
    for goal in queue:
        q, w = dd.qpos[7:], dd.qvel[6:]
        dd.ctrl[:] = 50 * (goal - q) - w
        mujoco.mj_step(dream, dd)
    return dd


def trial(a):
    """늦음 late(ms)로 10초 걷기. 안 넘어지고 70%면 성공"""
    late, smart, seed = a
    rng = np.random.default_rng(seed)
    m = load(rng.uniform(.5, 1.))         # 진짜 바닥
    m.body('base').mass[0] += rng.uniform(-1, 3)
    dream = load(.8)                      # 머릿속 바닥
    d, dd = mujoco.MjData(m), mujoco.MjData(dream)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last = np.zeros(12)
    wait = deque([Q0.copy()] * round(late / 1000 / H))
    for i in range(2000):
        if i % 4 == 0:
            see = blurry(dd, d, rng)
            if smart and late:
                see = look_ahead(dream, dd, wait)
            o = observe(see, (.5, 0, 0), last)
            last = brain(o)
            goal = Q0 + .25 * last
        wait.append(goal)
        now = wait.popleft()
        q, w = d.qpos[7:], d.qvel[6:]
        d.ctrl[:] = 50 * (now - q) - w
        mujoco.mj_step(m, d)
        if i % 20 == 0 and (belly_touches(m, d)
                            or tilt(d) > 66):
            return False
    return bool(d.qpos[0] > .7 * .5 * 10)


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    late = [0, 20, 30, 40, 60, 100, 150, 200]
    jobs = [(t, s, k) for s in (0, 1)
            for t in late for k in range(N)]
    with Pool(2) as p:
        ok = np.array(p.map(trial, jobs, 4)).reshape(
            2, len(late), N).sum(2)
    print('늦음(ms)      ', *[f'{t:4d}' for t in late])
    print('그냥          ', *[f'{v:4d}' for v in ok[0]])
    print('미리 내다보기 ', *[f'{v:4d}' for v in ok[1]])
    np.savez('results/predict.npz', late=late, ok=ok, n=N)
