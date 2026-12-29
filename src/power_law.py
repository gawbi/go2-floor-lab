"""깊이가 두 배면 힘은 몇 배? 지수를 재는 법
실행: python src/power_law.py (3분쯤)"""
import numpy as np
from rft import push, WIDE

if __name__ == '__main__':
    a = np.linspace(-1.57, 1.57, 33)
    shapes = {'납작한 판': [(-WIDE / 2, 0), (WIDE / 2, 0)],
              '둥근 발': .03 * np.stack([np.sin(a), -np.cos(a)], 1),
              '뾰족한 쐐기': [(-.03, .06), (0, 0), (.03, .06)]}
    keep = {}
    for name, line in shapes.items():
        d, f = push(line)
        ok = (d > .008) & (d < .04)
        n, b = np.polyfit(np.log(d[ok]), np.log(f[ok]), 1)
        keep[name[0] + 'd'], keep[name[0] + 'f'] = d, f
        print(f'{name}: 힘 ~ 깊이^{n:.2f}. 깊이가 두 배면 {2 ** n:.1f}배 '
              f'(2 cm에서 {np.interp(.02, d, f):.0f} N)', flush=True)
    np.savez('results/power_law.npz', **keep)
