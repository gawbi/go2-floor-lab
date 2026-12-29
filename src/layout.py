"""데이터를 어떻게 놓느냐로 갈리는 속도.
실행: python src/layout.py"""
import time
import numpy as np

N = 2_000_000                       # 로봇이 아주 많다고 치고


def best(f, times=7):
    out = 1e9
    for _ in range(times):
        t = time.perf_counter()
        f()
        out = min(out, time.perf_counter() - t)
    return 1000 * out


if __name__ == '__main__':
    # 한 로봇의 숫자 16개를 붙여 놓기 vs 같은 숫자끼리 모으기
    robots = np.ones((N, 16), 'f4')
    height = np.ones(N, 'f4')
    a = best(lambda: robots[:, 2].sum())
    b = best(lambda: height.sum())
    print(f'로봇별로 놓기: {a:.2f} ms, '
          f'종류별로 놓기: {b:.2f} ms ({a / b:.1f}배)')
    big = np.ones((6000, 6000), 'f4')
    out = np.zeros(6000, 'f4')

    def rows():
        for i in range(6000):
            out[i] = big[i].sum()

    def cols():
        for i in range(6000):
            out[i] = big[:, i].sum()

    a, b = best(cols, 3), best(rows, 3)
    print(f'세로로 읽기: {a:.0f} ms, 가로로 읽기: {b:.0f} ms '
          f'({a / b:.0f}배)')
