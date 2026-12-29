"""켜는 순간이 제일 위험해요. 확 세우기 vs 천천히 세우기.
실행: python src/soft_start.py"""
import numpy as np
import mujoco
from walk import load, Q0

LIE = np.array([0, 1.36, -2.65] * 4)   # 엎드린 자세


def smooth(s):
    """0에서 1까지, 출발과 도착이 부드럽게"""
    s = np.clip(s, 0, 1)
    return s * s * (3 - 2 * s)


def get_up(ramp, kp=50, kd=1.0, seconds=5):
    m = load()
    m.actuator_ctrllimited[:] = 0      # 얼마나 세게 시키는지 보기
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.10, LIE
    for _ in range(200):               # 1초 동안 엎드려 있기
        d.ctrl[:] = kp * (LIE - d.qpos[7:]) - kd * d.qvel[6:]
        mujoco.mj_step(m, d)
    now = d.qpos[7:].copy()            # 지금 자세에서 출발!
    want, up, high = 0.0, 0.0, 0.0
    for i in range(int(seconds / m.opt.timestep)):
        s = 1.0 if ramp == 0 else smooth(i * 0.005 / ramp)
        goal = (1 - s) * now + s * Q0
        t = kp * (goal - d.qpos[7:]) - kd * d.qvel[6:]
        want = max(want, np.abs(t).max())
        d.ctrl[:] = np.clip(t, -LIMIT, LIMIT)
        mujoco.mj_step(m, d)
        up = max(up, d.qvel[2])
        high = max(high, d.qpos[2])
    return want, up, high, d.qpos[2]


LIMIT = np.array([23.7, 23.7, 45.43] * 4)

if __name__ == '__main__':
    for ramp in (0, 0.5, 1, 2):
        want, up, high, end = get_up(ramp)
        name = '한 번에' if ramp == 0 else f'{ramp}초 동안'
        print(f'{name:7s} 시킨 힘 최대 {want:5.1f} N·m, '
              f'솟는 속도 {up:.2f} m/s, 제일 높을 때 {high:.2f} m, '
              f'끝난 높이 {end:.2f} m')
