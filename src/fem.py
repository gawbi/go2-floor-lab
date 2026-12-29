"""작은 FEM: 고무 발을 삼각형으로 나눠 눌러보기
실행: python src/fem.py"""
import numpy as np


def disc(r=.022, rings=7):
    """동그란 고무 발을 삼각형으로 나누기"""
    pts, rows = [(0., 0.)], [[0]]
    for i in range(1, rings + 1):
        row = []
        for j in range(6 * i):
            a = 2 * np.pi * j / (6 * i)
            row.append(len(pts))
            pts.append((r * i / rings * np.cos(a),
                        r * i / rings * np.sin(a)))
        rows.append(row)
    tri = []
    for i in range(1, rings + 1):
        A, B = rows[i - 1], rows[i]
        for s in range(6):
            for j in range(i):
                b0 = B[(s * i + j) % len(B)]
                b1 = B[(s * i + j + 1) % len(B)]
                a0 = A[(s * (i - 1) + j) % len(A)]
                tri.append((a0, b0, b1))
                if j < i - 1:
                    a1 = A[(s * (i - 1) + j + 1) % len(A)]
                    tri.append((a0, b1, a1))
    return np.array(pts), np.array(tri)


def squash(E, load, nu=.45, rho=1100, wide=.03,
           seconds=.12, dt=5e-6, every=100):
    """발에 무게 load(N)를 천천히 싣기"""
    X, T = disc()
    x = X + [0, .0221]
    v = np.zeros_like(x)
    G = E / 2 / (1 + nu)
    lam = E * nu / (1 + nu) / (1 - 2 * nu)
    D = np.stack([X[T[:, 1]] - X[T[:, 0]],
                  X[T[:, 2]] - X[T[:, 0]]], 2)
    area = np.linalg.det(D) / 2
    inv = np.linalg.inv(D)
    mass = np.zeros(len(X))
    for k in range(3):
        np.add.at(mass, T[:, k], rho * area * wide / 3)
    top = X[:, 1] > .008            # 다리가 붙은 곳
    film, stress = [], []
    for i in range(int(seconds / dt)):
        # 1. 삼각형마다 얼마나 찌그러졌나
        d = np.stack([x[T[:, 1]] - x[T[:, 0]],
                      x[T[:, 2]] - x[T[:, 0]]], 2)
        F = d @ inv
        J = np.linalg.det(F)
        Fit = np.linalg.inv(F).transpose(0, 2, 1)
        # 2. 찌그러진 만큼 버티는 힘
        P = G * (F - Fit)
        P += (lam * np.log(J))[:, None, None] * Fit
        H = -(area * wide)[:, None, None] * (
            P @ inv.transpose(0, 2, 1))
        f = np.zeros_like(x)
        np.add.at(f, T[:, 1], H[:, :, 0])
        np.add.at(f, T[:, 2], H[:, :, 1])
        np.add.at(f, T[:, 0], -H.sum(2))
        # 3. 무게, 바닥, 움직이기
        now = load * min(1, i * dt / (.6 * seconds))
        f[top, 1] -= now * mass[top] / mass[top].sum()
        deep = np.minimum(x[:, 1], 0)
        f[:, 1] -= 3e5 * deep
        v += dt * f / mass[:, None]
        v *= 1 - 400 * dt
        v[x[:, 1] < 0, 0] *= .9
        x = x + dt * v
        if i % every == 0:
            s = P @ F.transpose(0, 2, 1) / J[:, None, None]
            film.append(x.copy())
            stress.append(np.sqrt(
                (s[:, 0, 0] - s[:, 1, 1]) ** 2
                + 4 * s[:, 0, 1] ** 2) / 2)
    return np.array(film), np.array(stress), T


if __name__ == '__main__':
    for name, E in (('말랑한 고무', 5e5), ('단단한 고무', 3e6)):
        film, s, T = squash(E, load=75)
        x = film[-1]
        touch = np.ptp(x[x[:, 1] < 2e-4, 0]) * 1000
        low = 44 - np.ptp(x[:, 1]) * 1000
        print(f'{name}: {low:.1f} mm 눌림, '
              f'땅에 닿은 폭 {touch:.1f} mm '
              f'(삼각형 {len(T)}개)')
