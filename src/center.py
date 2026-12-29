"""무게중심: 진짜 모양, 통째로 감싼 모양, 조각마다 똑같이 나눈 모양
실행: python src/center.py"""
import numpy as np
import mujoco
from mesh_math import bucket, volume
from egg_test import shapes, add_bucket


def center(p, faces):
    """뾰족한 조각마다 가운데를 구해 부피만큼 섞기"""
    V, C = 0, np.zeros(3)
    for f in faces:
        for b, c in zip(f[1:-1], f[2:]):
            v = p[f[0]] @ np.cross(p[b], p[c]) / 6
            V += v
            C += v * (p[f[0]] + p[b] + p[c]) / 4
    return C / V


def engine(parts, by_volume=False):
    """엔진이 알아서 잡은 무게중심의 높이"""
    s = mujoco.MjSpec()
    b = add_bucket(s.worldbody, s, parts, 1.2)
    if by_volume:                # 조각의 부피만큼 무게 나누기
        for g in b.geoms:
            g.mass, g.density = float('nan'), 900
    return s.compile().body_ipos[1][2]


if __name__ == '__main__':
    parts = shapes('usd/bucket.usda')
    for name, z in (
            ('진짜 모양             ', center(*bucket())[2]),
            ('통째로 감싸면         ', engine([np.concatenate(parts)])),
            ('조각마다 똑같이 나누면', engine(parts)),
            ('조각의 부피대로 나누면', engine(parts, True))):
        print(f'{name} 바닥에서 {100 * z:4.1f} cm')
