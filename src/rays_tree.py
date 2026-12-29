"""삼각형이 열 배 늘면 광선은 몇 배 느려질까?
실행: python src/rays_tree.py (libtrace.so 먼저)"""
import time
import numpy as np
from my_raster import ball
from rays_noise import setup, LOOK
from trace import draw, load


def cost(n):
    """삼각형 약 4n²개로 만든 공을 그리는 시간"""
    T = ball(np.array([0, 0, .25]), .25, n).astype('f4')
    N = T - [0, 0, .25]
    N = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-9)
    load(T.reshape(-1, 9), N.reshape(-1, 9),
         np.zeros(len(T), 'i4'))
    t = time.process_time()
    draw(240, 220, setup(), LOOK, 4, bounce=0)
    sec = time.process_time() - t
    return len(T), 1e9 * sec / (240 * 220 * 4)


if __name__ == '__main__':
    first = None
    for n in (16, 50, 160, 500):
        k, ns = cost(n)
        first = first or (k, ns)
        print(f'삼각형 {k:9,}개: 광선 하나에 {ns:5.0f} ns '
              f'(삼각형 {k / first[0]:5.0f}배, '
              f'시간 {ns / first[1]:.1f}배)')
