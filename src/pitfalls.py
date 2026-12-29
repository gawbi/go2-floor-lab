"""남의 정책을 내 시험장에 꽂을 때 빠지는 함정들
똑같은 정책인데 연결만 조금 틀리게 해봐요
실행: python src/pitfalls.py (5분쯤)"""
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import tilt, belly_touches

TRAPS = ['제대로 연결', '기본 자세를 안 뺌', '직전 출력을 안 줌',
         '동작을 두 배로 크게', '관절 속도를 1/20로 줄여 줌',
         '1초에 50번 대신 100번', '방향 숫자 순서를 바꿈',
         '속도를 세상 기준으로 줌']


def look(k, d, cmd, last):
    """k번째 함정이 있는 눈"""
    if k == 6:                          # wxyz를 xyzw로 착각
        q = d.qpos[3:7].copy()
        d.qpos[3:7] = np.roll(q, -1)
        o = observe(d, cmd, last)
        d.qpos[3:7] = q
        return o
    o = observe(d, cmd, last)
    if k == 1:
        o[12:24] += Q0
    if k == 2:
        o[36:48] = 0
    if k == 4:
        o[24:36] *= .05
    if k == 7:                          # 몸 기준으로 안 돌림
        o[0:3] = d.qvel[0:3]
    return o


def trial(a):
    """face도 쪽을 보고 10초 걷기"""
    k, face, seed = a
    rng = np.random.default_rng(seed)
    m = load(rng.uniform(.5, 1.))
    m.body('base').mass[0] += rng.uniform(-1, 3)
    d = mujoco.MjData(m)
    h = np.radians(face) / 2
    d.qpos[2], d.qpos[3], d.qpos[6] = .36, np.cos(h), np.sin(h)
    d.qpos[7:] = Q0 * rng.uniform(.9, 1.1, 12)
    last = np.zeros(12)
    size = .5 if k == 3 else .25
    each = 2 if k == 5 else 4
    way = np.array([np.cos(2 * h), np.sin(2 * h)])
    for i in range(2000 // each):
        last = brain(look(k, d, (.5, 0, 0), last))
        for _ in range(each):
            d.ctrl[:] = 50 * (Q0 + size * last - d.qpos[7:]) \
                - d.qvel[6:]
            mujoco.mj_step(m, d)
        if i % 5 == 0 and (belly_touches(m, d) or tilt(d) > 66):
            return False
    return bool(d.qpos[:2] @ way > .6 * .5 * 10)


if __name__ == '__main__':
    N, keep = 40, []
    with Pool(2) as p:
        for k, name in enumerate(TRAPS):
            r = [sum(p.map(trial, [(k, f, s) for s in range(N)], 4))
                 for f in (0, 90)]
            keep.append(r)
            print(f'{name}: 북쪽 {r[0]:2d}/{N}, 서쪽 {r[1]:2d}/{N}',
                  flush=True)
    np.savez('results/pitfalls.npz', ok=keep, name=TRAPS)
