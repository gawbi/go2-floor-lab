"""두 로봇을 같은 시험지로 비교해요.
실행: python src/compare.py"""
from math import comb
from multiprocessing import Pool
import numpy as np
from walk import load
from score import run_once, passed

N, MU = 100, 0.26


def job(a):
    kind, seed = a
    m = load(MU)
    if kind == 'B':            # B는 발고무가 조금 더 좋아요
        m.geom_friction[:, 0] = MU + 0.01
    return passed(run_once(m, seed))


def lucky(a_only, b_only):
    """동전 던지기로도 이만큼 갈릴 확률"""
    n = int(a_only + b_only)
    k = int(min(a_only, b_only))
    p = sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


if __name__ == '__main__':
    with Pool() as pool:
        A = np.array(pool.map(job, [('A', s) for s in range(N)]))
        B = np.array(pool.map(job, [('B', s) for s in range(N)]))
    a_only, b_only = (A & ~B).sum(), (B & ~A).sum()
    print(f'A {A.sum()}점, B {B.sum()}점')
    print(f'둘 다 성공 {(A & B).sum()}, '
          f'둘 다 실패 {(~A & ~B).sum()}')
    print(f'A만 성공 {a_only}, B만 성공 {b_only}')
    print(f'운으로 이럴 확률 {100 * lucky(a_only, b_only):.1f}%')
