"""작은 MPM을 파이썬에서 부르기
먼저: gcc -O3 -march=native -ffast-math -shared
      -fPIC src/mpm.c -o src/libmpm.so -lm
실행: python src/mpm.py"""
import ctypes as C
import os
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
JELLY, SAND, SNOW, MUD = 0, 1, 2, 3

DOT = np.dtype([
    ('x', 'f4'), ('y', 'f4'), ('u', 'f4'), ('v', 'f4'),
    ('C', 'f4', 4), ('F', 'f4', 4),
    ('J', 'f4'), ('kind', 'i4')])


class World(C.Structure):
    _fields_ = [('n', C.c_int)] + [
        (k, C.c_float) for k in
        'size dt mass vol E nu mu floor_mu '
        'fx fy fr fu fv edge push'.split()]


class Mpm:
    def __init__(self, size=1., n=128, dt=1e-4, E=1e5,
                 nu=.3, rho=1000, mu=.6, per_cell=4,
                 floor_mu=.6):
        h = size / n
        self.vol = h * h / per_cell
        self.w = World(
            n=n, size=size, dt=dt, vol=self.vol,
            mass=self.vol * rho, E=E, nu=nu, mu=mu,
            floor_mu=floor_mu)
        self.P = np.zeros(0, DOT)
        self.grid = np.zeros(n * n * 3, 'f4')
        self.lib = C.CDLL(os.path.join(HERE, 'libmpm.so'))

    def add(self, kind, x0, x1, y0, y1, v=0, seed=0,
            inside=None, stick=0):
        """네모 안을 알갱이로 채우기"""
        rng = np.random.default_rng(seed)
        count = int((x1 - x0) * (y1 - y0) / self.vol)
        p = np.zeros(count, DOT)
        p['x'] = rng.uniform(x0, x1, count)
        p['y'] = rng.uniform(y0, y1, count)
        p['v'] = v
        p['F'][:, [0, 3]] = 1
        p['J'] = 0 if kind == SAND else 1
        if kind == MUD:              # 붙는 힘(Pa) -> 비율로
            p['J'] = stick * (1 + self.w.nu) / self.w.E
        p['kind'] = kind
        if inside:
            p = p[inside(p['x'], p['y'])]
        self.P = np.concatenate([self.P, p])

    def run(self, seconds):
        """seconds초만큼 앞으로. 발이 받은 힘을 돌려준다"""
        steps = max(1, round(seconds / self.w.dt))
        force = np.zeros(steps, 'f4')
        ptr = lambda a: a.ctypes.data_as(C.c_void_p)
        self.lib.run(ptr(self.P), len(self.P),
                     C.byref(self.w), ptr(self.grid),
                     steps, ptr(force))
        return force


def drop(kind, seconds=1.2, fps=60, **kw):
    """같은 네모를 떨어뜨려보기"""
    m = Mpm(size=1, n=96, **kw)
    m.add(kind, .34, .66, .16, .48, v=-1.5)
    film = []
    for _ in range(int(seconds * fps)):
        m.run(1 / fps)
        film.append(np.stack([m.P['x'], m.P['y']], 1))
    return np.array(film), m


if __name__ == '__main__':
    for name, kind, kw in (
            ('젤리', JELLY, dict(E=4e4, rho=1000)),
            ('모래', SAND, dict(E=1e6, rho=1600, dt=5e-5)),
            ('눈', SNOW, dict(E=1.4e5, nu=.2, rho=400))):
        t = time.time()
        film, m = drop(kind, **kw)
        wide = np.ptp(film[-1][:, 0])
        high = np.percentile(film[-1][:, 1], 99)
        print(f'{name}: 알갱이 {len(m.P):,}개, '
              f'폭 {wide:.2f} m, 높이 {high:.2f} m, '
              f'{time.time() - t:.1f}초 걸림')
