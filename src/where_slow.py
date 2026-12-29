"""어디가 느린지 파이썬에게 물어보기.
실행: python src/where_slow.py"""
import cProfile
import pstats
from walk_soil import job


def top(work, n=6):
    """제일 오래 걸린 함수 n개와 그 비율"""
    p = cProfile.Profile()
    p.runcall(work)
    s = pstats.Stats(p)
    rows = [(v[2], v[0], k[2]) for k, v in s.stats.items()]
    for sec, times, name in sorted(rows)[::-1][:n]:
        print(f'{100 * sec / s.total_tt:3.0f}%  {times:8,}번  '
              f'{name[-44:]}')


if __name__ == '__main__':
    # 10 mm 꺼지는 흙 위에서 한 번 걷기
    top(lambda: job((10, 0.6, 0.0025, True, 0)))
