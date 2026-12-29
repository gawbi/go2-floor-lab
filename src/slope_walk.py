"""오르막에서는 절벽이 어디로 옮겨갈까?
예측: 평지 경계 + tan(경사)
실행: python src/slope_walk.py"""
import math
from multiprocessing import Pool
import numpy as np
import walk
from score import run_once, passed

N = 40


def job(a):
    deg, mu, seed = a
    m = walk.load(mu)
    r = math.radians(deg)      # 바닥 대신 중력을 기울여요
    pull = np.array([-math.sin(r), 0, -math.cos(r)])
    m.opt.gravity[:] = 9.81 * pull
    walk.DOWN[:] = pull        # 로봇도 기울기를 느끼게
    return passed(run_once(m, seed))


if __name__ == '__main__':
    MUS = (.20, .25, .30, .35, .40, .45, .50)
    with Pool() as pool:
        for deg in (0, 5, 8):
            line = []
            for mu in MUS:
                ok = pool.map(job, [(deg, mu, s)
                                    for s in range(N)])
                line.append(100 * sum(ok) // N)
            guess = 0.26 + math.tan(math.radians(deg))
            print(f'오르막 {deg}도  ', *(f'{v:4d}' for v in line),
                  f'  예측 경계 {guess:.2f}', flush=True)
