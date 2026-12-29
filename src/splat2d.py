"""흐릿한 물방울 여러 개로 사진 흉내 내기
3D 가우시안 스플래팅의 생각을 2D로 줄인 실험이에요
실행: python src/splat2d.py data/yard.png"""
import sys
import numpy as np
import jax
import jax.numpy as jnp
import optax
import imageio.v2 as imageio

SIZE = 128


def paint(w, at):
    """물방울을 전부 겹쳐 그린 그림"""
    d = at[:, None] - w['pos'][None]
    c, s = jnp.cos(w['turn']), jnp.sin(w['turn'])
    a = (d[..., 0] * c + d[..., 1] * s) \
        / jnp.exp(w['size'][:, 0])
    b = (d[..., 1] * c - d[..., 0] * s) \
        / jnp.exp(w['size'][:, 1])
    alpha = jnp.exp(-.5 * (a * a + b * b)) \
        * jax.nn.sigmoid(w['solid'])
    total = alpha.sum(1, keepdims=True) + .05
    return alpha @ jax.nn.sigmoid(w['color']) / total


def fit(img, count, steps=500, seed=0):
    """처음엔 아무 데나 뿌리고, 조금씩 고쳐가기"""
    rng = np.random.default_rng(seed)
    g = (np.arange(SIZE) + .5) / SIZE
    at = jnp.array(np.stack(np.meshgrid(
        g, g), -1).reshape(-1, 2), 'f4')
    goal = jnp.array(img.reshape(-1, 3), 'f4')
    w = dict(
        pos=jnp.array(rng.uniform(0, 1, (count, 2)), 'f4'),
        size=jnp.full((count, 2),
                      np.log(.6 / np.sqrt(count))),
        turn=jnp.array(rng.uniform(0, 3, count), 'f4'),
        solid=jnp.zeros(count),
        color=jnp.zeros((count, 3)))
    opt = optax.adam(dict(
        pos=2e-3, size=2e-2, turn=2e-2, solid=2e-2,
        color=4e-2)['size'])
    opt = optax.multi_transform(
        {k: optax.adam(v) for k, v in dict(
            pos=2e-3, size=2e-2, turn=3e-2,
            solid=3e-2, color=4e-2).items()},
        {k: k for k in w})
    s = opt.init(w)

    @jax.jit
    def step(w, s, i):
        loss = lambda w: jnp.abs(
            paint(w, at[i]) - goal[i]).mean()
        v, g = jax.value_and_grad(loss)(w)
        u, s = opt.update(g, s)
        return optax.apply_updates(w, u), s, v
    film, whole = [], jax.jit(lambda w: paint(w, at))
    for k in range(steps):
        if k in (0, 5, 15, 30, 60, 120, 250, steps - 1):
            film.append(np.array(whole(w)).reshape(
                SIZE, SIZE, 3))
        i = rng.integers(0, SIZE * SIZE, 3000)
        w, s, v = step(w, s, i)
    film.append(np.array(whole(w)).reshape(SIZE, SIZE, 3))
    miss = np.sqrt(np.mean((film[-1] - img) ** 2))
    return w, np.array(film), 20 * np.log10(1 / miss)


if __name__ == '__main__':
    img = imageio.imread(sys.argv[1])[..., :3]
    k = img.shape[0] // SIZE
    img = img[:SIZE * k, :SIZE * k].reshape(
        SIZE, k, SIZE, k, 3).mean((1, 3)) / 255
    keep = dict(photo=img)
    for n in (50, 300, 2000):
        w, film, score = fit(img, n)
        print(f'물방울 {n:5d}개: 닮은 정도 '
              f'{score:.1f} dB', flush=True)
        keep[f'film{n}'] = film
        keep.update({f'{a}{n}': np.array(b)
                     for a, b in w.items()})
    np.savez_compressed('results/splat2d.npz', **keep)
