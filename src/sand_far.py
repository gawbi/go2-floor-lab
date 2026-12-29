"""배운 적 없는 모양의 발도 눌러보기 (범위 밖 시험용 정답)
실행: python src/sand_far.py (5분쯤)"""
from multiprocessing import Pool
import numpy as np
from learned_sand import press

# (굽은 정도, 기울기). 배울 때는 -1~1, -25~25도였어요
FAR = np.array([[1., 45.], [-1., 45.], [-1.8, 0.], [1.8, 0.]])

if __name__ == '__main__':
    with Pool(2) as p:
        got = p.map(press, FAR, 1)
    np.savez('results/sand_far.npz', feet=FAR,
             F=np.array([g[0] for g in got]))
    print('끝')
