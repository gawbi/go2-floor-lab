"""다리가 한 바퀴 도는 데 몇 초? 무릎 각도의 되풀이 찾기
실행: python src/step_time.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0


def knees(speed, sec=12):
    m = load(.8)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last, log = np.zeros(12), []
    for _ in range(sec * 50):
        last = brain(observe(d, (speed, 0, 0), last))
        for _ in range(4):
            d.ctrl[:] = 50 * (Q0 + .25 * last - d.qpos[7:]) \
                - d.qvel[6:]
            mujoco.mj_step(m, d)
            log.append(d.qpos[9])            # 앞왼쪽 무릎
    return np.array(log[400:])


if __name__ == '__main__':
    for speed in (.3, .5, 1.):
        k = knees(speed)
        k = k - k.mean()
        # 자기 자신을 조금씩 밀어서 겹쳐보기
        same = [np.mean(k[s:] * k[:-s]) / k.var() for s in range(1, 300)]
        same = np.array(same)
        # 봉우리들 가운데 제일 처음 나오는 높은 것이 한 바퀴
        up = (same[1:-1] > same[:-2]) & (same[1:-1] >= same[2:])
        tall = same[1:-1] > .75 * same[40:].max()
        best = 1 + int(np.argmax(up & tall))
        T = (best + 1) * .005
        print(f'{speed} m/s: 한 바퀴 {T:.2f}초 (닮은 정도 '
              f'{same[best]:.2f}), 0.1초 늦으면 {360 * .1 / T:.0f}도')
