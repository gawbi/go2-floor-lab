"""운이 점수를 얼마나 흔드나. 진짜 실력을 아는 로봇으로 실험해요.
실행: python src/luck.py"""
import numpy as np
from score import wilson

rng = np.random.default_rng(0)
SKILL = 0.9                    # 진짜 실력: 90점짜리 로봇

for n in (10, 20, 100, 400):
    # n번짜리 시험을 만 번 치르게 해요
    ok = rng.binomial(n, SKILL, 10000)
    score = 100 * ok / n
    low, high = np.percentile(score, [2.5, 97.5])
    hit = 0
    for k in ok[:2000]:        # 오차 범위가 90을 품었나
        a, b = wilson(k, n)
        hit += a <= 100 * SKILL <= b
    print(f'{n:3d}번 시험: 점수가 {low:.0f}~{high:.0f}점 '
          f'사이에서 널뛰기, '
          f'오차 범위가 진짜를 품은 비율 '
          f'{hit / 20:.0f}%')


def need(p, e, z=1.96):
    """오차를 e 안으로 줄이려면 몇 번?"""
    return int(np.ceil(z * z * p * (1 - p) / e ** 2))


for e in (0.10, 0.05, 0.03, 0.01):
    print(f'오차 {100 * e:.0f}점 안쪽: {need(SKILL, e):,}번')
