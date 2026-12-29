"""벽을 몇 조각으로 나눠야 할까? 달걀을 부어서 재보기
실행: python src/pieces.py (1분쯤)"""
import time
import numpy as np
from egg_test import pour

R0, R1, H, T = .13, .1625, .28, .008


def cut(n):
    """벽 n조각 + 바닥 1조각. 조각마다 볼록하다"""
    s = np.arange(n + 1) * 2 * np.pi / n
    walls = [np.array([((r - t) * np.cos(a), (r - t) * np.sin(a), z)
                       for r, z in ((R0, 0), (R1, H))
                       for t in (0, T) for a in s[k:k + 2]])
             for k in range(n)]
    base = np.array([(R0 * np.cos(a), R0 * np.sin(a), z)
                     for z in (0, T) for a in s[:-1]])
    return walls + [base]


if __name__ == '__main__':
    whole = [np.concatenate(cut(16))]
    for n in (0, 4, 8, 16, 32):
        parts = cut(n) if n else whole
        gap = R1 * (1 - np.cos(np.pi / n)) * 1000 if n else 0
        t = time.process_time()
        eggs = pour(parts)
        t = time.process_time() - t
        name = f'벽 {n:2d}조각' if n else '통째로  '
        print(f'{name}  달걀 {eggs:2d} / 30   '
              f'제일 뜨는 곳 {gap:5.1f} mm   계산 {t:4.1f}초')
