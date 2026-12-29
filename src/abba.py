"""배터리가 닳는 동안 두 정책을 공평하게 비교하기.
실행: python src/abba.py"""
import numpy as np

rng = np.random.default_rng(0)


def trial(order, drop=1.0):
    """둘은 똑같은 80점짜리. 한 번 뛸 때마다 1점씩 나빠져요"""
    score = {'A': [], 'B': []}
    for t, who in enumerate(order):
        score[who].append(80 - drop * t + rng.normal(0, 3))
    return np.mean(score['B']) - np.mean(score['A'])


for name, order in (('A 열 번, B 열 번', 'A' * 10 + 'B' * 10),
                    ('번갈아 ABAB', 'AB' * 10),
                    ('ABBA 반복', 'ABBA' * 5)):
    gap = np.mean([trial(order) for _ in range(2000)])
    print(f'{name:12s}: B가 {gap:+.1f}점으로 보임 '
          f'(진짜는 0)')
