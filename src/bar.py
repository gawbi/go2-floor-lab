"""제일 작은 FEM: 고무줄 하나를 토막 내서 당겨보기.
실행: python src/bar.py"""
import numpy as np

E, RHO, L, A = 1e6, 1100.0, 0.1, 1e-4   # 고무, 10 cm, 1 cm²


def pull(force, n=10, dt=None, seconds=0.5):
    """왼쪽은 붙이고 오른쪽을 force(N)로 당기기"""
    h = L / n
    c = np.sqrt(E / RHO)               # 소식이 퍼지는 속도
    dt = dt or 0.5 * h / c
    x = np.linspace(0, L, n + 1)       # 지금 자리
    v = np.zeros(n + 1)
    m = np.full(n + 1, RHO * A * h)
    m[[0, -1]] /= 2
    for _ in range(int(seconds / dt)):
        strain = np.diff(x) / h - 1    # 얼마나 늘어났나
        t = E * strain * A             # 늘어난 만큼 당긴다
        f = np.zeros(n + 1)
        f[:-1] += t                    # 토막의 왼쪽 끝
        f[1:] -= t                     # 토막의 오른쪽 끝
        f[-1] += force
        v += dt * f / m
        v *= 1 - 60 * dt               # 출렁임 줄이기
        v[0] = 0                       # 왼쪽은 붙어 있다
        x += dt * v
        if not np.isfinite(x).all() or abs(x[-1]) > 10:
            return np.inf
    return x[-1] - L


if __name__ == '__main__':
    F = 10.0
    print(f'공식 F L / (E A) = {1000 * F * L / (E * A):.2f} mm')
    for n in (1, 5, 20):
        print(f'{n:2d}토막: {1000 * pull(F, n):.2f} mm')
    c, h = np.sqrt(E / RHO), L / 20
    print(f'소식의 속도 {c:.0f} m/s, '
          f'한 토막을 건너는 시간 {1e6 * h / c:.0f} µs')
    for k in (0.9, 1.1):
        d = 1000 * pull(F, 20, k * h / c)
        print(f'간격이 그 시간의 {k}배: '
              + (f'{d:.2f} mm' if np.isfinite(d) else '터짐'))
