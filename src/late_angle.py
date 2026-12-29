"""늦음을 각도로 바꿔 보기. 걸음 한 바퀴를 360도라고 할 때.
실행: python src/late_angle.py"""
import numpy as np
from walk import load, walk


def step_beat(speed=0.5):
    """무릎이 1초에 몇 번 왔다 갔다 하는지"""
    knee = []
    walk(load(), 20, (speed, 0, 0),
         lambda step, d: knee.append(d.qpos[9]))
    q = np.array(knee[250:])           # 5초 뒤부터
    power = np.abs(np.fft.rfft(q - q.mean()))
    hz = np.fft.rfftfreq(len(q), 0.02)
    return hz[power.argmax()]


if __name__ == '__main__':
    for v in (0.5, 1.0):
        f = step_beat(v)
        print(f'초속 {v}: 1초에 {f:.2f}걸음')
        for ms in (10, 20, 30, 40, 50):
            print(f'  {ms} ms 늦으면 '
                  f'{360 * f * ms / 1000:.0f}도 뒤처짐')
