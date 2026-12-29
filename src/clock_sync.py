"""두 컴퓨터의 시계가 얼마나 어긋났는지, 편지만으로 알아내기.
실행: python src/clock_sync.py"""
import numpy as np

rng = np.random.default_rng(0)
GAP = 12.3                          # 숨긴 답: 로봇 시계가 12.3 ms 빠름


def road():
    """가는 데 걸린 시간: 보통 1 ms, 가끔 막힘"""
    return 1.0 + rng.exponential(0.5)


def letter(now):
    """편지 한 번 왕복: 시각 네 개"""
    t1 = now                        # 내가 보냄 (내 시계)
    t2 = now + road() + GAP         # 로봇이 받음 (로봇 시계)
    t3 = t2 + 0.2                   # 로봇이 답함
    t4 = t3 - GAP + road()          # 내가 받음 (내 시계)
    return t1, t2, t3, t4


if __name__ == '__main__':
    T = np.array([letter(10 * i) for i in range(100)])
    t1, t2, t3, t4 = T.T
    gap = ((t2 - t1) + (t3 - t4)) / 2
    trip = (t4 - t1) - (t3 - t2)
    best = gap[trip.argmin()]
    print(f'첫 편지로 계산:       {gap[0]:.2f} ms')
    print(f'제일 빨리 온 편지로: {best:.2f} ms')
    print(f'숨긴 답:              {GAP:.2f} ms')
    print(f'그냥 빼기(t2 - t1):   {(t2 - t1).mean():.2f} ms')
