"""더하는 순서만 바꿔도 답이 달라진다.
실행: python src/add_order.py"""
import numpy as np

if __name__ == '__main__':
    a, b, c = np.float32([1e8, 1, -1e8])
    print('(1억 + 1) - 1억 =', (a + b) + c)
    print('(1억 - 1억) + 1 =', (a + c) + b)
    x = np.random.default_rng(0).normal(0, 100, 1_000_000)
    x = x.astype('f4')
    add = lambda q: np.add.accumulate(q)[-1]
    print(f'백만 개를 앞에서부터: {add(x):.3f}')
    print(f'백만 개를 뒤에서부터: {add(x[::-1]):.3f}')
    print(f'정확한 답:            {x.astype("f8").sum():.3f}')
