"""사진은 몇 점짜리면 될까? 그리고 메모리는 얼마나 먹을까?
실행: python src/texel.py"""
import math


def need(size, near, f=554):
    """물건 겉의 길이 size(m)를 near(m) 앞에서 볼 때"""
    return size * f / near


def megabytes(n, maps=1):
    """한 점에 4바이트, 작은 복사본까지 3분의 1 더"""
    return n * n * 4 * 4 / 3 * maps / 1e6


if __name__ == '__main__':
    around = 2 * math.pi * .1625        # 양동이 둘레
    for near in (3, 1, .3):
        n = need(around, near)
        pick = 2 ** math.ceil(math.log2(n))
        print(f'{near:3} m 앞: {n:5.0f}점이면 충분 -> {pick}')
    for n in (1024, 2048, 4096):
        print(f'{n}짜리 한 장 {megabytes(n):5.1f} MB,  '
              f'물건 100개 x 3장 {megabytes(n, 300) / 1e3:5.1f} GB')
