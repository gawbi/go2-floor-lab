"""모래 산의 기울기는 마찰이 정할까?
실행: python src/pile.py (libmpm.so 먼저 만들기)"""
import numpy as np
from mpm import Mpm, SAND


def pile(mu, seconds=1.5):
    """모래 기둥을 무너뜨리고 산비탈의 각도 재기"""
    m = Mpm(size=1, n=96, E=1e6, rho=1600, dt=5e-5, mu=mu)
    m.add(SAND, 0.40, 0.60, 0.03, 0.33)
    m.run(seconds)
    x, y = m.P['x'], m.P['y']
    edge = np.linspace(0.1, 0.9, 41)
    mid = (edge[1:] + edge[:-1]) / 2
    top = np.array([np.quantile(y[(x > a) & (x < b)], .98)
                    if ((x > a) & (x < b)).sum() > 8 else 0
                    for a, b in zip(edge[:-1], edge[1:])])
    base, peak = 0.026, top.max()
    use = (top > base + .2 * (peak - base)) & (
        top < base + .85 * (peak - base))
    slope = np.polyfit(np.abs(mid[use] - .5), top[use], 1)[0]
    return np.degrees(np.arctan(-slope)), m


if __name__ == '__main__':
    out = {}
    for mu in (0.3, 0.6, 0.9):
        a, m = pile(mu)
        out[f'p{mu}'] = np.stack([m.P['x'], m.P['y']], 1)
        print(f'마찰 {mu}: 산비탈 {a:.0f}도, '
              f'atan(마찰) {np.degrees(np.arctan(mu)):.0f}도',
              flush=True)
    np.savez('results/pile.npz', **out)
