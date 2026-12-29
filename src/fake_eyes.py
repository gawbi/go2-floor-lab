"""가짜 그림만 보고 배운 눈이 진짜 같은 그림을 볼까?
Tobin 2017 논문의 실험을 작게 따라 해봤어요
준비: uv pip install jax optax
     gcc -O3 -shared -fPIC src/raster.c -o src/libraster.so -lm
실행: python src/fake_eyes.py   (한 시간쯤 걸려요)"""
import ctypes as C
import numpy as np
import jax
import jax.numpy as jnp
import optax
from draw_robot import camera

SIZE, FINE = 64, 128             # 크게 그려서 반으로 줄여요
LIB = C.CDLL('src/libraster.so')
EYE = camera(np.array([0, 0, .05]), 2.6, 90, -32, 32)
ALL = ('색', '빛', '방해꾼', '칙칙함', '그림자', '무늬')


def bucket(x, y):
    """양동이를 삼각형으로"""
    a = np.arange(24) * 2 * np.pi / 24
    ring = lambda r, z: np.stack([
        r * np.cos(a) + x, r * np.sin(a) + y,
        np.full(24, z)], 1)
    rows = [ring(.13, 0), ring(.1625, .28),
            ring(.1585, .28), ring(.126, .004)]
    out = []
    for p, q in zip(rows, rows[1:]):
        p2, q2 = np.roll(p, -1, 0), np.roll(q, -1, 0)
        out += [np.stack([p, p2, q2], 1),
                np.stack([p, q2, q], 1)]
    mid = np.tile([[x, y, .004]], (24, 1))
    out.append(np.stack([
        rows[3], np.roll(rows[3], -1, 0), mid], 1))
    return np.concatenate(out)


def lump(x, y, s, turn, rows, cols):
    """방해꾼: (4, 5)면 상자처럼, (6, 9)면 돌처럼"""
    u, v = np.meshgrid(np.linspace(0, np.pi, rows),
                       np.linspace(0, 2 * np.pi, cols),
                       indexing='ij')
    v = v + turn
    g = np.stack([np.sin(u) * np.cos(v) * s / 2 + x,
                  np.sin(u) * np.sin(v) * s / 2 + y,
                  (np.cos(u) + .8) * s * .35], -1)
    a, b, c, d = (g[:-1, :-1], g[1:, :-1],
                  g[1:, 1:], g[:-1, 1:])
    return np.concatenate([
        np.stack(t, -2).reshape(-1, 3, 3)
        for t in ((a, b, c), (a, c, d))])


def crate(x, y, s, turn):
    """방해꾼: 속이 빈 상자. 양동이와 제일 헷갈려요"""
    k = np.array([[-1, -1], [1, -1], [1, .8], [-1, .8]])
    c, d = np.cos(turn), np.sin(turn)
    k = k @ np.array([[c, d], [-d, c]]) * s / 2 + [x, y]
    low = np.c_[k, np.zeros(4)]
    top = np.c_[k, np.full(4, s * .5)]
    out = [[low[0], low[1], low[2]],
           [low[0], low[2], low[3]]]
    for i in range(4):
        j = (i + 1) % 4
        out += [[low[i], low[j], top[j]],
                [low[i], top[j], top[i]]]
    return np.array(out)


def cover(tri):
    """화면 칸마다 몇 번 삼각형이 보이는지 (없으면 -1)"""
    eye, right, up, front, wide = EYE
    n, p = FINE, tri.reshape(-1, 3) - eye
    far = p @ front
    pts = np.stack([
        (p @ right / (far * wide) + 1) * n / 2,
        (1 - p @ up / (far * wide)) * n / 2,
        far], 1).astype('f4')
    depth = np.full((n, n), 1e9, 'f4')
    who = np.full((n, n), -1, 'i4')
    a, b = np.zeros((2, n, n), 'f4')
    q = lambda z: z.ctypes.data_as(C.c_void_p)
    LIB.raster(q(pts), len(tri), n, n, q(depth),
               q(who), q(a), q(b))
    return who


def draw(things, floor, sun, shade=1., dim=.35, skin=1.):
    """물건들을 바닥 위에 그려요"""
    tri = np.concatenate([t for t, _ in things])
    col = np.concatenate([np.tile(c, (len(t), 1))
                          for t, c in things])
    img = floor.copy()
    if shade < 1:                # 해 반대쪽 바닥에 눕히기
        lie = tri - sun * (tri[..., 2:] / sun[2])
        img[cover(lie) >= 0] *= shade
    m = np.cross(tri[:, 1] - tri[:, 0],
                 tri[:, 2] - tri[:, 0])
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9
    light = dim + (1 - dim) * np.abs(m @ sun)
    who = cover(tri)
    on = who >= 0
    img[on] = (col * light[:, None])[who[on]]
    if np.ndim(skin):            # 물건 겉에도 얼룩을
        img[on] *= skin[on]
    return img.reshape(SIZE, 2, SIZE, 2, 3).mean((1, 3))


def spots(rng, most):
    """크고 작은 얼룩을 겹친 무늬"""
    out = np.zeros((FINE, FINE, 1))
    for cells in (4, 8, 16, 32, 64):
        k = FINE // cells
        s = rng.normal(0, rng.uniform(0, most),
                       (cells, cells, 1))
        s = s.repeat(k, 0).repeat(k, 1)
        for _ in range(rng.integers(0, 3)):   # 부드럽게
            s = (s + np.roll(s, k // 2, 0)
                 + np.roll(s, k // 2, 1)) / 3 * 1.3
        out += s
    return out


def photo(rng, shake):
    """그림 한 장과 정답. shake에 적힌 것만 흔들어요"""
    x, y = rng.uniform(-.55, .55), rng.uniform(-.5, .6)
    sun = np.array([-.45, -.5, .74])
    if '빛' in shake:
        sun = rng.normal(size=3)
        sun[2] = abs(sun[2]) + .5
        sun /= np.linalg.norm(sun)

    def paint(usual):
        if '색' not in shake:
            return np.array(usual)
        c = rng.uniform(0, 1, 3)
        if '칙칙함' in shake:     # 회색 쪽으로 바래게
            c = c.mean() + (c - c.mean()) * rng.uniform()
        return c
    floor = np.tile(paint([.75] * 3), (FINE, FINE, 1))
    if '색' in shake:
        floor += spots(rng, .1)
    things = [(bucket(x, y), paint([.6, .62, .64]))]
    for _ in range(rng.integers(0, 10)
                   if '방해꾼' in shake else 0):
        u, v = rng.uniform(-.8, .8, 2)
        if np.hypot(u - x, v - y) > .28:
            size, turn = rng.uniform(.04, .3), rng.uniform(0, 3)
            kind = rng.integers(3)
            t = crate(u, v, size, turn) if kind == 2 else \
                lump(u, v, size, turn, *((4, 5), (6, 9))[kind])
            things.append((t, paint([.5] * 3)))
    img = draw(things, floor, sun,
               rng.uniform(.2, .9) if '그림자' in shake else 1.,
               rng.uniform(.2, .9) if '빛' in shake else .35,
               1 + spots(rng, .15) if '무늬' in shake else 1.)
    if '빛' in shake:                       # 밝기, 잡음
        img = (img - .5) * rng.uniform(.4, 1.3) + \
            rng.uniform(.3, .7)
        img = img + rng.normal(
            0, rng.uniform(0, .04), img.shape)
    return img, (x, y)


def album(n, shake, seed):
    """그림 n장과 정답. 한 장씩 작은 숫자로 줄여서 담아요"""
    rng = np.random.default_rng(seed)
    X, Y = np.zeros((n, SIZE, SIZE, 3), 'u1'), np.zeros((n, 2), 'f4')
    for i in range(n):
        img, Y[i] = photo(rng, shake)
        X[i] = 255 * img.clip(0, 1)
    return X, Y


def new_net(key):
    """작은 눈: 무늬를 찾는 층 넷, 자리를 읽는 층 하나"""
    k = jax.random.split(key, 5)
    he = jax.nn.initializers.he_normal()
    return [he(k[0], (5, 5, 3, 24)),
            he(k[1], (3, 3, 24, 48)),
            he(k[2], (3, 3, 48, 48)),
            he(k[3], (3, 3, 48, 16)),
            he(k[4], (32, 2)) * .1, jnp.zeros(2)]


def look(w, x):
    x = x.astype('float32') / 255
    x = x - x.mean((1, 2), keepdims=True)
    x = x / (x.std((1, 2, 3), keepdims=True) + 1e-3)
    for k, jump in enumerate((2, 2, 1, 1)):
        x = jax.lax.conv_general_dilated(
            x, w[k], (jump, jump), 'SAME',
            dimension_numbers=('NHWC', 'HWIO', 'NHWC'))
        x = jax.nn.relu(x) if k < 3 else x
    # "여기 같아요" 지도 16장. 지도마다 가운데 자리를 읽어요
    b, n = x.shape[:2]
    p = jax.nn.softmax(x.reshape(b, n * n, 16), 1)
    g = jnp.linspace(-1, 1, n)
    u = jnp.einsum('bic,i->bc', p, jnp.tile(g, n))
    v = jnp.einsum('bic,i->bc', p, jnp.repeat(g, n))
    return jnp.concatenate([u, v], 1) @ w[4] + w[5]


def teach(X, Y, steps=8000, seed=0):
    opt = optax.adam(optax.cosine_decay_schedule(
        1e-3, steps))
    w = new_net(jax.random.PRNGKey(seed))
    s = opt.init(w)

    @jax.jit
    def step(w, s, x, y):
        loss = lambda w: jnp.mean(
            (look(w, x) - y) ** 2)
        g = jax.grad(loss)(w)
        u, s = opt.update(g, s)
        return optax.apply_updates(w, u), s
    rng = np.random.default_rng(seed)
    for _ in range(steps):
        i = rng.integers(0, len(X), 48)
        w, s = step(w, s, X[i], Y[i])
    return w


if __name__ == '__main__':
    z = np.load('data/soil_photos.npz')
    real = z['image'].reshape(
        -1, 64, 2, 64, 2, 3).mean((2, 4)).astype('u1')
    place, keep = z['place'], {}
    for k, (name, shake) in enumerate((
            ('안 흔듦', ()),
            ('색, 빛, 방해꾼', ALL[:3]),
            ('+ 칙칙함, 그림자', ALL[:5]))):
        X, Y = album(20000, shake, 1)
        w = teach(X, Y)
        x, y = album(300, shake, 2)
        cm = lambda a, b: 100 * np.linalg.norm(
            np.array(look(w, a)) - b, axis=1)
        own, far = cm(x, y), cm(real, place)
        print(f'{name}: 연습 그림 {own.mean():.1f} cm, '
              f'처음 보는 흙바닥 {far.mean():.1f} cm 빗나감',
              flush=True)
        keep[f'guess{k}'] = np.array(look(w, real))
        keep[f'show{k}'], keep[f'cm{k}'] = X[:16], far
        np.savez('results/fake_eyes.npz', real=real,
                 place=place, **keep)
        np.savez('results/eyes_net.npz', **{
            f'w{i}': np.array(v) for i, v in enumerate(w)})
