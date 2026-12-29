"""흙의 힘을 네 가지 방법으로: 발이 아주 많을 때
실행: python src/gpu_soil.py"""
import time
import numpy as np
import warp as wp

wp.config.quiet = True
wp.init()
K = 7500.


def with_loop(depth, top):
    """1. 파이썬 반복문: 하나씩"""
    up = np.zeros(len(depth))
    for i in range(len(depth)):
        if depth[i] <= 0:
            top[i] = 0
            continue
        top[i] = max(top[i], depth[i])
        back = top[i] - depth[i]
        up[i] = max(K * top[i] - 4 * K * back, 0)
    return up


def with_numpy(depth, top):
    """2. NumPy: 배열을 통째로"""
    top[:] = np.where(depth > 0,
                      np.maximum(top, depth), 0)
    up = K * top - 4 * K * (top - depth)
    return np.where(depth > 0, np.maximum(up, 0), 0)


@wp.kernel
def soil(depth: wp.array(dtype=float),
         top: wp.array(dtype=float),
         up: wp.array(dtype=float)):
    """3. 커널: 발 하나가 할 일만 적기"""
    i = wp.tid()              # 나는 몇 번째 발?
    d = depth[i]
    if d <= 0.0:              # 땅 위에 있다
        top[i] = 0.0
        up[i] = 0.0
        return
    top[i] = wp.max(top[i], d)
    back = top[i] - d
    up[i] = wp.max(7500.0 * (top[i] - 4.0 * back), 0.0)


def with_warp(depth, top, device, times):
    d = wp.array(depth, dtype=float, device=device)
    t = wp.array(top, dtype=float, device=device)
    u = wp.zeros(len(depth), dtype=float, device=device)
    run = lambda: wp.launch(soil, dim=len(depth),
                            inputs=[d, t, u],
                            device=device)
    run()                     # 처음엔 번역하느라 느리다
    wp.synchronize()
    start = time.perf_counter()
    for _ in range(times):
        run()
    wp.synchronize()          # 끝날 때까지 기다리기
    took = (time.perf_counter() - start) / times
    return u.numpy(), took


def clock(f, depth, times):
    top = np.zeros(len(depth))
    f(depth, top)
    start = time.perf_counter()
    for _ in range(times):
        out = f(depth, top)
    return out, (time.perf_counter() - start) / times


if __name__ == '__main__':
    n = 4096 * 4              # 로봇 4,096대의 발
    rng = np.random.default_rng(0)
    depth = rng.uniform(-.02, .02, n)
    a, t1 = clock(with_loop, depth, 5)
    b, t2 = clock(with_numpy, depth, 200)
    dev = 'cuda:0' if wp.is_cuda_available() else 'cpu'
    c, t3 = with_warp(depth, np.zeros(n), dev, 500)
    print(f'발 {n:,}개, 한 번 계산하는 시간')
    print(f'반복문  {t1 * 1e3:8.3f} ms')
    print(f'NumPy   {t2 * 1e3:8.3f} ms')
    print(f'커널({dev}) {t3 * 1e3:.3f} ms')
    print(f'답의 차이 {abs(a - b).max():.1e}, '
          f'{abs(a - c).max():.1e}')
