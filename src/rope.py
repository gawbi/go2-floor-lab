"""큰 걸음 한 번에 여러 번 고치기 vs 작은 걸음 여러 번
Small Steps 논문의 실험을 밧줄로 따라 해봤어요
실행: python src/rope.py"""
import numpy as np
from numba import njit

LINKS, LENGTH = 40, 1.0


@njit(cache=True)
def swing(substeps, passes, frames, heavy):
    """화면 한 장(1/60초)을 substeps번에 나누고,
    매번 끈 길이를 passes번 고쳐요"""
    n, rest = LINKS + 1, LENGTH / LINKS
    x = np.zeros((n, 2))
    x[:, 0] = np.linspace(0, LENGTH, n)  # 옆으로 뻗기
    v = np.zeros((n, 2))
    w = np.full(n, 1.)             # 가벼운 정도
    w[0], w[-1] = 0, 1 / heavy     # 끝에 무거운 공
    h = 1 / 60 / substeps
    film = np.zeros((frames, n, 2))
    for f in range(frames):
        for _ in range(substeps):
            old = x.copy()
            v[1:, 1] -= 9.81 * h
            x += h * v
            x[0] = 0
            for _ in range(passes):
                for i in range(n - 1):
                    d = x[i + 1] - x[i]
                    far = np.sqrt(d[0]**2 + d[1]**2)
                    fix = (far - rest) / far \
                        / (w[i] + w[i + 1])
                    x[i] += w[i] * fix * d
                    x[i + 1] -= w[i + 1] * fix * d
            v = (x - old) / h
        film[f] = x
    return film


def stretch(film):
    """밧줄이 제 길이보다 얼마나 늘어났나 (%)"""
    d = np.diff(film, axis=1)
    long = np.sqrt((d ** 2).sum(2)).sum(1)
    return 100 * (long / LENGTH - 1)


if __name__ == '__main__':
    print('고치는 횟수는 모두 한 화면에 32번')
    keep = {}
    for sub, times in ((1, 32), (4, 8), (32, 1)):
        film = swing(sub, times, 240, 100.)
        s = stretch(film)
        keep[f's{sub}'] = film
        print(f'걸음 {sub:2d}번 x 고치기 {times:2d}번: '
              f'평균 {s.mean():5.1f}%, '
              f'제일 많이 {s.max():5.1f}% 늘어남')
    np.savez('results/rope.npz', **keep)
