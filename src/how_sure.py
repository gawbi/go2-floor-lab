"""몇 번 시험해야 등수를 믿을 수 있을까?
실행: python src/how_sure.py"""
import numpy as np

A, B = .6, .5                      # 진짜 실력: A가 10점 더 좋다

if __name__ == '__main__':
    rng, rows = np.random.default_rng(0), []
    for n in (10, 20, 50, 100, 200, 400, 1000):
        a = rng.binomial(n, A, 200000)
        b = rng.binomial(n, B, 200000)
        flip = 100 * ((a < b) + .5 * (a == b)).mean()
        blur = 100 * np.sqrt(A * (1 - A) / n + B * (1 - B) / n)
        rows.append((n, flip, blur))
        print(f'{n:4d}번씩: 등수가 뒤집힐 확률 {flip:4.1f}%, '
              f'점수 차이의 흔들림 {blur:4.1f}점')
    np.savez('results/how_sure.npz', rows=np.array(rows))
