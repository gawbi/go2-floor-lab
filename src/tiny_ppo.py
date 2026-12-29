"""GPU 없이 하는 강화학습. 막대를 세운 채로 가운데까지 가기.
준비: uv pip install jax optax
실행: python src/tiny_ppo.py"""
import numpy as np
import jax
import jax.numpy as jnp
import optax

ROBOTS, STEPS, ROUNDS = 512, 64, 200
GAMMA, LAM, CLIP = 0.99, 0.95, 0.2
SLIDE = 0.6      # 미끄러지기 시작하면 잡는 힘이 60%로 줄어요


class Carts:
    """막대를 세운 수레들. 너무 세게 밀면 바퀴가 헛돌아요"""

    def __init__(self, n, mu, seed=0):
        self.rng = np.random.default_rng(seed)
        self.n, self.pick_mu = n, mu
        self.s = np.zeros((n, 4))      # 자리, 속도, 각도, 도는 속도
        self.mu, self.age = np.ones(n), np.zeros(n)
        self.reset(np.ones(n, bool))

    def reset(self, who):
        k = who.sum()
        self.s[who] = self.rng.uniform(-.05, .05, (k, 4))
        self.s[who, 0] = self.rng.uniform(-1.5, 1.5, k)
        self.mu[who] = self.pick_mu(self.rng, k)
        self.age[who] = 0

    def step(self, a, dt=0.02):
        x, v, th, w = self.s.T
        grip = self.mu * 1.1 * 9.81    # 마찰의 한계
        F = 20 * a
        F = np.where(np.abs(F) > grip, # 넘으면 헛돈다!
                     np.sign(F) * SLIDE * grip, F)
        s, c = np.sin(th), np.cos(th)
        t = (F + 0.05 * w ** 2 * s) / 1.1
        acc = (9.81 * s - c * t) / (
            0.5 * (4 / 3 - 0.1 * c ** 2 / 1.1))
        v += dt * (t - 0.05 * acc * c / 1.1)
        w += dt * acc
        x += dt * v
        th += dt * w
        self.age += 1
        fell = (np.abs(th) > 0.25) | (np.abs(x) > 2.4)
        r = 1 - np.abs(x) - 0.2 * (th / 0.25) ** 2 \
            - 2 * fell                 # 가운데로 빨리 가면 이득
        late = self.age >= 500         # 10초 버티면 끝
        return r, fell, late


def new_net(key, out):
    k = jax.random.split(key, 3)
    size = [(4, 64), (64, 64), (64, out)]
    return [(jax.random.normal(q, s) / s[0] ** .5
             * (0.1 if s[1] == out else 1.0),
             jnp.zeros(s[1])) for q, s in zip(k, size)]


def run(net, x):
    x = x * jnp.array([.5, .5, 5., 1.])
    for W, b in net[:-1]:
        x = jnp.tanh(x @ W + b)
    return x @ net[-1][0] + net[-1][1]


def logp(p, s, a):
    """이 행동이 나올 확률 (로그)"""
    mean, std = run(p['actor'], s)[:, 0], jnp.exp(p['std'])
    return -0.5 * ((a - mean) / std) ** 2 - p['std']


def loss(p, s, a, old, adv, goal):
    ratio = jnp.exp(logp(p, s, a) - old)
    safe = jnp.clip(ratio, 1 - CLIP, 1 + CLIP)
    actor = -jnp.minimum(ratio * adv, safe * adv).mean()
    critic = ((run(p['critic'], s)[:, 0] - goal) ** 2).mean()
    return actor + 0.5 * critic - 0.002 * p['std']


grad = jax.jit(jax.grad(loss))
act = jax.jit(lambda p, s: (run(p['actor'], s)[:, 0],
                            run(p['critic'], s)[:, 0]))
prob = jax.jit(logp)


def train(pick_mu, seed=0, rounds=ROUNDS, show=False,
          peek=None):
    k = jax.random.split(jax.random.PRNGKey(seed), 2)
    p = dict(actor=new_net(k[0], 1), critic=new_net(k[1], 1),
             std=jnp.array(-0.5))
    opt = optax.chain(optax.clip_by_global_norm(1.0),
                      optax.adam(1e-3))
    o, rng = opt.init(p), np.random.default_rng(seed)
    env, curve = Carts(ROBOTS, pick_mu, seed), []
    for r in range(rounds):
        S, A, R, V, D, E = [], [], [], [], [], []
        raw = 0.0
        for _ in range(STEPS):         # 1. 걸어보기
            s = env.s.copy()
            mean, v = map(np.array, act(p, s))
            a = mean + np.exp(float(p['std'])) \
                * rng.normal(size=ROBOTS)
            rew, fell, late = env.step(a)
            raw += rew.mean() / STEPS
            nv = np.array(act(p, env.s)[1])
            for box, q in zip((S, A, R, V, D, E),
                              (s, a, rew, v, fell, late)):
                box.append(q)
            R[-1] = R[-1] + GAMMA * nv * (late & ~fell)
            env.reset(fell | late)
        nxt = np.array(act(p, env.s)[1])
        adv, g = np.zeros((STEPS, ROBOTS)), 0
        for t in reversed(range(STEPS)):  # 2. 돌아보기
            go = 1.0 - (D[t] | E[t])
            delta = R[t] + GAMMA * nxt * go - V[t]
            g = delta + GAMMA * LAM * go * g
            adv[t], nxt = g, V[t]
        goal = (adv + np.array(V)).ravel()
        s, a = np.concatenate(S), np.concatenate(A)
        adv = (adv.ravel() - adv.mean()) / adv.std()
        old = np.array(prob(p, s, a))
        for _ in range(4):             # 3. 조금만 고치기
            for i in np.array_split(rng.permutation(len(a)), 4):
                u, o = opt.update(grad(p, s[i], a[i], old[i],
                                       adv[i], goal[i]), o)
                p = optax.apply_updates(p, u)
        curve.append((raw, 50 * np.mean(D)))
        if peek:
            peek(r, p)
        if show and r % 15 == 0:
            print(f'{r:3d}번째: 평균 점수 {raw:.2f}, '
                  f'1초에 넘어지는 횟수 {50 * np.mean(D):.2f}',
                  flush=True)
    return p, np.array(curve)


def test(p, mu, n=200):
    """10초 버틴 비율 (%)"""
    env = Carts(n, lambda g, k: np.full(k, mu), 99)
    alive = np.ones(n, bool)
    for _ in range(500):
        fell = env.step(np.array(act(p, env.s)[0]))[1]
        alive &= ~fell
        env.s[~alive] = 0
    return 100 * alive.mean()


if __name__ == '__main__':
    plans = {'한 바닥 (1.0)': lambda g, k: np.ones(k),
             '섞은 바닥 (0.05~1.0)':
                 lambda g, k: g.uniform(.05, 1., k)}
    MUS = (0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0)
    print('마찰            ', *(f'{m:5.2f}' for m in MUS))
    for name, plan in plans.items():
        p, _ = train(plan)
        print(name, *(f'{test(p, m):5.0f}' for m in MUS),
              flush=True)
