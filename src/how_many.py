"""느린 1%를 알려면 몇 번 재야 할까?
실행: python src/how_many.py"""
import math
import numpy as np

if __name__ == '__main__':
    n = math.log(.05) / math.log(.99)
    print(f'느린 1%를 한 번이라도 만날 확률이 95%가 되려면 {math.ceil(n)}번')
    late = np.loadtxt('data/late_ms.csv')     # 9편의 로봇, 813번
    rng = np.random.default_rng(0)
    print(f'진짜 느린 1%: {np.quantile(late, .99):.1f} ms')
    for n in (10, 30, 100, 300):
        r = [np.quantile(rng.choice(late, n), .99)
             for _ in range(2000)]
        meet = 1 - .99 ** n
        print(f'{n:3d}번 재기: 만날 확률 {100 * meet:3.0f}%,  '
              f'잰 값은 {np.quantile(r, .05):.1f} ~ '
              f'{np.quantile(r, .95):.1f} ms')
