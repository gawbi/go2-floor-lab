"""공 10만 개를 한꺼번에: GPU 시뮬레이션의 기본 모양.
실행: python src/many_balls.py"""
import time
import numpy as np
import warp as wp

wp.config.quiet = True
N, STEPS, DT = 100_000, 1000, 0.002


@wp.kernel
def fall(y: wp.array(dtype=float), v: wp.array(dtype=float),
         dt: float):
    i = wp.tid()                       # 나는 몇 번째 공?
    v[i] = v[i] - 9.81 * dt            # 힘으로 속도를
    y[i] = y[i] + v[i] * dt            # 속도로 자리를
    if y[i] < 0.0:                     # 바닥에 닿으면
        y[i] = 0.0
        v[i] = -0.5 * v[i]             # 절반만 튕기기


def go(device='cpu'):
    rng = np.random.default_rng(0)
    y = wp.array(rng.uniform(1, 3, N), dtype=float,
                 device=device)          # 1. 한 번 올리고
    v = wp.zeros(N, dtype=float, device=device)
    wp.launch(fall, dim=N, inputs=[y, v, 0.0], device=device)
    wp.synchronize()
    t = time.perf_counter()
    for _ in range(STEPS):             # 2. 안 내려오고 계속
        wp.launch(fall, dim=N, inputs=[y, v, DT],
                  device=device)
    wp.synchronize()
    sec = time.perf_counter() - t
    return y.numpy(), sec              # 3. 끝에 한 번만 받기


def one_by_one(n=2000):
    rng = np.random.default_rng(0)
    ys = rng.uniform(1, 3, N)[:n]
    t = time.perf_counter()
    out = []
    for y in ys:
        v = 0.0
        for _ in range(STEPS):
            v -= 9.81 * DT
            y += v * DT
            if y < 0:
                y, v = 0.0, -0.5 * v
        out.append(y)
    return np.array(out), (time.perf_counter() - t) / n * N


if __name__ == '__main__':
    a, ta = go('cuda:0' if wp.is_cuda_available() else 'cpu')
    b, tb = one_by_one()
    print(f'공 {N:,}개 x {STEPS:,}걸음 = {N * STEPS:,}번')
    print(f'커널 {ta:.2f}초, 반복문이면 약 {tb:.0f}초 '
          f'({tb / ta:.0f}배)')
    print(f'답의 차이 {np.abs(a[:len(b)] - b).max():.4f} m')
