"""로봇을 몇 대씩 묶으면 좋을까? 걸음 하나의 시간을 재보기
실행: python src/batch_speed.py (two_engines.py 다음에)"""
import time
import numpy as np
import mujoco
import warp as wp
import mujoco_warp as mjw
from walk import load, Q0

if __name__ == '__main__':
    m = load()
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .33, Q0
    d.ctrl[:] = 0
    mujoco.mj_forward(m, d)
    M, rows = mjw.put_model(m), []
    for n in (1, 4, 16, 64, 256, 1024):
        D = mjw.put_data(m, d, nworld=n)
        for _ in range(3):
            mjw.step(M, D)               # 몸풀기
        wp.synchronize()
        k = max(3, 200 // n)
        t = time.perf_counter()
        for _ in range(k):
            mjw.step(M, D)
        wp.synchronize()
        t = 1000 * (time.perf_counter() - t) / k
        rows.append((n, t))
        print(f'{n:5d}대: 한 걸음 {t:8.2f} ms,  '
              f'한 대에 {1000 * t / n:7.1f} µs', flush=True)
    n, t = np.array(rows).T
    t1, t0 = np.polyfit(n, t, 1, w=1 / t)
    print(f'한 걸음 = {t0:.2f} + {t1:.4f} x n  (ms)')
    np.savez('results/batch_speed.npz', rows=np.array(rows),
             t0=t0, t1=t1)
