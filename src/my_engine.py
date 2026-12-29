"""직접 만든 물리 엔진. 공만 다뤄요. 속은 진짜 엔진과 같아요.
실행: python src/my_engine.py"""
import numpy as np


class World:
    def __init__(self, x, r, mu=0.5, g=(0, -9.81), wide=1.0):
        self.x = np.array(x, float)        # 자리 (n, 2)
        self.v = np.zeros_like(self.x)     # 속도
        self.r = np.array(r, float)        # 반지름
        self.w = 1 / (1000 * np.pi * self.r ** 2)  # 1 / 무게
        self.mu, self.g = mu, np.array(g)
        self.wide = wide                   # 벽까지 거리

    def touch(self):
        """1. 닿은 곳 찾기: 누가, 어느 방향으로, 얼마나 깊이"""
        out, x, r = [], self.x, self.r
        for i in range(len(x)):
            for n, wall in (((0, 1), 0), ((1, 0), -self.wide),
                            ((-1, 0), -self.wide)):
                deep = r[i] + wall - x[i] @ n
                if deep > 0:
                    out.append((i, -1, np.array(n, float), deep))
        for i, j in near(x, r):
            gap = x[i] - x[j]
            far = np.linalg.norm(gap)
            deep = r[i] + r[j] - far
            if deep > 0:
                out.append((i, j, gap / far, deep))
        return out

    def solve(self, hits, dt, times):
        """3. 안 뚫리게 하는 충격 구하기: 한 쌍씩, 여러 번"""
        push, rub = np.zeros(len(hits)), np.zeros(len(hits))
        w = np.append(self.w, 0)           # 벽은 무한히 무겁다
        v = np.vstack([self.v, [0, 0]])
        for _ in range(times):
            for k, (i, j, n, deep) in enumerate(hits):
                m = 1 / (w[i] + w[j])
                fix = 0.2 / dt * max(deep - 0.0005, 0)
                old = push[k]
                push[k] = max(0, old - m * (
                    (v[i] - v[j]) @ n - fix))
                kick = (push[k] - old) * n
                v[i] += w[i] * kick
                v[j] -= w[j] * kick
                t = np.array([-n[1], n[0]])
                old, top = rub[k], self.mu * push[k]
                rub[k] = np.clip(old - m * ((v[i] - v[j]) @ t),
                                 -top, top)
                kick = (rub[k] - old) * t
                v[i] += w[i] * kick
                v[j] -= w[j] * kick
        self.v = v[:-1]

    def step(self, dt=0.005, times=10):
        hits = self.touch()
        self.v += self.g * dt              # 2. 힘으로 속도를
        self.solve(hits, dt, times)
        self.x += self.v * dt              # 4. 속도로 자리를
        return len(hits)


def near(x, r):
    """가까운 쌍만: 왼쪽부터 줄 세우고 겹칠 만한 것만 보기"""
    order = np.argsort(x[:, 0] - r)
    for a, i in enumerate(order):
        for j in order[a + 1:]:
            if x[j, 0] - r[j] > x[i, 0] + r[i]:
                break
            yield i, j


def slope(mu, deg=20, seconds=2):
    """3편의 비탈 문제를 내 엔진으로"""
    a = np.radians(deg)
    g = 9.81 * np.array([np.sin(a), -np.cos(a)])
    w = World([[0, 0.1]], [0.1], mu, g, wide=99)
    for _ in range(int(seconds / 0.002)):
        w.step(0.002)
    return w.x[0, 0]


if __name__ == '__main__':
    w = World([[0, 50]], [0.1], wide=99)
    for _ in range(200):
        w.step()
    print(f'1초 떨어진 거리 {50 - w.x[0, 1]:.3f} m '
          f'(공식 {9.81 / 2:.3f} m)')
    a = np.radians(20)
    exact = 9.81 * (np.sin(a) - 0.3 * np.cos(a)) / 2 * 2 ** 2
    from slope_box import slide
    print(f'비탈 2초: 내 엔진 {slope(0.3):.3f} m, '
          f'MuJoCo {slide(0.3):.3f} m, 공식 {exact:.3f} m')
    rng = np.random.default_rng(1)
    w = World(rng.uniform([-.9, .2], [.9, 3.2], (60, 2)),
              rng.uniform(.06, .12, 60))
    film = []
    for i in range(1000):
        n = w.step()
        if i % 4 == 0:
            film.append(w.x.copy())
    deep = max([h[3] for h in w.touch()] + [0])
    print(f'공 60개: 닿은 곳 {n}개, '
          f'제일 깊이 파고든 곳 {1000 * deep:.1f} mm, '
          f'제일 빠른 공 {np.abs(w.v).max():.3f} m/s')
    np.savez('results/my_engine.npz', x=film, r=w.r)
