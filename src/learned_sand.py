"""알갱이로 눌러본 답을 작은 신경망이 외우게 하기 (2026년 논문 따라 하기)
실행: python src/learned_sand.py (15분쯤. 기록은 results에 남아요)"""
import os
import sys
import time
from multiprocessing import Pool
import numpy as np
import rft

SAVE = 'results/learned_sand.npz'
DEPTH = np.linspace(.004, .04, 19)


def foot(curve, tilt):
    """curve -1은 오목, 0은 납작, 1은 볼록. tilt는 기울기(도)"""
    a = np.linspace(-1, 1, 33)
    line = np.stack([.025 * a, .02 * curve * (a * a - 1)], 1)
    r = np.radians(tilt)
    line = line @ np.array([[np.cos(r), np.sin(r)],
                            [-np.sin(r), np.cos(r)]])
    return line - [0, line[:, 1].min()]


def press(p):
    """알갱이로 한 번 눌러보기: 정답"""
    t = time.time()
    d, f = rft.push(foot(*p))
    return np.interp(DEPTH, d, f), time.time() - t


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    feet = np.c_[rng.uniform(-1, 1, 36), rng.uniform(-25, 25, 36)]
    if not os.path.exists(SAVE):
        with Pool(2) as pool:
            got = []
            for k, r in enumerate(pool.imap(press, feet)):
                got.append(r)
                print(k, f'{r[1]:.0f}초', flush=True)
        tab = rft.table()
        np.savez(SAVE, feet=feet, F=np.array([g[0] for g in got]),
                 sec=np.array([g[1] for g in got]),
                 deg=list(tab), a=list(tab.values()))
    print('기록 끝')
