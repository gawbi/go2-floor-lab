"""엔진을 안 고치고 '평균' 만들기: 우선순위로 섞은 값을 직접 적기
실행: PYTHONPATH=고친엔진폴더 python src/no_patch.py"""
import numpy as np
from walk import load, FEET
from score import run_once

FOOT, FLOOR = .2, .8


def walk(trick, seed):
    m = load()
    if trick:                     # 안 고친 엔진에서도 되는 길
        g = m.geom('floor')
        for f in map(m.geom, FEET):
            f.priority[0] = 1     # 섞지 말고 발의 값만 써라
            f.friction[0] = (FOOT + FLOOR) / 2
            if trick == '전부':    # 푹신함도 미리 섞어서 적기
                for k in ('friction', 'solref', 'solimp'):
                    a, b = getattr(f, k), getattr(g, k)
                    if k == 'friction':
                        a[1:] = (a[1:] + b[1:]) / 2
                    else:
                        a[:] = (a + b) / 2
    else:                         # 고친 엔진의 새 규칙
        m.opt.fricmix = 3
        m.geom_priority[:] = 0
        for f in FEET:
            m.geom(f).friction[0] = FOOT
        m.geom('floor').friction[0] = FLOOR
    r = run_once(m, seed)
    return r['dist'], r['height']


if __name__ == '__main__':
    new = np.array([walk('', s) for s in range(10)])
    for trick in ('마찰만', '전부'):
        old = np.array([walk(trick, s) for s in range(10)])
        print(f'{trick} 미리 섞어 적기: 새 규칙과의 차이 '
              f'{np.abs(new - old).max():.1e}')
