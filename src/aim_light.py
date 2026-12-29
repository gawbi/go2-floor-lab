"""주사위를 아무 데나 던지기 vs 해 쪽으로 골라 던지기
실행: python src/aim_light.py (1분쯤)"""
import numpy as np

SIZE = 192
BALLS = np.array([[-.75, .1, .45, .45], [.35, -.35, .3, .3],
                  [.7, .6, .55, .55]])          # x, y, z, 반지름
PAINT = np.array([[.75, .3, .25], [.3, .45, .7], [.8, .75, .6]])
SUN = np.array([-.5, -.45, .75])
SUN /= np.linalg.norm(SUN)
NARROW = np.cos(np.radians(4))                  # 해의 크기
SUN_L, SKY = 150., np.array([.45, .6, .8])


def hit(o, d):
    """광선이 처음 만나는 공 (거리, 번호). 없으면 -1"""
    best, who = np.full(o.shape[:-1], 1e9), np.full(o.shape[:-1], -1)
    for k, (x, y, z, r) in enumerate(BALLS):
        p = o - np.array([x, y, z])
        b = (p * d).sum(-1)
        q = b * b - (p * p).sum(-1) + r * r
        t = -b - np.sqrt(np.maximum(q, 0))
        ok = (q > 0) & (t > 1e-3) & (t < best)
        best, who = np.where(ok, t, best), np.where(ok, k, who)
    return best, who


def scene():
    """화소마다: 만난 자리, 겉면 방향, 색"""
    g = (np.arange(SIZE) + .5) / SIZE * 2 - 1
    u, v = np.meshgrid(g, -g)
    eye, to = np.array([0, -3.1, 1.75]), np.array([0, .1, .3])
    f = (to - eye) / np.linalg.norm(to - eye)
    r = np.cross(f, [0, 0, 1])
    r /= np.linalg.norm(r)
    d = f + .42 * (u[..., None] * r + v[..., None] * np.cross(r, f))
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    o = np.broadcast_to(eye, d.shape)
    t, k = hit(o, d)
    ground = (k < 0) & (d[..., 2] < 0)
    t = np.where(ground, -o[..., 2] / np.where(ground, d[..., 2], -1), t)
    p = o + t[..., None] * d
    n = np.where(ground[..., None], [0, 0, 1.],
                 (p - BALLS[k, :3]) / BALLS[k, 3:])
    tile = ((np.floor(p[..., 0] * 2) + np.floor(p[..., 1] * 2)) % 2)
    col = np.where(ground[..., None],
                   .42 + .14 * tile[..., None], PAINT[k])
    return p, n, col, ground | (k >= 0)


def spread(rng, axis, shape, low):
    """axis 둘레로, 각도의 코사인이 low~1인 곳에 고르게"""
    z = rng.uniform(low, 1, shape)
    a, s = rng.uniform(0, 2 * np.pi, shape), np.sqrt(1 - z * z)
    h = np.where(np.abs(axis[..., 2:]) < .9, [0, 0, 1.], [1., 0, 0])
    x = np.cross(axis, h)
    x /= np.linalg.norm(x, axis=-1, keepdims=True)
    y = np.cross(axis, x)
    return (s * np.cos(a))[..., None] * x + (s * np.sin(a))[..., None] * y \
        + z[..., None] * axis


def light(way, N, seed=0):
    p, n, col, ok = scene()
    rng, total = np.random.default_rng(seed), 0.
    o = p + 1e-3 * n
    cone = 1 - NARROW                           # 해가 차지하는 넓이 / 2π
    for _ in range(N):
        d = spread(rng, n, p.shape[:2], 0.)     # 하늘: 아무 데나
        free = hit(o, d)[1] < 0
        cos = (n * d).sum(-1).clip(0)
        L = SKY * free[..., None]
        if way == '아무 데나':                  # 해가 걸리면 운 좋은 것
            L = L + (SUN_L * free * (d @ SUN > NARROW))[..., None]
        total = total + 2 * L * cos[..., None]
        if way == '골라서':                     # 해 쪽으로 하나 더
            axis = np.broadcast_to(SUN, p.shape)
            d = spread(rng, axis, p.shape[:2], NARROW)
            free = hit(o, d)[1] < 0
            cos = (n * d).sum(-1).clip(0)
            total = total + 2 * cone * (SUN_L * free * cos)[..., None]
    img = col * total / N
    return np.where(ok[..., None], img, SKY)


if __name__ == '__main__':
    truth, keep, rows = light('골라서', 1500, 9), {}, []
    for N in (4, 16, 64, 256):
        e = []
        for way in ('아무 데나', '골라서'):
            img = light(way, N, N)
            e.append(np.sqrt(((img - truth) ** 2).mean()))
            keep[f'{"a" if way[0] == "아" else "b"}{N}'] = \
                (img.clip(0, 1) ** (1 / 2.2)).astype('f4')
        rows.append((N, *e))
        print(f'광선 {N:3d}개: 아무 데나 {e[0]:.3f}, 골라서 {e[1]:.3f} '
              f'({e[0] / e[1]:.0f}배 차이)', flush=True)
    keep['truth'] = (truth.clip(0, 1) ** (1 / 2.2)).astype('f4')
    np.savez_compressed('results/aim_light.npz', rows=np.array(rows), **keep)
