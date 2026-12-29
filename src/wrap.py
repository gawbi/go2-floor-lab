"""359도와 1도는 겨우 2도 차이. 이걸 모르면 로봇이 빙 돌아가요.
실행: python src/wrap.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import heading


def wrap(a):
    """어떤 각도든 -180도와 180도 사이로"""
    return (a + np.pi) % (2 * np.pi) - np.pi


def face(goal_deg, smart, start=170, seconds=25):
    """start도를 보던 로봇이 goal도를 보기까지"""
    m = load()
    d = mujoco.MjData(m)
    a = np.radians(start)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    d.qpos[3:7] = np.cos(a / 2), 0, 0, np.sin(a / 2)
    last, goal, spun, before = np.zeros(12), np.radians(
        goal_deg), 0.0, a
    for step in range(seconds * 50):
        gap = goal - heading(d)
        if smart:
            gap = wrap(gap)
        turn = np.clip(1.5 * gap, -1, 1)
        last = brain(observe(d, (0, 0, turn), last))
        for _ in range(4):
            d.ctrl[:] = 50 * (Q0 + 0.25 * last
                              - d.qpos[7:]) - d.qvel[6:]
            mujoco.mj_step(m, d)
        now = heading(d)
        spun += np.degrees(wrap(now - before))
        before = now
        if abs(wrap(goal - now)) < np.radians(5):
            return d.time, spun
    return None, spun


if __name__ == '__main__':
    for name, smart in (('그냥 빼기', False), ('접어서 빼기', True)):
        t, spun = face(-170, smart)
        print(f'{name}: {t:.1f}초 걸림, {spun:+.0f}도 돌았음'
              if t else f'{name}: 25초가 지나도 못 멈춤, '
              f'{spun:+.0f}도 돌았음')
