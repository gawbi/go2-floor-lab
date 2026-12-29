"""발을 몇 조각으로 나눠야 할까? 표에서 찾아 더하기
실행: python src/how_many_plates.py"""
import time
import numpy as np

# rft.py가 만든 표: 2 cm 깊이에서 버티는 힘 (kPa)
DEG = np.array([0, 15, 30, 45, 60, 75])
KPA = np.array([20.6, 19.6, 17.7, 13.1, 8.7, 5.9])


def add_up(n, r=.03, d=.03):
    """반지름 3 cm짜리 둥근 발을 n조각으로. 깊이 3 cm"""
    a = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
    p = np.stack([r * np.sin(a), r - r * np.cos(a)], 1)
    total, rows = 0, []
    for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
        tilt = abs(np.degrees(np.arctan2(y1 - y0, x1 - x0)))
        depth = d - (y0 + y1) / 2          # 조각 가운데의 깊이
        long = np.hypot(x1 - x0, y1 - y0)
        kpa = np.interp(tilt, DEG, KPA) * np.sqrt(depth / .02)
        rows.append((tilt, depth, long, 1000 * kpa * long))
        total += rows[-1][-1]
    return total, rows


if __name__ == '__main__':
    print('세 조각으로 손계산:')
    for tilt, depth, long, F in add_up(3)[1]:
        print(f'  기울기 {tilt:2.0f}도, 깊이 {100 * depth:.1f} cm, '
              f'길이 {100 * long:.1f} cm -> {F:4.0f} N')
    for n in (1, 3, 6, 12, 32, 100):
        print(f'{n:3d}조각: {add_up(n)[0]:5.0f} N')
    t = time.perf_counter()
    for _ in range(100):
        add_up(12)
    t = (time.perf_counter() - t) / 100
    print(f'12조각 더하는 데 {1e6 * t:.0f} µs. '
          f'알갱이로 한 번 누르기는 40초쯤 ({40 / t:,.0f}배)')
