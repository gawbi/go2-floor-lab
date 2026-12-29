"""몇 초 동안 조용하면 죽었다고 볼까? 기다리는 시간만 바꿔보기
실행: python src/watchdog.py (1분쯤)"""
import numpy as np
from how_to_stop import fall, stand_sit

if __name__ == '__main__':
    rows = []
    for wait in (.02, .05, .1, .2, .3, .4, .6):
        r = np.array([fall(stand_sit, s, wait) for s in range(40)])
        rows.append((wait, (r[:, 1] > 60).sum(),
                     np.median(r[:, 0]), np.quantile(r[:, 0], .9)))
        print(f'{wait:4.2f}초 기다리기: 뒤집힘 {rows[-1][1]:2d}/40, '
              f'부딪힘 보통 {rows[-1][2]:4.0f} N, '
              f'심할 때 {rows[-1][3]:4.0f} N')
    np.savez('results/watchdog.npz', rows=np.array(rows))
