"""서 있기만 해도 드는 힘과, 스프링이 처지는 각도.
실행: python src/stand.py"""
import numpy as np
import mujoco
from walk import load, Q0

KNEE = [2, 5, 8, 11]           # 무릎 네 개의 자리


def stand(kp, kd=1.0, seconds=3):
    m = load()
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    for _ in range(int(seconds / m.opt.timestep)):
        torque = kp * (Q0 - d.qpos[7:]) \
            - kd * d.qvel[6:]
        d.ctrl[:] = torque
        mujoco.mj_step(m, d)
    sag = np.degrees(np.abs(d.qpos[7:] - Q0)[KNEE])
    return np.abs(torque[KNEE]).mean(), sag.mean(), \
        d.qpos[2]


if __name__ == '__main__':
    m = load()
    weight = m.body_subtreemass[1]
    push = weight * 9.81 / 4         # 발 하나가 버틸 힘
    arm = 0.213 * np.sin(1.5 - 0.8)  # 무릎과 발의 옆 거리
    print(f'손 계산: {push:.1f} N x {arm:.3f} m '
          f'= {push * arm:.1f} N·m')
    for kp in (100, 50, 30, 20, 8):
        t, sag, h = stand(kp)
        print(f'스프링 {kp:3d}: 무릎 힘 {t:.1f} N·m, '
              f'처짐 {sag:4.1f}도, 몸 높이 {h:.2f} m')
