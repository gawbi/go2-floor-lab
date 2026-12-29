"""똑바로 가는 식: 얼마나 세게 되돌려야 안 출렁일까?
실행: python src/steer_math.py"""
import math
import numpy as np

V, DT = .5, .02


def go(k, seconds=20):
    """1 m 옆에서 출발. 방향과 옆 거리를 보고 돌기"""
    y, yaw, log = 1.0, 0.0, []
    for _ in range(int(seconds / DT)):
        w = np.clip(-k * yaw - k * y, -1, 1)
        yaw += w * DT
        y += V * math.sin(yaw) * DT
        log.append(y)
    return np.array(log)


if __name__ == '__main__':
    out = {}
    for k in (.1, 1.0, 5.0):
        y = go(k)
        far = np.flatnonzero(np.abs(y) > .1)[-1] * DT
        zeta = .5 * math.sqrt(k / V)
        print(f'k = {k:3.1f}: 감쇠비 {zeta:.2f},  '
              f'반대쪽으로 {100 * max(0, -y.min()):3.0f} cm 넘어감,  '
              f'10 cm 안에 드는 데 {far:4.1f}초')
        out[f'k{k:g}'] = y
    np.savez('results/steer_math.npz', **out)
