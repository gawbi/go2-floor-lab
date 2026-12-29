"""모눈을 두 배 촘촘하게 하면 몇 배 느려질까?
실행: python src/mpm_cost.py"""
import time
from mpm import Mpm, SAND


def cost(n, seconds=0.1):
    m = Mpm(size=1, n=n, E=1e6, rho=1600, dt=5e-5 * 96 / n)
    m.add(SAND, .34, .66, .16, .48)
    t = time.process_time()
    m.run(seconds)
    return len(m.P), round(seconds / m.w.dt), \
        time.process_time() - t


if __name__ == '__main__':
    before = None
    for n in (48, 96, 192):
        k, steps, sec = cost(n)
        print(f'모눈 {n:3d}칸: 알갱이 {k:6,}개 x {steps:5,}걸음'
              f' = {sec:5.2f}초'
              + (f' ({sec / before:.1f}배)' if before else ''))
        before = sec
