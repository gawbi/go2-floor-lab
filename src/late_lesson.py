"""늦음을 넣고 가르치면? 막대 세운 수레로 해보기
실행: python src/late_lesson.py (10분쯤)"""
import numpy as np
import jax
import jax.numpy as jnp
import tiny_ppo as tp

LONG = 6                                 # 기억할 명령의 수
Plain, plain_run = tp.Carts, tp.run


class LateCarts:
    """명령이 k걸음 늦게 도착하는 수레"""
    late, tell = (0, 0), False           # 늦음의 범위, 옛 명령 보여주기

    def __init__(self, n, mu, seed=0):
        self.car, self.n = Plain(n, mu, seed), n
        self.rng = np.random.default_rng(seed + 7)
        self.sent = np.zeros((n, LONG + 1))
        self.k = self.rng.integers(self.late[0], self.late[1] + 1, n)

    @property
    def s(self):
        more = self.sent[:, :LONG] if self.tell else \
            np.zeros((self.n, LONG))
        return np.c_[self.car.s, more]

    def reset(self, who):
        self.car.reset(who)
        self.sent[who] = 0
        self.k[who] = self.rng.integers(
            self.late[0], self.late[1] + 1, who.sum())

    def step(self, a):
        self.sent = np.c_[a, self.sent[:, :LONG]]
        now = self.sent[np.arange(self.n), self.k]
        return self.car.step(np.clip(now, -1.5, 1.5))


def net(key, out):
    k = jax.random.split(key, 3)
    size = [(4 + LONG, 64), (64, 64), (64, out)]
    return [(jax.random.normal(q, s) / s[0] ** .5
             * (0.1 if s[1] == out else 1.0), jnp.zeros(s[1]))
            for q, s in zip(k, size)]


def run(w, x):
    x = x * jnp.array([.5, .5, 5., 1.] + [1.] * LONG)
    for W, b in w[:-1]:
        x = jnp.tanh(x @ W + b)
    return x @ w[-1][0] + w[-1][1]


def exam(p, k, tell, n=200):
    """k걸음 늦을 때 10초 버틴 비율 (%)"""
    LateCarts.late, LateCarts.tell = (k, k), tell
    env = LateCarts(n, lambda g, c: np.ones(c), 99)
    alive = np.ones(n, bool)
    for _ in range(500):
        fell = env.step(np.array(act(p, env.s)[0]))[1]
        alive &= ~fell
        env.car.s[~alive] = 0
    return 100 * alive.mean()


if __name__ == '__main__':
    tp.Carts, tp.new_net, tp.run = LateCarts, net, run
    act = jax.jit(lambda p, s: (run(p['actor'], s)[:, 0],
                                run(p['critic'], s)[:, 0]))
    tp.act = act
    keep = []
    for name, late, tell in (('안 늦게 가르침', (0, 0), False),
                             ('0~5걸음 섞어서', (0, 5), False),
                             ('섞고, 옛 명령도 보여줌', (0, 5), True)):
        LateCarts.late, LateCarts.tell = late, tell
        p, _ = tp.train(lambda g, c: np.ones(c), rounds=150)
        keep.append([exam(p, k, tell) for k in range(7)])
        print(name, *(f'{v:4.0f}' for v in keep[-1]), flush=True)
    np.savez('results/late_lesson.npz', score=keep)
