"""숫자 칸이 모자라면: 멀리 있는 로봇이 떠는 이유.
실행: python src/short_number.py"""
import numpy as np

if __name__ == '__main__':
    for x in (1, 100, 1000, 10_000, 100_000):
        gap = np.spacing(np.float32(x))
        print(f'원점에서 {x:7,} m: 구별하는 제일 작은 걸음 '
              f'{1000 * gap:8.4f} mm')
    x = np.float32(10_000)
    for _ in range(1000):
        x += np.float32(0.0004)         # 0.4 mm씩 천 번
    print(f'0.4 mm씩 천 번 걸었는데 간 거리: {x - 10_000:.3f} m')
    y = np.float32(0)
    for _ in range(1000):
        y += np.float32(0.0004)
    print(f'원점 근처에서 똑같이 걸으면:       {y:.3f} m')
