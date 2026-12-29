"""절벽 위치 0.256은 얼마나 믿을 만할까? 다시 뽑기로 확인해요.
실행: python src/again.py"""
import csv
import numpy as np

rows = list(csv.DictReader(open('results/friction.csv')))
mu = np.array([float(r['mu']) for r in rows])
ok = np.array([r['ok'] == 'True' for r in rows], float)
rng = np.random.default_rng(0)
MID = np.arange(.20, .32, .001)
K = np.arange(20, 200, 4)
P = 1 / (1 + np.exp(-K[:, None, None]
                    * (mu - MID[:, None])))
P = P.clip(1e-9, 1 - 1e-9)
good, bad = np.log(P), np.log(1 - P)


def cliff(pick):
    """뽑힌 시험들만으로 절벽을 다시 찾기"""
    n = np.bincount(pick, minlength=len(mu))
    score = (good * (n * ok) + bad * (n * (1 - ok))).sum(2)
    k, i = np.unravel_index(score.argmax(), score.shape)
    return MID[i]


found = [cliff(rng.integers(0, len(mu), len(mu)))
         for _ in range(200)]  # 1,200장을 다시 뽑기, 200번
a, b = np.percentile(found, [2.5, 97.5])
print(f'절벽은 {a:.3f}~{b:.3f} 사이')
