"""넘어지기 전에 알아채고 눕히는 안전장치.
실행: python src/guard.py"""
from collections import deque
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import tilt


class Guard:
    """하나라도 걸리면 True. 한번 걸리면 안 풀려요"""
    def __init__(self):
        self.why = None

    def check(self, d, age):
        if self.why:
            return True
        if tilt(d) > 35:
            self.why = '35도 넘게 기움'
        elif np.abs(d.qvel[6:]).max() > 25:
            self.why = '관절이 너무 빠름'
        elif age > 0.1:
            self.why = '명령이 0.1초 끊김'
        return self.why is not None


def fall(use_guard, late_steps=12, seconds=6):
    """명령이 60 ms 늦는 로봇: 안전장치가 있을 때와 없을 때"""
    m = load(0.8)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    last, guard = np.zeros(12), Guard()
    line = deque([Q0] * (late_steps + 1), late_steps + 1)
    work, when = 0.0, None
    for step in range(seconds * 50):
        last = brain(observe(d, (0.5, 0, 0), last))
        for _ in range(4):
            line.append(Q0 + 0.25 * last)
            w = d.qvel[6:]
            t = 50 * (line[0] - d.qpos[7:]) - w
            if use_guard and guard.check(d, 0.0):
                t = -5.0 * w       # 힘 빼고 천천히 눕기
                when = when or d.time
            d.ctrl[:] = t
            mujoco.mj_step(m, d)
            work += np.abs(d.ctrl * w).sum() * 0.005
    return when, guard.why, work


if __name__ == '__main__':
    for name, on in (('안전장치 없음', False),
                     ('안전장치 있음', True)):
        when, why, work = fall(on)
        print(f'{name}: 모터가 쓴 에너지 {work:.0f} J'
              + (f', {when:.2f}초에 멈춤 ({why})'
                 if why else ''))
