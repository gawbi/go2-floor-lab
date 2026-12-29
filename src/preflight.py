"""걷기 전에 하는 다섯 가지 검사.
실행: python src/preflight.py"""
import numpy as np
import mujoco
from walk import (load, observe, to_body, walk,
                  Q0, FEET, DOWN)

NAMES = [f'{leg}_{part}_joint' for leg in FEET
         for part in ('hip', 'thigh', 'calf')]


def preflight(m, observe):
    """틀린 것의 이름을 모아요. 비어 있으면 통과"""
    bad, zero = [], np.zeros(12)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    still = observe(d, (0.5, 0, 0), zero)
    # 1. 개수
    if len(still) != 48:
        bad.append('개수')
    # 2. 똑바로 서 있으면 중력은 (0, 0, -1)
    if not np.allclose(still[6:9], [0, 0, -1]):
        bad.append('중력 방향')
    # 3. 관절 하나씩 까딱: 그 자리만 변해야 해요
    for i, name in enumerate(NAMES):
        q = d.joint(name).qpos
        q += 0.1
        moved = observe(d, (0.5, 0, 0), zero) - still
        q -= 0.1
        if abs(moved[12 + i] - 0.1) > 1e-6:
            bad.append('관절 순서')
            break
    # 4. 왼쪽을 보고 세상의 앞으로 밀리면, 몸에겐 오른쪽
    half = np.sqrt(0.5)
    d.qpos[3:7] = [half, 0, 0, half]
    d.qvel[0] = 1.0
    turned = observe(d, (0.5, 0, 0), zero)
    if not np.allclose(turned[:3], [0, -1, 0],
                       atol=1e-6):
        bad.append('속도의 기준')
    # 5. 1초 걸어보기: 몸이 서 있나
    if not bad and walk(m, 1).qpos[2] < 0.25:
        bad.append('1초 걷기')
    return bad


# 일부러 고장 낸 네 가지
def flip(d, c, a):
    o = observe(d, c, a)
    o[6:9] *= -1               # 중력 부호 거꾸로
    return o


def world(d, c, a):
    o = observe(d, c, a)
    o[:3] = d.qvel[:3]         # 세상 기준 속도 그대로
    return o


def shuffle(d, c, a):
    o = observe(d, c, a)
    i = [3, 4, 5, 0, 1, 2, 9, 10, 11, 6, 7, 8]
    o[12:24] = o[12:24][i]     # 왼쪽과 오른쪽이 바뀜
    return o


def short(d, c, a):
    return observe(d, c, a)[:36]  # 직전 출력을 빼먹음


if __name__ == '__main__':
    m = load()
    for name, f in (('정상', observe),
                    ('중력 부호', flip),
                    ('세상 기준 속도', world),
                    ('좌우 바뀜', shuffle),
                    ('36개만', short)):
        bad = preflight(m, f)
        print(f'{name:9s}', '통과' if not bad
              else '걸림: ' + ', '.join(bad))
