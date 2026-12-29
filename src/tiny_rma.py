"""정답지를 줬다가 빼앗기: RMA 논문의 생각을 수레로 작게 따라 하기
실행: python src/tiny_rma.py (8분쯤)"""
import numpy as np
import jax
import jax.numpy as jnp
import optax
import tiny_ppo as tp

PAST = 15                              # 방금 전 0.3초
Plain, plain_run = tp.Carts, tp.run
MIX = lambda g, k: g.uniform(.05, 1., k)
hint = lambda mu: 4 * (np.asarray(mu) - .5)


class Told:
    """연습장은 그대로. 상태 옆에 마찰(정답지)만 붙여준다"""
    def __init__(self, n, mu, seed=0):
        self.car = Plain(n, mu, seed)
        self.reset, self.step = self.car.reset, self.car.step

    @property
    def s(self):
        return np.c_[self.car.s, hint(self.car.mu)]


def wide_net(key, out):
    """두뇌에 입력 칸을 하나 더 내기"""
    k = jax.random.split(key, 3)
    size = [(5, 64), (64, 64), (64, out)]
    return [(jax.random.normal(q, s) / s[0] ** .5
             * (0.1 if s[1] == out else 1.0), jnp.zeros(s[1]))
            for q, s in zip(k, size)]


def run(net, x):
    """입력이 넷이면 넷, 다섯이면 다섯 그대로"""
    x = x * jnp.array([.5, .5, 5., 1., 1.])[:x.shape[1]]
    for W, b in net[:-1]:
        x = jnp.tanh(x @ W + b)
    return x @ net[-1][0] + net[-1][1]


# 2단계: 방금 전의 움직임만 보고 마찰을 짐작하는 작은 두뇌
def guesser(key):
    k = jax.random.split(key, 3)
    size = [(PAST * 5, 64), (64, 64), (64, 1)]
    return [(jax.random.normal(q, s) / s[0] ** .5, jnp.zeros(s[1]))
            for q, s in zip(k, size)]


@jax.jit
def guess(net, past):
    x = past.reshape(len(past), -1)
    for W, b in net[:-1]:
        x = jax.nn.relu(x @ W + b)
    return (x @ net[-1][0] + net[-1][1])[:, 0]


miss = lambda net, past, h: ((guess(net, past) - h) ** 2).mean()
opt = optax.adam(1e-3)


@jax.jit
def fix(net, o, past, h):
    u, o = opt.update(jax.grad(miss)(net, past, h), o)
    return optax.apply_updates(net, u), o


def live(policy, mu, eyes, n=400, seconds=10, seed=9, noise=0.,
         power=1.0):
    """eyes: None이면 네 칸만, 'told'면 정답지, 아니면 짐작
    power: 모터가 실제로 내는 힘의 비율 (배터리가 닳은 척)"""
    pick = mu if callable(mu) else (lambda g, k: np.full(k, mu))
    car, rng = Plain(n, pick, seed), np.random.default_rng(seed)
    past = np.zeros((n, PAST, 5))
    alive, there = np.ones(n, bool), np.full(n, np.nan)
    X, H, G = [], [], []
    for t in range(round(seconds / .02)):
        if eyes is None:
            s = car.s
        else:
            h = hint(car.mu) if isinstance(eyes, str) \
                else np.array(guess(eyes, past))
            s = np.c_[car.s, np.clip(h, -2, 2)]
            G.append(np.where(alive, h / 4 + .5, np.nan))   # 서 있는 것만
        a = np.array(tp.act(policy, s)[0]) + rng.normal(0, noise, n)
        if t % 5 == 0:
            X.append(past[alive].copy())
            H.append(hint(car.mu)[alive])
        now = np.c_[car.s * [.5, .5, 5, 1], a]
        past = np.concatenate([past[:, 1:], now[:, None]], 1)
        fell = car.step(a * power)[1]
        alive &= ~fell
        car.s[~alive] = 0
        hit = (np.abs(car.s[:, 0]) < .1) & np.isnan(there) & alive
        there[hit] = t * .02
    return alive, there, np.concatenate(X), np.concatenate(H), G


if __name__ == '__main__':
    one, _ = tp.train(lambda g, k: np.ones(k))
    mixed, _ = tp.train(MIX)
    tp.Carts, tp.new_net, tp.run = Told, wide_net, run
    told, _ = tp.train(MIX)
    print('학습 끝', flush=True)

    net = guesser(jax.random.PRNGKey(1))
    o, rng = opt.init(net), np.random.default_rng(1)
    X, H = [], []
    for r in range(4):                 # 처음엔 정답지로, 그다음엔 짐작으로
        got = live(told, MIX, 'told' if r == 0 else net,
                   n=1500, seconds=6, seed=20 + r, noise=.2)
        X.append(got[2].astype('f4'))
        H.append(got[3].astype('f4'))
        x, h = np.concatenate(X), np.concatenate(H)
        for _ in range(3000):
            k = rng.integers(len(x), size=512)
            net, o = fix(net, o, x[k], h[k])
        print(f'짐작 {r}번째: 평균 '
              f'{np.abs(np.array(guess(net, x[:20000])) - h[:20000]).mean() / 4:.3f}'
              ' 빗나감', flush=True)

    MUS = (.05, .1, .15, .2, .3, .5, 1.)
    print('마찰             ', *(f'{m:5.2f}' for m in MUS))
    out = {}
    for name, p, eyes in (('한 바닥', one, None),
                          ('섞은 바닥', mixed, None),
                          ('정답지 본 로봇', told, 'told'),
                          ('짐작하는 로봇', told, net)):
        R = [live(p, m, eyes) for m in MUS]
        ok = [100 * r[0].mean() for r in R]
        t = [np.nanmedian(r[1]) for r in R]
        out[name] = np.array([ok, t])
        print(f'{name:12s} 버팀', *(f'{v:5.0f}' for v in ok))
        print(f'{"":12s} 도착', *(f'{v:5.1f}' for v in t), flush=True)
    G = {m: np.nanmean(live(told, m, net)[4], 1) for m in (.1, .3, 1.)}
    for power in (1., .6, .4):         # 한 번도 안 가르쳐준 일
        r = live(told, .5, net, power=power)
        print(f'마찰 0.5, 모터 힘 {100 * power:.0f}%: 버팀 '
              f'{100 * r[0].mean():.0f}, 짐작한 마찰 '
              f'{np.nanmean(np.array(r[4])[50:200]):.2f}', flush=True)
        r = live(told, .5, 'told', power=power)
        print(f'          정답지를 본 로봇: 버팀 {100 * r[0].mean():.0f}')
    np.savez('results/tiny_rma.npz', mus=np.array(MUS),
             **{f'g{m:g}': g for m, g in G.items()},
             **{f't{i}': v for i, v in enumerate(out.values())})
