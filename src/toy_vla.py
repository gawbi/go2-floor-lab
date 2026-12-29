"""말 알아듣는 작은 로봇: 그림 + 말 -> 어디로 갈까.
외운 로봇과 이해한 로봇을 같은 시험장에 세워요.
실행: python src/toy_vla.py (3분쯤)"""
import numpy as np
import jax
import jax.numpy as jnp
import optax

S = 16                                   # 사진은 16 x 16
RGB = np.array([[.85, .15, .1], [.1, .3, .85],
                [.9, .75, .1], [.15, .6, .25]])
WORDS = ['빨간', '파란', '노란', '초록',
         '붉은', '푸른', '누런', '풀색']     # 뒤 넷은 같은 뜻


def scene(rng, n, words=4, light=(1, 1), spots=None):
    """책상 위 컵 세 개와 말 한마디. 답은 그 컵의 자리"""
    img = np.full((n, S, S, 3), .75, 'f4')
    word, goal = np.zeros(n, int), np.zeros((n, 2), 'f4')
    others = np.zeros((n, 2, 2), 'f4')
    for i in range(n):
        r = np.random.default_rng(spots[i]) if spots is not None \
            else rng
        while True:                      # 안 겹치게 놓기
            p = r.integers(1, S - 1, (3, 2))
            d = np.abs(p[:, None] - p[None]).max(2)
            if (d + 9 * np.eye(3)).min() > 3:
                break
        c = r.permutation(4)[:3]
        for q, k in zip(p, c):
            img[i, q[0] - 1:q[0] + 2, q[1] - 1:q[1] + 2] = RGB[k]
        t = r.integers(3)
        word[i] = c[t] + 4 * rng.integers(words // 4)
        goal[i], others[i] = p[t], np.delete(p, t, 0)
    img = img * rng.uniform(*light, (n, 1, 1, 1))
    img += rng.normal(0, .02, img.shape)
    return img.astype('f4'), word, goal, others


def init(key, sizes):
    k = jax.random.split(key, len(sizes))
    return [(jax.random.normal(q, (a, b)) / a ** .5, jnp.zeros(b))
            for q, a, b in zip(k, sizes[:-1], sizes[1:])]


def mlp(net, x):
    for W, b in net[:-1]:
        x = jax.nn.relu(x @ W + b)
    return x @ net[-1][0] + net[-1][1]


def memorizer(p, img, word):
    """사진을 통째로 외우는 로봇"""
    x = jnp.concatenate([img.reshape(len(img), -1),
                         jax.nn.one_hot(word, 8)], 1)
    return S / 2 + 4 * mlp(p['net'], x)


def looker(p, img, word):
    """칸마다 '이 말이랑 얼마나 맞아?'를 묻는 로봇"""
    f = mlp(p['eye'], img)                   # 칸마다 특징
    w = p['ear'][word]                       # 말의 특징
    fit = jnp.einsum('nxyk,nk->nxy', f, w)
    heat = jax.nn.softmax(fit.reshape(len(img), -1))
    at = jnp.stack(jnp.meshgrid(jnp.arange(S), jnp.arange(S),
                                indexing='ij'), -1)
    return heat @ at.reshape(-1, 2).astype('f4')


def teach(model, p, data, steps=2500, seed=0):
    opt = optax.adam(1e-3)
    loss = lambda p, i, w, g: ((model(p, i, w) - g) ** 2).mean()

    @jax.jit
    def step(p, o, i, w, g):
        u, o = opt.update(jax.grad(loss)(p, i, w, g), o)
        return optax.apply_updates(p, u), o

    o, rng = opt.init(p), np.random.default_rng(seed)
    for _ in range(steps):
        k = rng.integers(len(data[0]), size=128)
        p, o = step(p, o, *(d[k] for d in data[:3]))
    return p


def exam(model, p, data, shake=0.0, seed=1):
    """성공 / 엉뚱한 컵 / 빗나감 (%)"""
    img, word, goal, others = data
    at = np.array(model(p, img, word))
    at += np.random.default_rng(seed).normal(0, shake, at.shape)
    near = lambda q: np.abs(at - q).max(-1) < 1.5
    ok = near(goal)
    wrong = (near(others[:, 0]) | near(others[:, 1])) & ~ok
    return [round(100 * float(v)) for v in
            (ok.mean(), wrong.mean(), (~ok & ~wrong).mean())]


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    key = jax.random.PRNGKey(0)
    few = scene(rng, 200)                    # 200장만 보기
    many = scene(rng, 20000, words=8, light=(.4, 1.2))
    a = teach(memorizer, dict(net=init(
        key, [S * S * 3 + 8, 256, 256, 2])), few)
    new = lambda: dict(eye=init(key, [3, 32, 32, 16]),
                       ear=jax.random.normal(key, (8, 16)))
    b = teach(looker, new(), scene(rng, 20000))  # 안 섞음
    c = teach(looker, new(), many)               # 섞음
    rng = np.random.default_rng(99)
    exams = {'연습한 그대로': few,
             '컵 자리 바꾸기': scene(rng, 500),
             '말 바꾸기': scene(rng, 500, words=8),
             '어둡게': scene(rng, 500, light=(.5, .6))}
    print(' ' * 17 + '외운 로봇         보고 찾는 로봇    '
          '섞어 배운 로봇')
    print(' ' * 17 + '성공 엉뚱 빗나감   ' * 3)
    for name, d in exams.items():
        print(name + ' ' * (16 - 2 * len(name)),
              *(' '.join(f'{v:4d}' for v in exam(m, p, d)) + '   '
                for m, p in ((memorizer, a), (looker, b),
                             (looker, c))))
    print('손이 떨리면      ', exam(looker, c,
                                exams['컵 자리 바꾸기'], 0.9))
    for name, p in (('안 섞음', b), ('섞음  ', c)):
        w = np.array(p['ear'])           # 말의 화살표
        w /= np.linalg.norm(w, axis=1, keepdims=True)
        print(name, f'빨간-붉은 {w[0] @ w[4]:+.2f}, '
              f'빨간-파란 {w[0] @ w[1]:+.2f}')
    np.savez('results/toy_vla.npz', img=few[0][:3],
             word=few[1][:3], goal=few[2][:3],
             dark=exams['어둡게'][0][:3])
