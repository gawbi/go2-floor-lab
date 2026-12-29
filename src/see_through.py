"""비치는 물방울을 겹치면 무슨 색? 앞에서부터 더하기
실행: python src/see_through.py"""
import os
import numpy as np


def stack(colors, alphas, back):
    """앞에 있는 것부터 차례로. left는 아직 남은 빛"""
    total, left = np.zeros(3), 1.
    for c, a in zip(colors, alphas):
        total += left * a * np.array(c)
        left *= 1 - a
    return total + left * np.array(back), left


if __name__ == '__main__':
    red, blue, white = [.9, .2, .15], [.15, .35, .9], [1, 1, 1]
    for name, order in (('빨강이 앞', [red, blue]), ('파랑이 앞', [blue, red])):
        c, left = stack(order, [.6, .6], white)
        print(f'{name}: 색 {np.round(c, 2)}, 뒤까지 남은 빛 {left:.2f}')
    left = 1.
    for k in range(1, 9):
        left *= .5
        print(f'반쯤 비치는 물방울 {k}개: 남은 빛 {100 * left:.1f}%')
    for s in (0, 1, 2, 3):
        print(f'가운데에서 {s}칸: 진하기 {np.exp(-.5 * s * s):.3f}')
    if not os.path.exists('results/splat2d.npz'):
        raise SystemExit('물방울 그림의 점수는 splat2d.py를 먼저 돌리면 나와요')
    z = np.load('results/splat2d.npz')
    for n in (50, 300, 2000):
        e = np.sqrt(((z[f'film{n}'][-1] - z['photo']) ** 2).mean())
        print(f'물방울 {n}개: 평균 {100 * e:.1f}% 틀림, '
              f'{20 * np.log10(1 / e):.1f} dB, 숫자 {9 * n}개 '
              f'(사진은 {128 * 128 * 3}개)')
