"""절벽의 위치와 가파름을 식으로 찾아요.
실행: python src/cliff.py"""
import csv
import numpy as np

rows = list(csv.DictReader(open('results/friction.csv')))
mu = np.array([float(r['mu']) for r in rows])
ok = np.array([r['ok'] == 'True' for r in rows], float)


def curve(mu, mid, k):
    """S자 곡선: mid에서 절반, k는 가파름"""
    return 1 / (1 + np.exp(-k * (mu - mid)))


def surprise(mid, k):
    """이 곡선이라면 이 결과가 얼마나 뜻밖인가"""
    p = np.clip(curve(mu, mid, k), 1e-9, 1 - 1e-9)
    return -(ok * np.log(p)
             + (1 - ok) * np.log(1 - p)).mean()


# 제일 덜 뜻밖인 곡선을 하나씩 찾아보기
best = min((surprise(a, k), a, k)
           for a in np.arange(.15, .40, .001)
           for k in np.arange(10, 200, 2))
_, mid, k = best
print(f'절반이 되는 마찰 {mid:.3f}, 가파름 {k:.0f}')
for want in (0.95, 0.99):
    need = mid + np.log(want / (1 - want)) / k
    print(f'{100 * want:.0f}점을 넘으려면 마찰 {need:.2f}')
