"""진짜 로봇의 모터는 얼마나 무거울까?
다리를 흔들어보고, 시뮬의 숫자를 맞춰가요
실행: python src/motor_id.py"""
import numpy as np
import mujoco
from walk import ROBOT, Q0

NAMES = ['무게감', '끈적임', '뻑뻑함']
LOW = np.array([.005, 0, 0])
HIGH = np.array([.2, 1.5, 1.])


def hang():
    """몸을 천장에 매단 로봇"""
    s = mujoco.MjSpec.from_file(ROBOT)
    for k in list(s.keys):
        s.delete(k)
    s.delete(s.body('base').joints[0])
    s.body('base').pos = [0, 0, 1]
    m = s.compile()
    m.opt.timestep = .0025
    return m


MODEL = hang()


def swing(p, seconds=4, noise=0):
    """앞왼쪽 다리를 점점 빠르게 흔들어요"""
    m = MODEL
    m.dof_armature[:] = p[0]
    m.dof_damping[:] = p[1]
    m.dof_frictionloss[:] = p[2]
    d = mujoco.MjData(m)
    d.qpos[:] = Q0
    out = []
    for i in range(int(seconds / .0025)):
        t = i * .0025
        s = np.sin(2 * np.pi * (.5 + .6 * t) * t)
        goal = Q0.copy()
        goal[:3] += np.array([.2, .25, .3]) * s
        d.ctrl[:] = 25 * (goal - d.qpos) - .5 * d.qvel
        mujoco.mj_step(m, d)
        if i % 4 == 0:             # 1초에 100번 기록
            out.append(d.qpos[:3].copy())
    out = np.array(out)
    rng = np.random.default_rng(0)
    return out + rng.normal(0, noise, out.shape)


def fit(real, people=30, rounds=24, seed=1):
    """잘 맞는 후보만 남기며 조금씩 좁혀가기"""
    rng = np.random.default_rng(seed)
    mid = (LOW + HIGH) / 2
    wide = (HIGH - LOW) / 3
    history = []
    for _ in range(rounds):
        P = np.clip(rng.normal(mid, wide,
                    (people, 3)), LOW, HIGH)
        miss = [np.sqrt(np.mean(
            (swing(p) - real) ** 2)) for p in P]
        best = P[np.argsort(miss)[:8]]
        mid = best.mean(0)
        wide = 1.4 * best.std(0) + .002  # 너무 빨리 안 좁히기
        history.append((P, np.array(miss)))
    return mid, history


if __name__ == '__main__':
    hidden = np.array([.07, .35, .25])
    real = swing(hidden, noise=.002)
    guess = np.array([.01, .1, .2])
    found, history = fit(real)
    miss = lambda p: np.degrees(np.sqrt(np.mean(
        (swing(p) - real) ** 2)))
    print('        ', *NAMES)
    for who, p in (('숨긴 값', hidden),
                   ('처음 값', guess),
                   ('찾은 값', found)):
        print(who, ' '.join(f'{v:.3f}' for v in p),
              f' 어긋남 {miss(p):.2f}도')
    np.savez('results/motor_id.npz', real=real,
             before=swing(guess), after=swing(found),
             P=np.array([h[0] for h in history]),
             miss=np.array([h[1] for h in history]),
             found=found, hidden=hidden, guess=guess)
