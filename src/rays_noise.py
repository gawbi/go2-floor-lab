"""광선을 늘리면 얼룩은 얼마나 줄까?
실행: python src/rays_noise.py (libtrace.so 먼저)"""
import time
import numpy as np
from trace import Scene, draw, load, robot
from draw_robot import camera


def setup():
    s = Scene()
    eye, right, up, front, wide = camera(
        np.array([.03, 0, .18]), 1.9, 60, -16)
    s.cam[:] = [float(v) for v in
                [*eye, *right, *up, *front, wide]]
    sun = np.array([-.45, -.5, .62])
    s.sun[:] = [float(v) for v in sun / np.linalg.norm(sun)]
    s.sun_col[:] = 3.2, 3.0, 2.7
    s.sky_top[:] = .30, .48, .80
    s.sky_low[:] = .78, .84, .90
    s.ground[:] = .30, .205, .13
    s.wet, s.bump = 0, .55
    return s


LOOK = [[.62, .62, .60, .28, 0], [.08, .08, .08, .5, 0]]

if __name__ == '__main__':
    load(*robot())
    s, first = setup(), None
    for n in (4, 16, 64):
        t = time.process_time()
        a = draw(160, 150, s, LOOK, n) / n
        sec = time.process_time() - t
        b = draw(160, 150, s, LOOK, n, start=1000) / n
        grain = np.abs(a - b).mean() / np.sqrt(2)
        first = first or grain * 2
        print(f'광선 {n:3d}개: 얼룩 {grain:.4f}, '
              f'식의 예상 {first / np.sqrt(n):.4f}, {sec:.1f}초')
