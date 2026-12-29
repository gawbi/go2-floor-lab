"""돌을 아무렇게나 뿌리면 몇 쌍이나 겹칠까? 겹치면 무슨 일이?
실행: python src/stone_overlap.py"""
import math
import numpy as np
import mujoco

SIDE, LO, HI = 4.0, .02, .07              # 4 m 네모, 반지름 2~7 cm


def expect(n):
    """기대되는 겹친 쌍 = 쌍의 수 x 한 쌍이 겹칠 확률"""
    pairs = n * (n - 1) / 2
    r2 = (LO + HI) ** 2 + (HI - LO) ** 2 / 6   # (r1+r2)² 의 평균
    return pairs * math.pi * r2 / SIDE ** 2


def throw(rng, n, careful):
    p, r = np.zeros((n, 2)), np.zeros(n)
    for i in range(n):
        while True:
            r[i] = rng.uniform(LO, HI)
            p[i] = rng.uniform(-SIDE / 2, SIDE / 2, 2)
            far = np.hypot(*(p[:i] - p[i]).T) > r[:i] + r[i]
            if not careful or far.all():
                break
    return p, r


def overlaps(p, r):
    d = np.hypot(*(p[:, None] - p[None]).transpose(2, 0, 1))
    return int(np.triu(d < r[:, None] + r[None], 1).sum())


def pop(p, r):
    """진짜 돌처럼 놓고 0.2초: 제일 빨리 튄 돌의 속도"""
    s = mujoco.MjSpec()
    s.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE,
                         size=[5, 5, .1])
    for (x, y), a in zip(p, r):
        b = s.worldbody.add_body(pos=[x, y, a])
        b.add_freejoint()
        b.add_geom(size=[a] * 3, density=2500)
    m = s.compile()
    d, top = mujoco.MjData(m), 0
    while d.time < .2:
        mujoco.mj_step(m, d)
        top = max(top, np.linalg.norm(
            d.qvel.reshape(-1, 6)[:, :3], axis=1).max())
    return top


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    for n in (20, 60, 200):
        c = [overlaps(*throw(rng, n, False)) for _ in range(300)]
        print(f'돌 {n:3d}개: 식 {expect(n):5.1f}쌍,  '
              f'세어보니 {np.mean(c):5.1f}쌍')
    for name, careful in (('아무렇게나', False), ('안 겹치게', True)):
        v = [pop(*throw(rng, 60, careful)) for _ in range(20)]
        print(f'{name}: 가만히 놓은 돌이 튀는 속도 '
              f'보통 {np.median(v):.2f}, 심하면 {max(v):.2f} m/s')
