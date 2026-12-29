"""정책이 걷는 도중에 죽었다. 어떻게 멈춰야 덜 다칠까?
실행: python src/how_to_stop.py (2분쯤)"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0

LIE = np.array([0, 1.3, -2.6] * 4)      # 배를 깔고 눕는 자세
DT, N = .005, 40


def hold(goal, q, w, t):
    return 50 * (goal - q) - w           # 마지막 명령 붙잡기


def limp(goal, q, w, t):
    return 0 * q                         # 전원을 뚝


def brake(goal, q, w, t):
    return -5 * w                        # 힘은 빼고 브레이크만


def smooth(x):
    """0에서 1까지, 처음과 끝이 부드럽게"""
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def sit(goal, q, w, t):
    s = smooth(t / 1.0)                  # 1초 동안 바로 앉기
    return 50 * ((1 - s) * goal + s * LIE - q) - 2 * w


def stand_sit(goal, q, w, t):
    if t < .3:                           # 먼저 네 발로 서고
        return 50 * (Q0 - q) - 2 * w
    s = smooth((t - .3) / 1.0)           # 그다음 1초 동안 앉기
    return 50 * ((1 - s) * Q0 + s * LIE - q) - 2 * w


def fall(how, seed, wait=.1, seconds=4):
    """걷다가 정책이 죽는다. wait초 뒤에 알아차리고 how로 멈춘다"""
    rng = np.random.default_rng(seed)
    m, d = load(), None
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last, goal = np.zeros(12), Q0
    die = rng.uniform(2, 3)
    body = {m.body('base').id, *(i for i in range(m.nbody)
            if any(k in m.body(i).name for k in ('hip', 'thigh')))}
    hit = tip = 0
    for i in range(int((die + seconds) / DT)):
        t = i * DT - die
        if t < 0 and i % 4 == 0:
            last = brain(observe(d, (.5, 0, 0), last))
            goal = Q0 + .25 * last
        q, w = d.qpos[7:], d.qvel[6:]
        rule = how if t > wait else hold
        d.ctrl[:] = np.clip(rule(goal, q, w, t - wait), -23.5, 23.5)
        mujoco.mj_step(m, d)
        if t > 0:
            f = np.zeros(6)
            total = 0
            for c in range(d.ncon):
                g = d.contact[c].geom
                if body & set(m.geom_bodyid[g]):
                    mujoco.mj_contactForce(m, d, c, f)
                    total += f[0]
            hit = max(hit, total)
            up = 1 - 2 * (d.qpos[4] ** 2 + d.qpos[5] ** 2)
            tip = max(tip, np.degrees(np.arccos(np.clip(up, -1, 1))))
    return hit, tip


if __name__ == '__main__':
    ways = (('마지막 명령 붙잡기', hold), ('전원 뚝', limp),
            ('브레이크만', brake), ('바로 앉기', sit),
            ('서고 나서 앉기', stand_sit))
    out = {}
    for name, how in ways:
        r = np.array([fall(how, s) for s in range(N)])
        out[how.__name__] = r
        gap = ' ' * (20 - sum(2 if c > '~' else 1 for c in name))
        print(f'{name}{gap}부딪힘 보통 {np.median(r[:, 0]):5.0f} N, '
              f'심할 때 {np.quantile(r[:, 0], .9):5.0f} N   '
              f'뒤집힘 {(r[:, 1] > 60).sum():2d}/{N}')
    np.savez('results/how_to_stop.npz', **out)
