"""몇 개부터 커널이 이길까? 뒤집히는 지점 찾기.
실행: python src/break_even.py"""
import time
import numpy as np
import warp as wp
from gpu_soil import with_loop, with_numpy, soil


def best(f, times=30):
    """여러 번 재서 제일 빠른 값 (방해받지 않은 시간)"""
    out = 1e9
    for _ in range(times):
        t = time.perf_counter()
        f()
        out = min(out, time.perf_counter() - t)
    return 1e6 * out


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    rows = []
    for n in (1, 4, 16, 64, 256, 4096, 65536):
        d = rng.uniform(-.02, .02, n)
        top = np.zeros(n)
        a = best(lambda: with_loop(d, top), 5 if n > 5000 else 30)
        b = best(lambda: with_numpy(d, top))
        D, T, U = (wp.array(q, dtype=float, device='cpu')
                   for q in (d, top, top))
        go = lambda: (wp.launch(soil, dim=n, inputs=[D, T, U],
                                device='cpu'), wp.synchronize())
        go()
        c = best(go)
        rows.append((n, a, b, c))
        names = ('반복문', 'NumPy', '커널')
        win = names[int(np.argmin([a, b, c]))]
        print(f'{n:6,}개: 반복문 {a:8.1f}, NumPy {b:6.1f}, '
              f'커널 {c:6.1f} µs  → {win}')
    np.savez('results/break_even.npz', t=np.array(rows))
