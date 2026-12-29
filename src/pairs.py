"""다 비교하기 vs 줄 세워서 가까운 것만 보기.
실행: python src/pairs.py"""
import time
import numpy as np
from my_engine import near


def slow(x, r):
    """모든 쌍을 다 보기"""
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            yield i, j


def clock(f, x, r):
    t = time.process_time()
    n = sum(1 for _ in f(x, r))
    return n, 1000 * (time.process_time() - t)


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    for n in (100, 1000, 3000):
        x = rng.uniform(0, n ** 0.5, (n, 2))
        r = np.full(n, 0.3)
        a, ta = clock(slow, x, r)
        b, tb = clock(near, x, r)
        print(f'공 {n:4d}개: 다 보기 {a:9,}쌍 {ta:6.0f} ms, '
              f'줄 세우기 {b:7,}쌍 {tb:5.0f} ms')
