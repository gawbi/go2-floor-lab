"""잰 값에는 폭이 있어요. 그 폭을 그대로 시뮬에 넣어요.
실행: python src/mix.py"""
import numpy as np

rng = np.random.default_rng(0)


def score(mu):
    """3편에서 찾은 절벽 곡선"""
    return 100 / (1 + np.exp(-88 * (mu - 0.256)))


for name, mid, wide in (('마른 흙', 0.55, 0.05),
                        ('물 준 흙', 0.31, 0.03),
                        ('물 준 흙, 대충 잼', 0.31, 0.08)):
    mu = rng.normal(mid, wide, 100000)
    low = 100 * (mu < 0.256).mean()
    print(f'{name}: 가운데 값만 쓰면 {score(mid):.0f}점, '
          f'폭까지 넣으면 {score(mu).mean():.0f}점, '
          f'절벽 아래일 확률 {low:.0f}%')
