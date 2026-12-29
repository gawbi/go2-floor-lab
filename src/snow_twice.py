"""밟은 눈을 또 밟으면? 같은 자리를 두 번 누르기
실행: python src/snow_twice.py (2분쯤)"""
import ctypes as C
import numpy as np
from mpm import Mpm, SNOW
from rft import LIB, WIDE


def snowfield(E=1.4e5, rho=300):
    h = .36 / 96
    m = Mpm(size=.36, n=96, dt=.2 * h / np.sqrt(1.35 * E / rho),
            E=E, rho=rho, per_cell=4, mu=.7)
    m.lib, m.w.edge = LIB, .012
    line = np.ascontiguousarray(np.array(
        [[-WIDE / 2, 0], [WIDE / 2, 0]], 'f4'))
    LIB.shape(line.ctypes.data_as(C.c_void_p), 2)
    m.line = line                      # 메모리에서 안 사라지게
    m.add(SNOW, .012, .348, .012, .142)
    m.run(.05)
    m.top = np.percentile(m.P['y'], 99.7)
    m.w.fr, m.w.fx = .004, .18
    m.w.fy = m.top + .006
    return m


def move(m, to, speed=.25, n=50):
    """발을 깊이 to까지 옮기며 힘 재기"""
    start = m.top - m.w.fy + .004
    T = abs(to - start) / speed
    m.w.fv = -np.sign(to - start) * speed
    D, F = [], []
    for _ in range(n):
        q = m.run(T / n)
        D.append(m.top - m.w.fy + .004)
        F.append(q.mean())
    return np.array(D), np.array(F)


if __name__ == '__main__':
    m = snowfield()
    a = move(m, .030)
    move(m, -.004)                     # 발 떼기
    b = move(m, .045, n=75)
    f = lambda r, d: np.interp(d, *r)
    for d in (.02, .03):
        print(f'{100 * d:.0f} cm: 처음 밟을 때 {f(a, d):5.0f} N, '
              f'두 번째 {f(b, d):5.0f} N')
    print(f'두 번째에 3.5 cm까지 {f(b, .035):.0f} N')
    np.savez('results/snow_twice.npz', d1=a[0], f1=a[1],
             d2=b[0], f2=b[1])
