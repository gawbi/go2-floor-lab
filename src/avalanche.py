"""제일 싼 모래: 높이표 하나와 규칙 하나.
실행: python src/avalanche.py"""
import time
import numpy as np


def settle(h, dx, limit):
    """너무 가파르면 넘친 만큼의 반을 옆 칸으로"""
    top = np.tan(np.radians(limit)) * dx   # 봐주는 높이 차이
    for times in range(100_000):
        step = np.diff(h)                  # 이웃한 칸의 차이
        over = np.sign(step) * np.maximum(
            np.abs(step) - top, 0)
        if np.abs(over).max() < 1e-5:
            break
        move = 0.25 * over
        h[:-1] += move                     # 낮은 쪽은 받고
        h[1:] -= move                      # 높은 쪽은 내준다
    return h, times


if __name__ == '__main__':
    for limit in (20, 35):
        h = np.zeros(101)
        h[45:56] = 0.3                     # 모래 기둥
        before, t = h.sum(), time.perf_counter()
        h, times = settle(h, 0.01, limit)
        sec = time.perf_counter() - t
        slope = np.degrees(np.arctan(
            np.abs(np.diff(h)).max() / 0.01))
        print(f'한계 {limit}도: 산비탈 {slope:.1f}도, '
              f'{times}번 만에, {1000 * sec:.0f} ms, '
              f'모래의 양 {h.sum() / before:.4f}배')
