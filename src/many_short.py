"""연습량은 똑같이. 몇 대가, 얼마나 길게 걷게 할까?
실행: python src/many_short.py (3분쯤)"""
import time
import numpy as np
import tiny_ppo as tp

TOTAL = 60 * 512 * 64          # 전부 합친 걸음 수는 똑같이

if __name__ == '__main__':
    plain = lambda g, k: np.ones(k)
    print('몇 대 x 몇 걸음   고친 횟수   걸린 시간   마지막 점수')
    for robots, steps in ((64, 512), (512, 64), (4096, 8)):
        tp.ROBOTS, tp.STEPS = robots, steps
        rounds = TOTAL // (robots * steps)
        t = time.time()
        end = []
        for seed in range(2):
            p, curve = tp.train(plain, seed=seed, rounds=rounds)
            end.append(curve[-max(3, rounds // 10):, 0].mean())
        print(f'{robots:5d} x {steps:4d}     {rounds:5d}번   '
              f'{(time.time() - t) / 2:6.0f}초     '
              f'{np.mean(end):+.2f}', flush=True)
