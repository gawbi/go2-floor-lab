"""진흙 추가하기: 진흙 벽은 몇 cm까지 서 있을까?
실행: python src/mud.py"""
import numpy as np
from mpm import Mpm, MUD

RHO = 1600


def wall(stick, high=0.30, seconds=1.5):
    """진흙 벽을 세워두고, 끝난 높이를 돌려줘요"""
    m = Mpm(size=1, n=96, E=5e5, rho=RHO, dt=5e-5)
    m.add(MUD, 0.35, 0.65, 0.03, 0.03 + high, stick=stick)
    m.run(seconds)
    return np.quantile(m.P['y'], 0.995) - 0.03, m


if __name__ == '__main__':
    need = RHO * 9.81 * 0.30 / 4
    print(f'30 cm 벽이 서려면 (식): {need:.0f} Pa')
    out = {}
    for stick in (300, 600, 1000, 1400, 3000):
        h, m = wall(stick)
        out[f's{stick}'] = np.stack([m.P['x'], m.P['y']], 1)
        print(f'붙는 힘 {stick:4d} Pa: 끝난 높이 '
              f'{100 * h:4.1f} cm', flush=True)
    np.savez('results/mud.npz', **out)
