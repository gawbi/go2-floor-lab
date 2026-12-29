"""컴퓨터가 바빠질수록 줄은 얼마나 길어질까?
실행: python src/wait_line.py"""
import numpy as np


def line(busy, work=1.0, n=2_000_000, seed=0):
    """busy: 바쁜 정도(0~1), work: 한 번 일하는 시간(ms)"""
    rng = np.random.default_rng(seed)
    gap = rng.exponential(work / busy, n)   # 다음 손님까지
    job = rng.exponential(work, n)          # 일하는 시간
    wait, out = 0.0, np.empty(n)
    for i in range(n):
        out[i] = wait + job[i]              # 기다림 + 일
        wait = max(0.0, out[i] - gap[i])
    return out


if __name__ == '__main__':
    for busy in (0.5, 0.8, 0.9, 0.95):
        t = line(busy)
        print(f'바쁨 {busy:.0%}: 평균 {t.mean():5.1f} ms '
              f'(식 {1 / (1 - busy):5.1f}), '
              f'느린 1% {np.quantile(t, .99):5.1f} ms')
