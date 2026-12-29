"""가짜 그림 2만 장 + 진짜 쪽 그림 몇 장이면?
먼저: fake_eyes.py (배운 눈이 results/eyes_net.npz에 남아요)
실행: python src/few_photos.py (5분쯤)"""
import sys
import numpy as np
import jax
import jax.numpy as jnp
import optax
from fake_eyes import look, new_net


def polish(w, X, Y, steps=500, speed=3e-4, seed=0):
    """배운 눈을 새 그림 몇 장으로 살짝 다듬기"""
    opt = optax.adam(optax.cosine_decay_schedule(speed, steps))
    s, rng = opt.init(w), np.random.default_rng(seed)

    @jax.jit
    def step(w, s, x, y):
        g = jax.grad(lambda w: jnp.mean((look(w, x) - y) ** 2))(w)
        u, s = opt.update(g, s)
        return optax.apply_updates(w, u), s
    for _ in range(steps):
        i = rng.integers(0, len(X), 16)
        x = X[i].astype('f4') * rng.uniform(.8, 1.2, (16, 1, 1, 1))
        flip = rng.random(16) < .5               # 좌우로 뒤집어 늘리기
        x[flip] = x[flip][:, :, ::-1]
        y = Y[i] * np.where(flip[:, None], [-1, 1], [1, 1])
        w, s = step(w, s, x.clip(0, 255).astype('u1'), y.astype('f4'))
    return w


if __name__ == '__main__':
    z = np.load('data/soil_photos.npz')
    X = z['image'].reshape(
        -1, 64, 2, 64, 2, 3).mean((2, 4)).astype('u1')
    Y, test = z['place'].astype('f4'), slice(40, 80)
    q = np.load(sys.argv[1] if len(sys.argv) > 1
                else 'results/eyes_net.npz')
    know = [jnp.array(q[f'w{i}']) for i in range(6)]
    cm = lambda w: 100 * np.linalg.norm(
        np.array(look(w, X[test])) - Y[test], axis=1).mean()
    rows = [(0, cm(know), cm(new_net(jax.random.PRNGKey(1))))]
    print(f' 0장: 가짜로 먼저 배운 눈 {rows[0][1]:.1f} cm')
    for n in (5, 10, 20, 40):
        a, b = [], []
        for s in range(3):                       # 어떤 n장인지 바꿔가며
            i = np.random.default_rng(s).permutation(40)[:n]
            a.append(cm(polish(know, X[i], Y[i], seed=s)))
            b.append(cm(polish(new_net(jax.random.PRNGKey(s)), X[i], Y[i],
                               1500, 1e-3, s)))
        rows.append((n, np.mean(a), np.mean(b)))
        print(f'{n:2d}장: 가짜로 먼저 배운 눈 {rows[-1][1]:.1f} cm, '
              f'처음부터 배운 눈 {rows[-1][2]:.1f} cm', flush=True)
    if len(sys.argv) == 1:
        np.savez('results/few_photos.npz', rows=np.array(rows))
