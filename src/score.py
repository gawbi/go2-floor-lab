"""Go2를 100번 걷게 하고 성공 횟수를 세요.
실행: python src/score.py --mu 1.0 --name normal"""
import argparse, csv, math, os
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, to_body, brain, Q0

SPEED, SECONDS = 0.5, 20    # 시험 조건 v1
NORMAL_HEIGHT = 0.38        # 보통 몸 높이 (m)

# 센서 잡음의 크기
NOISE = np.zeros(48)
NOISE[0:3] = 0.1      # 몸 속도
NOISE[3:6] = 0.2      # 회전 속도
NOISE[6:9] = 0.05     # 기울기
NOISE[12:24] = 0.01   # 관절 각도
NOISE[24:36] = 1.5    # 관절 속도


def shake(rng, d):
    """100번이 서로 다르게 흔들어요."""
    q = rng.uniform(.85, 1.15, 12)
    d.qpos[7:] = Q0 * q              # 출발 자세
    d.qvel[:6] = rng.uniform(-.3, .3, 6)
    yaw = rng.uniform(-.15, .15)     # 출발 방향
    d.qpos[3] = np.cos(yaw / 2)
    d.qpos[6] = np.sin(yaw / 2)
    d.qpos[2] = 0.36 + rng.uniform(0, .03)
    speed = SPEED * rng.uniform(.9, 1.1)
    load_kg = rng.uniform(-1, 3)     # 짐
    pushes, t = {}, rng.uniform(3, 6)
    while t < SECONDS - 1:           # 밀기
        v = rng.uniform(-.5, .5, 2)
        pushes[int(t / .02)] = v
        t += rng.uniform(5, 10)
    return speed, load_kg, pushes


def run_once(m, seed, brain_on=True, before=None):
    """시드 하나로 한 번 걸어요."""
    rng = np.random.default_rng(1000 + seed)
    d = mujoco.MjData(m)
    speed, load_kg, pushes = shake(rng, d)
    m.body('base').mass[0] += load_kg
    repeat = round(0.02 / m.opt.timestep)
    last = np.zeros(12)
    heights, fell = [], False

    for step in range(SECONDS * 50):
        cmd = (speed, 0, -0.5 * heading(d))
        obs = observe(d, cmd, last)
        obs += NOISE * rng.uniform(-1, 1, 48)
        if brain_on:
            last = brain(obs)
        target = Q0 + 0.25 * last
        for _ in range(repeat):
            now, w = d.qpos[7:], d.qvel[6:]
            d.ctrl[:] = 50 * (target - now) - w
            if before:
                before(m, d)
            mujoco.mj_step(m, d)
        if step in pushes:
            d.qvel[:2] += pushes[step]
        heights.append(d.qpos[2])
        if belly_touches(m, d) or tilt(d) > 66:
            fell = True
            break

    m.body('base').mass[0] -= load_kg
    want = speed * SECONDS
    return dict(
        seed=seed,
        fell=fell,
        dist=d.qpos[0] / want,
        height=float(np.median(heights)))


def passed(r):
    """세 가지를 모두 지켜야 성공"""
    if r['fell']:             # 1. 넘어졌다
        return False
    if r['dist'] < 0.8:       # 2. 80%도 못 갔다
        return False
    low = 0.7 * NORMAL_HEIGHT
    if r['height'] < low:     # 3. 주저앉았다
        return False
    return True


def wilson(ok, n, z=1.96):
    """성공률의 95% 오차 범위"""
    p = ok / n
    k = 1 + z * z / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(
        p * (1 - p) / n + (z / (2 * n)) ** 2)
    low = 100 * (mid - half) / k
    high = 100 * (mid + half) / k
    return low, high


def tilt(d):
    """몸이 몇 도 기울었나"""
    up = to_body(d.qpos[3:7], np.array([0, 0, 1.]))[2]
    return math.degrees(math.acos(min(1, max(-1, up))))


def heading(d):
    """바라보는 방향 (정면이면 0)"""
    w, x, y, z = d.qpos[3:7]
    return np.arctan2(2 * (w * z + x * y),
                      1 - 2 * (y * y + z * z))


def belly_touches(m, d):
    """몸통이 바닥에 닿았나"""
    floor = m.geom('floor').id
    base = m.body('base').id
    for c in d.contact[:d.ncon]:
        pair = (c.geom1, c.geom2)
        if floor in pair:
            other = sum(pair) - floor
            if m.geom_bodyid[other] == base:
                return True
    return False


def _job(a):
    mu, seed, on = a
    return run_once(load(mu), seed, on)


def exam(mu, n=100, brain_on=True):
    """마찰 mu에서 n번 시험 봐요."""
    jobs = [(mu, s, brain_on) for s in range(n)]
    with Pool() as pool:
        return pool.map(_job, jobs)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--mu', type=float, default=1.0)
    p.add_argument('--name', default='normal')
    p.add_argument('--off', action='store_true')
    a = p.parse_args()
    rs = exam(a.mu, brain_on=not a.off)

    os.makedirs('results', exist_ok=True)
    path = f'results/{a.name}.csv'
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['seed', 'fell', 'dist',
                    'height', 'ok'])
        for r in rs:
            w.writerow([r['seed'], r['fell'],
                        round(r['dist'], 3),
                        round(r['height'], 3),
                        passed(r)])

    ok = sum(passed(r) for r in rs)
    stay = sum(not r['fell'] for r in rs)
    lo, hi = wilson(ok, len(rs))
    print(f'안 넘어짐 {stay} / {len(rs)}')
    print(f'성공 {ok} / {len(rs)}'
          f'  (오차 범위 {lo:.0f}~{hi:.0f}%)')
