"""같은 로봇, 같은 정책, 엔진만 둘: MuJoCo와 그래픽카드용 MuJoCo Warp
준비: uv pip install mujoco-warp
실행: python src/two_engines.py (처음엔 번역하느라 몇 분 걸려요)"""
import time
import numpy as np
import mujoco
import warp as wp
import mujoco_warp as mjw
from walk import load, observe, brain, Q0


class Pose:
    """배열 한 줄을 로봇의 상태처럼 보여주는 창문"""
    def __init__(self, q, v):
        self.qpos, self.qvel = q, v


def walk_c(m, steps):
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last, log = np.zeros(12), []
    for _ in range(steps):
        last = brain(observe(d, (.5, 0, 0), last))
        for _ in range(4):
            d.ctrl[:] = 50 * (Q0 + .25 * last - d.qpos[7:]) \
                - d.qvel[6:]
            mujoco.mj_step(m, d)
        log.append(d.qpos.copy())
    return np.array(log)


def walk_warp(m, steps):
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    mujoco.mj_forward(m, d)
    M, D = mjw.put_model(m), mjw.put_data(m, d)
    last, log = np.zeros(12), []
    for _ in range(steps):
        q, v = D.qpos.numpy()[0].copy(), D.qvel.numpy()[0].copy()
        last = brain(observe(Pose(q, v), (.5, 0, 0), last))
        for _ in range(4):
            q, v = D.qpos.numpy()[0], D.qvel.numpy()[0]
            u = 50 * (Q0 + .25 * last - q[7:]) - v[6:]
            D.ctrl.assign(u[None].astype('f4'))
            mjw.step(M, D)
        log.append(D.qpos.numpy()[0].copy())
    return np.array(log)


if __name__ == '__main__':
    wp.config.quiet = True
    m = load()
    t = time.time()
    a = walk_c(m, 250)
    print(f'MuJoCo:      5초 뒤 {a[-1, 0]:.3f} m, 높이 {a[-1, 2]:.3f} m '
          f'({time.time() - t:.1f}초)', flush=True)
    t = time.time()
    b = walk_warp(m, 250)
    print(f'MuJoCo Warp: 5초 뒤 {b[-1, 0]:.3f} m, 높이 {b[-1, 2]:.3f} m '
          f'({time.time() - t:.1f}초)', flush=True)
    gap = np.degrees(np.abs(a[:, 7:] - b[:, 7:]).max(1))
    for s in (.1, .5, 1, 2, 5):
        k = round(s * 50) - 1
        print(f'{s:3.1f}초: 관절 차이 {gap[k]:6.3f}도, '
              f'자리 차이 {1000 * np.linalg.norm(a[k, :2] - b[k, :2]):5.1f} mm')
    np.savez('results/two_engines.npz', a=a, b=b, gap=gap)
