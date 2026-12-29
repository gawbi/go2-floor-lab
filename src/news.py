"""맨 위의 무게가 바닥까지 전해지는 데 몇 번 걸릴까?
실행: python src/news.py"""
import numpy as np
from my_engine import World


def arrive(n, times):
    """공 n개를 쌓고, 바닥이 받친 힘 / 진짜 무게"""
    w = World([[0, 0.0999 + 0.1998 * i] for i in range(n)],
              [0.1] * n, wide=99)
    hits = w.touch()
    dt = 0.005
    w.v += w.g * dt
    before = w.v.copy()
    w.solve(hits, dt, times)
    # 전체가 얻은 속도 = 바닥이 준 충격
    push = ((w.v - before)[:, 1] / w.w).sum()
    return push / (n * 9.81 * dt / w.w[0])


def need(n, goal=0.95):
    for times in range(1, 999):
        if arrive(n, times) > goal:
            return times


if __name__ == '__main__':
    print('8개를 쌓고 반복하면:', *[
        f'{t}번 {100 * arrive(8, t):.0f}%' for t in (1, 5, 20, 50)])
    for n in (2, 4, 8, 16):
        print(f'{n:2d}개: 95%가 전해지려면 {need(n)}번')
