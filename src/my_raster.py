"""직접 만든 그림 그리는 기계: 점 -> 삼각형 -> 화소 -> 빛.
실행: python src/my_raster.py"""
import numpy as np


def ball(center, r, n=16):
    """공을 삼각형으로"""
    u = np.linspace(0, np.pi, n + 1)
    v = np.linspace(0, 2 * np.pi, 2 * n + 1)
    P = np.array([[[np.sin(a) * np.cos(b),
                    np.sin(a) * np.sin(b), np.cos(a)]
                   for b in v] for a in u]) * r + center
    A, B, C, D = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]
    return np.concatenate([
        np.stack([A, B, C], 2).reshape(-1, 3, 3),
        np.stack([A, C, D], 2).reshape(-1, 3, 3)])


def draw(tris, colors, size=240, f=300, depth_test=True):
    """카메라는 원점에서 z 쪽을 봐요"""
    img = np.zeros((size, size, 3)) + 0.93
    far = np.full((size, size), np.inf)     # 화소마다 거리
    light = np.array([-0.5, -0.7, -0.6])
    light /= np.linalg.norm(light)
    for T, color in zip(tris, colors):
        # 1. 점을 화면으로: 거리로 나누기
        x = f * T[:, 0] / T[:, 2] + size / 2
        y = f * T[:, 1] / T[:, 2] + size / 2
        # 2. 삼각형이 덮는 네모 안의 화소만
        x0, x1 = int(max(x.min(), 0)), int(min(x.max() + 1, size))
        y0, y1 = int(max(y.min(), 0)), int(min(y.max() + 1, size))
        if x0 >= x1 or y0 >= y1:
            continue
        px, py = np.meshgrid(np.arange(x0, x1) + .5,
                             np.arange(y0, y1) + .5)
        side = lambda a, b: (x[b] - x[a]) * (py - y[a]) \
            - (y[b] - y[a]) * (px - x[a])
        w = np.stack([side(1, 2), side(2, 0), side(0, 1)])
        area = w.sum(0).flat[0]
        if abs(area) < 1e-9:
            continue
        w = w / area                        # 세 점에 가까운 정도
        inside = (w >= 0).all(0)
        # 3. 더 가까운 것만 남기기
        z = 1 / (w.T @ (1 / T[:, 2])).T
        spot = far[y0:y1, x0:x1]
        win = inside & (z < spot) if depth_test else inside
        spot[win] = z[win]
        # 4. 빛: 화살표 두 개의 내적
        n = np.cross(T[1] - T[0], T[2] - T[0])
        n /= np.linalg.norm(n) + 1e-12
        if n @ T[0] > 0:
            n = -n
        bright = 0.25 + 0.75 * max(0, n @ light)
        img[y0:y1, x0:x1][win] = bright * np.array(color)
    return np.clip(img, 0, 1) ** (1 / 2.2)  # 화면용 밝기


def scene():
    parts = [(ball((-.25, .1, 2.6), .45), (.75, .22, .12)),
             (ball((.3, .15, 2.2), .33), (.10, .35, .62)),
             (ball((.05, -.35, 2.0), .22), (.85, .62, .12))]
    tris = np.concatenate([p[0] for p in parts])
    cols = np.concatenate([np.tile(p[1], (len(p[0]), 1))
                           for p in parts])
    return tris, cols


if __name__ == '__main__':
    import time
    tris, cols = scene()
    t = time.perf_counter()
    good = draw(tris, cols)
    sec = time.perf_counter() - t
    bad = draw(tris, cols, depth_test=False)
    print(f'삼각형 {len(tris):,}개, 화소 {good.shape[0] ** 2:,}개, '
          f'{sec:.2f}초')
    print(f'깊이를 안 보면 틀리는 화소 '
          f'{100 * (np.abs(good - bad).max(2) > .02).mean():.0f}%')
    np.savez('results/my_raster.npz', good=good, bad=bad)
