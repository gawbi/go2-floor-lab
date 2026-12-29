"""점수표를 잘못 쓰면: 칭찬 없이 벌점만 주는 세상.
실행: python src/bad_reward.py"""
import numpy as np
import tiny_ppo as T

Good = T.Carts


class Grumpy(Good):
    """멀면 벌점, 기울면 벌점. 칭찬은 없음"""
    def step(self, a, dt=0.02):
        r, fell, late = super().step(a, dt)
        return r - 1 + 2 * fell, fell, late


def lifetime(p, n=200):
    """넘어질 때까지 버틴 시간 (초)"""
    env = Good(n, lambda g, k: np.ones(k), 99)
    t, alive = np.zeros(n), np.ones(n, bool)
    for _ in range(500):
        alive &= ~env.step(np.array(T.act(p, env.s)[0]))[1]
        env.s[~alive] = 0
        t += 0.02 * alive
    return t


if __name__ == '__main__':
    for name, world in (('칭찬 + 벌점', Good),
                        ('벌점만', Grumpy)):
        T.Carts = world
        p, _ = T.train(lambda g, k: np.ones(k), rounds=100)
        t = lifetime(p)
        print(f'{name}: 보통 {np.median(t):.2f}초 만에 끝, '
              f'10초 버틴 비율 {100 * (t > 9.9).mean():.0f}%',
              flush=True)
    t = lifetime(T.train(lambda g, k: np.ones(k), rounds=1)[0])
    print(f'(배우기 전: {np.median(t):.2f}초)')
