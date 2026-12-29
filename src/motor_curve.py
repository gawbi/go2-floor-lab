"""진짜 모터는 빨리 돌수록 힘이 약해져요. 그걸 넣으면?
실행: python src/motor_curve.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import heading

STALL = np.array([23.7, 23.7, 45.43] * 4)  # 멈췄을 때 힘
SPEED = np.array([30.1, 30.1, 15.70] * 4)  # 힘이 0이 되는 속도


def real_motor(want, w):
    """빠르게 돌수록 낼 수 있는 힘이 줄어요"""
    top = np.clip(STALL * (1 - w / SPEED), 0, STALL)
    low = np.clip(STALL * (-1 - w / SPEED), -STALL, 0)
    return np.clip(want, low, top)


def go(speed, real, seconds=20):
    m = load(0.8)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    last, cut, all_ = np.zeros(12), 0, 0
    for _ in range(seconds * 50):
        obs = observe(d, (speed, 0, -0.5 * heading(d)), last)
        last = brain(obs)
        for _ in range(4):
            w = d.qvel[6:].copy()
            t = 50 * (Q0 + 0.25 * last - d.qpos[7:]) - w
            u = real_motor(t, w) if real else t
            cut += (np.abs(u - t) > 0.1).sum()
            all_ += 12
            d.ctrl[:] = u
            mujoco.mj_step(m, d)
        if d.qpos[2] < 0.18:
            return d.qpos[0], 100 * cut / all_, True
    return d.qpos[0], 100 * cut / all_, False


if __name__ == '__main__':
    for v in (0.5, 1.0, 1.5):
        a, _, f0 = go(v, False)
        b, cut, f1 = go(v, True)
        print(f'초속 {v}: 이상적인 모터 {a:5.1f} m'
              f'{" (넘어짐)" if f0 else ""}, '
              f'진짜 같은 모터 {b:5.1f} m'
              f'{" (넘어짐)" if f1 else ""}, '
              f'힘이 잘린 순간 {cut:.1f}%')
