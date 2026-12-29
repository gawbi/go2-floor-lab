"""세상을 통째로 돌려보는 시험: 북쪽으로 걷나, 북동쪽으로 걷나
똑같은 로봇을 처음 보는 쪽만 돌려 세워요
실행: python src/turn_world.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0


def go(cone, face, mu=.4, steps=250):
    """face도 쪽을 보고 서서, 앞으로 5초"""
    m = load(mu)
    m.opt.cone = cone                    # 0 네모, 1 동그라미
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    h = np.radians(face) / 2
    d.qpos[3:7] = np.cos(h), 0, 0, np.sin(h)
    last, legs = np.zeros(12), []
    for _ in range(steps):
        last = brain(observe(d, (.8, 0, 0), last))
        for _ in range(4):
            d.ctrl[:] = 50 * (Q0 + .25 * last - d.qpos[7:]) \
                - d.qvel[6:]
            mujoco.mj_step(m, d)
        legs.append(d.qpos[7:].copy())
    return np.hypot(*d.qpos[:2]), np.array(legs)


if __name__ == '__main__':
    for cone, name in ((0, '네모'), (1, '동그라미')):
        base, legs = go(cone, 0)
        print(f'{name}: 북쪽 {base:.3f} m')
        for face in (22.5, 45, 90):
            far, l2 = go(cone, face)
            gap = np.degrees(np.abs(legs - l2).max(1))
            print(f'   {face:4.1f}도 돌리면 {far:.3f} m, 관절 차이 '
                  f'1초 {gap[49]:.4f}도, 5초 {gap[-1]:.2f}도')
