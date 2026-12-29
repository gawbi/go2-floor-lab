"""엔진 둘이 같은 결론을 낼까? 미끄러운 정도를 바꿔가며
실행: python src/same_verdict.py (mujoco-warp가 필요해요)"""
import time
import numpy as np
import warp as wp
from two_engines import walk_c, walk_warp
from walk import load

if __name__ == '__main__':
    wp.config.quiet = True
    rows = []
    for mu in (.1, .15, .2, .3, .4, .6, .8):
        t = time.time()
        a = walk_c(load(mu), 250)
        t1 = time.time()
        b = walk_warp(load(mu), 250)
        t2 = time.time()
        rows.append((mu, a[-1, 0], b[-1, 0], a[-1, 2], b[-1, 2]))
        print(f'마찰 {mu:4.2f}: 원래 {a[-1, 0]:.2f} m (높이 {a[-1, 2]:.2f}), '
              f'워프 {b[-1, 0]:.2f} m (높이 {b[-1, 2]:.2f})   '
              f'[{t1 - t:.1f}초, {t2 - t1:.1f}초]', flush=True)
    np.savez('results/same_verdict.npz', rows=np.array(rows))
