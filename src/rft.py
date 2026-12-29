"""조각을 더하면 발이 받는 힘이 맞을까? (2013년 논문 따라 하기)
먼저: gcc -O3 -march=native -ffast-math -shared -fPIC \\
           src/rft.c -o src/librft.so -lm
실행: python src/rft.py   (5분쯤 걸려요)"""
import ctypes as C
import numpy as np
from mpm import Mpm, SAND

LIB = C.CDLL('src/librft.so')
WIDE = .04                       # 판의 폭 4 cm


def push(line, depth=.045, speed=.25):
    """꺾은선 모양의 발을 모래에 곧게 눌러요"""
    line = np.asarray(line, 'f4')
    line = (line - [line[:, 0].mean(),
                    line[:, 1].min()]).astype('f4')
    h = .36 / 132
    dt = .28 * h / np.sqrt(1.35 * 1e6 / 1600)
    m = Mpm(size=.36, n=132, dt=dt, E=1e6, rho=1600,
            per_cell=4, mu=.7)
    m.lib, m.w.edge = LIB, .012
    keep = np.ascontiguousarray(line)
    LIB.shape(keep.ctypes.data_as(C.c_void_p), len(keep))
    m.add(SAND, .012, .348, .012, .142)
    m.run(.05)                   # 모래가 가라앉게
    top = np.percentile(m.P['y'], 99.7)
    m.w.fr, m.w.fx = .004, .18
    m.w.fy, m.w.fv = top + .0045, -speed
    D, F = [], []
    for _ in range(60):
        q = m.run(depth / speed / 60)
        F.append(q.mean())
        D.append(top - m.w.fy + .004)
    return np.array(D), np.array(F)


def table():
    """판을 여러 각도로 눌러서 만든 표"""
    out = {}
    for deg in (0, 15, 30, 45, 60, 75):
        r = np.radians(deg)
        c, s = WIDE / 2 * np.cos(r), WIDE / 2 * np.sin(r)
        D, F = push([(-c, -s), (c, s)])
        # 힘 = a x 깊이^0.5 를 판을 따라 더한 것
        t = np.linspace(0, 1, 41)
        x = np.array([np.trapezoid(np.sqrt(np.clip(
            d - t * 2 * s, 0, None)), t) * WIDE for d in D])
        ok = D > .006
        out[deg] = (F[ok] * x[ok]).sum() / (x[ok]**2).sum()
        print(f'{deg:2d}도: 2 cm 깊이에서 '
              f'{out[deg] * .02 ** .5 / 1000:4.1f} kPa')
    return out


def add_up(line, tab, d):
    """발을 조각내고, 표에서 찾아서 더하기"""
    total = 0
    for p, q in zip(line[:-1], line[1:]):
        z = d - (p[1] + q[1]) / 2
        deg = abs(np.degrees(np.arctan2(
            q[1] - p[1], q[0] - p[0])))
        deg = min(deg, 180 - deg)
        if z > 0:
            total += np.interp(deg, list(tab),
                               list(tab.values())) \
                * np.sqrt(z) * np.hypot(*(q - p))
    return total


if __name__ == '__main__':
    tab = table()
    a = np.linspace(-1.57, 1.57, 33)
    bowl = .03 * np.stack([np.sin(a), -np.cos(a)], 1)
    for name, line in (('볼록한 발', bowl),
                       ('오목한 발', bowl * [1, -1])):
        line = line - [0, line[:, 1].min()]
        D, F = push(line)
        for d in (.02, .03):
            print(f'{name} {100 * d:.0f} cm: 눌러서 잰 힘 '
                  f'{np.interp(d, D, F):5.0f}, 조각을 더한 힘 '
                  f'{add_up(line, tab, d):5.0f}')
