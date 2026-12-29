"""한 장씩 묻기 vs 묶어서 묻기.
실행: python src/ask_together.py"""
import time
import numpy as np
import jax
from toy_vla import init, looker, S


def best(f, times=20):
    out = 1e9
    for _ in range(times):
        t = time.perf_counter()
        f()
        out = min(out, time.perf_counter() - t)
    return 1e6 * out


if __name__ == '__main__':
    key = jax.random.PRNGKey(0)
    p = dict(eye=init(key, [3, 32, 32, 16]),
             ear=jax.random.normal(key, (8, 16)))
    ask = jax.jit(looker)
    for n in (1, 4, 16, 64, 256):
        img = np.zeros((n, S, S, 3), 'f4')
        word = np.zeros(n, int)
        go = lambda: ask(p, img, word).block_until_ready()
        go()
        t = best(go)
        print(f'{n:3d}장씩: {t:7.0f} µs, 한 장에 {t / n:6.1f} µs')
