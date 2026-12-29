"""알갱이 하나를 모눈점 셋에 나눠 주고, 다시 돌려받기.
실행: python src/share.py"""
import numpy as np


def weight(a):
    """가까운 점 셋에 얼마씩? a: 왼쪽 점에서 떨어진 거리(칸)"""
    return np.array([0.5 * (1.5 - a) ** 2,
                     0.75 - (a - 1) ** 2,
                     0.5 * (a - 0.5) ** 2])


if __name__ == '__main__':
    np.set_printoptions(precision=3, suppress=True)
    for a in (0.6, 1.0, 1.3):
        w = weight(a)
        print(f'{a}칸: {w}  더하면 {w.sum():.3f}, '
              f'무게중심 {w @ [0, 1, 2]:.3f}')
    # 알갱이 1,000개의 무게와 기세가 그대로인지
    rng = np.random.default_rng(0)
    x, v = rng.uniform(2, 8, 1000), rng.normal(0, 1, 1000)
    m, mv = np.zeros(12), np.zeros(12)
    for q, s in zip(x, v):
        b = int(q - 0.5)
        w = weight(q - b)
        m[b:b + 3] += w
        mv[b:b + 3] += w * s
    print(f'무게 {len(x)} -> {m.sum():.3f}, '
          f'기세 {v.sum():.4f} -> {mv.sum():.4f}')
