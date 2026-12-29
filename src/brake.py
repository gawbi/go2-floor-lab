"""브레이크 값에 따라 다리가 얼마나 출렁이나.
실행: python src/brake.py"""
import numpy as np
import mujoco
from walk import load, walk, Q0

THIGH = 1                      # 앞왼쪽 허벅지


def kick(kd, kp=50, turn=0.15, seconds=1.2):
    """공중에 띄워놓고 허벅지 목표만 툭 바꿔요"""
    m = load()
    m.opt.gravity[:] = 0
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 1.0, Q0
    goal = Q0.copy()
    goal[THIGH] += turn
    out = []
    for _ in range(int(seconds / m.opt.timestep)):
        d.ctrl[:] = kp * (goal - d.qpos[7:]) \
            - kd * d.qvel[6:]
        mujoco.mj_step(m, d)
        out.append((d.qpos[7 + THIGH] - Q0[THIGH]) / turn)
    return np.array(out)       # 1이면 목표에 도착


if __name__ == '__main__':
    m = load()
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 1.0, Q0
    mujoco.mj_forward(m, d)
    M = np.zeros((m.nv, m.nv))
    mujoco.mj_fullM(m, d, M)
    inertia = M[6 + THIGH, 6 + THIGH]
    print(f'허벅지 관성 {inertia:.3f} kg·m2')
    for kd in (0.1, 1, 5):
        z = kd / (2 * np.sqrt(50 * inertia))
        x = kick(kd)
        print(f'브레이크 {kd}: 감쇠비 {z:.2f}, '
              f'목표를 {100 * max(0, x.max() - 1):.0f}% 넘음')
