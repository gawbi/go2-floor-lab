"""작은 계산 하나 바꾸기: 범인을 찾은 다음에 할 일.
실행: python src/small_cross.py"""
import time
import numpy as np
from walk_soil import job

slow = np.cross


def fast(a, b):
    """숫자 세 개짜리 외적은 손으로 쓰는 게 빠르다"""
    x, y, z = a
    u, v, w = b
    return np.array([y * w - z * v,
                     z * u - x * w,
                     x * v - y * u])


def clock(f, n=20_000):
    a, b = np.array([.1, .2, .3]), np.array([1., 2, 5])
    t = time.perf_counter()
    for _ in range(n):
        f(a, b)
    return 1e6 * (time.perf_counter() - t) / n


def walk(f):
    np.cross = f                       # 잠깐 바꿔 끼우기
    out = min((lambda t: (job((10, 0.6, 0.0025, True, 0)),
                          time.perf_counter() - t)[1])(
        time.perf_counter()) for _ in range(3))
    r = job((10, 0.6, 0.0025, True, 0))['dist']
    np.cross = slow
    return out, r


if __name__ == '__main__':
    print(f'np.cross 한 번 {clock(slow):.1f} µs, '
          f'손으로 쓰면 {clock(fast):.1f} µs')
    (a, da), (b, db) = walk(slow), walk(fast)
    print(f'흙 위에서 한 번 걷기 {a:.2f}초 -> {b:.2f}초')
    print(f'걸은 거리의 차이 {abs(da - db):.1e} m')
