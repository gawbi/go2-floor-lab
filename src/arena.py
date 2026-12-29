"""시험장: 정책 여러 개 x 시험 여러 개
실행: python src/arena.py --n 40 --motor 0.01

채점 기준 v2: 안 넘어지고, 시킨 거리의 70% 이상
(v1은 80%. 82%로 걷는 정책이 운에 따라 갈려서 바꿈)"""
import argparse
import csv
import os
from multiprocessing import Pool
import numpy as np
import mujoco
from policies import ALL
from score import belly_touches, tilt, wilson, heading
from walk import load, to_body, DOWN

BASE = dict(mu=.8, push=.5, kg=(-1, 3), late=0, speed=.5)
EXAMS = {                       # 바꾸는 건 하나씩만
    '보통': {},
    '미끄럼': dict(mu=.25),
    '세게 밀기': dict(push=1.0),
    '무거운 짐': dict(kg=(5, 6)),
    '늦은 명령': dict(late=30),
    '빠르게': dict(speed=1.0),
}


def body(mu, motor):
    """모두에게 똑같은 로봇. motor는 모터의 무게감"""
    m = load(mu)
    m.dof_armature[6:] = motor
    m.dof_damping[6:] = .1
    m.dof_frictionloss[6:] = .2
    return m


def sense(d, cmd, rng):
    """센서 값. 진짜처럼 조금씩 틀리게"""
    n = lambda size, k: rng.uniform(-size, size, k)
    turn = d.qpos[3:7]
    return dict(
        vel=to_body(turn, d.qvel[:3]) + n(.1, 3),
        gyro=d.qvel[3:6] + n(.2, 3),
        down=to_body(turn, DOWN) + n(.05, 3),
        q=d.qpos[7:] + n(.01, 12),
        dq=d.qvel[6:] + n(1.5, 12), cmd=np.array(cmd))


def one(a):
    """정책 하나, 시험 하나, 시드 하나"""
    who, exam, seed, seconds, motor = a
    e = {**BASE, **EXAMS[exam]}
    m, brain = body(e['mu'], motor), ALL[who]()
    rng = np.random.default_rng(5000 + seed)
    d = mujoco.MjData(m)
    brain.reset()
    d.qpos[:3] = 0, 0, .36
    d.qpos[7:] = brain.pose * rng.uniform(.9, 1.1, 12)
    d.qvel[:6] = rng.uniform(-.3, .3, 6)
    m.body('base').mass[0] += rng.uniform(*e['kg'])
    speed = e['speed'] * rng.uniform(.9, 1.1)
    shove = {int(t * 50): rng.uniform(-1, 1, 2) * e['push']
             for t in np.arange(rng.uniform(3, 6), seconds, 5)}
    lag = round(e['late'] / 1000 / m.opt.timestep)
    line = [brain.pose] * (lag + 1)
    fell = False
    for step in range(seconds * 50):
        cmd = speed, 0, np.clip(-.5 * heading(d), -1, 1)
        goal = brain.act(sense(d, cmd, rng))
        for _ in range(4):
            line.append(goal)
            err = line[-1 - lag] - d.qpos[7:]
            force = brain.kp * err - brain.kd * d.qvel[6:]
            d.ctrl[:] = np.clip(force, -23.5, 23.5)
            mujoco.mj_step(m, d)
        if step in shove:
            d.qvel[:2] += shove[step]
        if belly_touches(m, d) or tilt(d) > 66:
            fell = True
            break
    far = d.qpos[0] / (speed * seconds)
    ok = not fell and far > .7
    return who, exam, seed, ok, fell, round(float(far), 3)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=40)
    p.add_argument('--seconds', type=int, default=10)
    p.add_argument('--motor', type=float, default=.01)
    n, sec, motor = vars(p.parse_args()).values()
    jobs = [(w, e, s, sec, motor) for w in ALL
            for e in EXAMS for s in range(n)]
    with Pool() as pool:
        R = pool.map(one, jobs, chunksize=10)
    os.makedirs('results', exist_ok=True)
    with open(f'results/arena_{motor}.csv', 'w') as f:
        w = csv.writer(f)
        w.writerow('who exam seed ok fell far'.split())
        w.writerows(R)
    for who in ALL:
        print(who)
        for e in EXAMS:
            k = sum(r[3] for r in R
                    if r[0] == who and r[1] == e)
            lo, hi = wilson(k, n)
            name = e + ' ' * (10 - 2 * len(e))
            print(f'  {name}{100 * k / n:4.0f}점 '
                  f'({max(lo, 0):.0f}~{hi:.0f})')
