"""흙 플러그인이 지켜야 할 세 가지 약속
실행: python src/plugin_rules.py"""
import numpy as np
import mujoco
from walk import FEET, Q0
from soil import Soil, load_soft, feel
from check_plugin import load_plugin


def start(m):
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:19] = .34, Q0
    return d


def go(m, d, steps, soil=None):
    """서 있으라고 시키면서 등을 눌렀다 떼기"""
    up = []
    for _ in range(steps):
        d.ctrl[:] = 50 * (Q0 - d.qpos[7:19]) - d.qvel[6:18]
        if soil:
            soil(m, d)
        d.xfrc_applied[1, 2] = -200 * (d.time % .7 > .5)
        mujoco.mj_step(m, d)
        up.append(d.qfrc_passive[2])
    return np.array(up)


def rewind(m, soil=None):
    """0.5초에서 저장 -> 0.5초 더 -> 되감고 다시 0.5초"""
    d, kind = start(m), mujoco.mjtState.mjSTATE_INTEGRATION
    go(m, d, 200, soil)
    save = np.empty(mujoco.mj_stateSize(m, kind))
    mujoco.mj_getState(m, d, save, kind)
    go(m, d, 200, soil)
    first = d.qpos.copy()
    mujoco.mj_setState(m, d, save, kind)
    go(m, d, 200, soil)
    return np.abs(d.qpos - first).max()


def press(m, deep=.01, n=400):
    """발을 천천히 눌렀다 떼면서 한 일을 재기 (J)"""
    d = start(m)
    mujoco.mj_kinematics(m, d)
    low = min(d.geom(f).xpos[2] for f in FEET) - .022
    z = deep * np.r_[np.linspace(0, 1, n), np.linspace(1, 0, n)]
    F = []
    for q in z:
        d.qpos[2] = .34 - low - q
        mujoco.mj_forward(m, d)
        F.append(d.qfrc_passive[2])
    work = np.diff(z) * (np.array(F[1:]) + F[:-1]) / 2
    return work[:n - 1].sum(), -work[n - 1:].sum()


if __name__ == '__main__':
    m = load_plugin()
    up = go(m, start(m), 800)
    print(f'1. 흙이 발을 당긴 순간: {(up < -1e-9).sum()} / {len(up)}')
    print(f'2. 되감기 차이  플러그인 {rewind(m):.1e},  '
          f'파이썬 {rewind(load_soft(.6), feel(Soil(7500))):.1e}')
    into, back = press(m)
    print(f'3. 누를 때 {into:.2f} J, 뗄 때 돌려준 것 {back:.2f} J '
          f'({100 * back / into:.0f}%)')
