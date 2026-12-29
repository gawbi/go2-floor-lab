"""콘크리트와 흙, 발이 받는 충격을 비교해요.
실행: python src/thud.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from soil import Soil, load_soft, feel


def record(soft, seconds=6, dt=0.0025):
    """앞왼발이 받는 위쪽 힘을 계속 적어요"""
    m = load_soft(0.6, dt) if soft else load(0.6, dt)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    before = feel(Soil(7358)) if soft else None
    last, out = np.zeros(12), []
    leg = m.geom_bodyid[m.geom('FL').id]
    foot, f6 = m.geom('FL').id, np.zeros(6)
    for step in range(seconds * 50):
        last = brain(observe(d, (0.5, 0, 0), last))
        target = Q0 + 0.25 * last
        for _ in range(round(0.02 / dt)):
            d.ctrl[:] = 50 * (target - d.qpos[7:]) \
                - d.qvel[6:]
            if before:
                before(m, d)
            mujoco.mj_step(m, d)
            up = d.xfrc_applied[leg, 2]
            for i in range(d.ncon):
                c = d.contact[i]
                if foot in (c.geom1, c.geom2):
                    mujoco.mj_contactForce(m, d, i, f6)
                    up += f6[0]
            out.append(up)
    return np.array(out)[int(3 / dt):]   # 뒤쪽 3초만


if __name__ == '__main__':
    for name, soft in (('콘크리트', False),
                       ('10 mm 흙', True)):
        F = record(soft)
        on = F > 5
        print(f'{name}: 제일 센 순간 {F.max():.0f} N, '
              f'닿아 있는 시간 {100 * on.mean():.0f}%, '
              f'평균 {F.mean():.1f} N')
