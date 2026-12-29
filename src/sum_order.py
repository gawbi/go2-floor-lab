"""0.1을 천만 번 더하면 정말 백만일까? 더하는 순서의 이야기
실행: python src/sum_order.py"""
import numpy as np

N = 10_000_000


def one_by_one(x):
    """한 명이 처음부터 끝까지 차례로"""
    return np.cumsum(x, dtype='f4')[-1]


def tree(x):
    """둘씩 짝지어 더하기. 반씩 줄어든다"""
    steps = 0
    while len(x) > 1:
        if len(x) % 2:
            x = np.append(x, np.float32(0))
        x = x[::2] + x[1::2]
        steps += 1
    return x[0], steps


def whole(x, scale=2 ** 20):
    """소수를 정수로 바꿔서 더하기"""
    return np.round(x.astype('f8') * scale).astype('i8').sum() / scale


if __name__ == '__main__':
    x = np.full(N, .1, 'f4')
    s, steps = tree(x)
    print(f'한 줄로 차례로:  {one_by_one(x):>12,.1f}')
    print(f'둘씩 짝지어서:   {s:>12,.1f}  ({steps}번 만에)')

    rng = np.random.default_rng(0)
    force = rng.lognormal(0, 2, 1_000_000).astype('f4')
    print('\n크고 작은 힘 백만 개를 순서만 섞어서')
    for k in range(3):
        f = rng.permutation(force)
        print(f'  차례로 {one_by_one(f):,.2f}   '
              f'짝지어 {tree(f)[0]:,.2f}   정수로 {whole(f):,.4f}')
    print(f'  진짜 답 {force.astype("f8").sum():,.4f}')
