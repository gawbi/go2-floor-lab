"""고친 엔진이 원래 되던 걸 망가뜨렸는지 보기
  1. 고치기 전 엔진으로:  python src/same_engine.py 저장
  2. 고친 엔진으로:       python src/same_engine.py 비교"""
import sys
import numpy as np
import mujoco
from walk import load
from score import run_once

FILE = 'results/before.npy'


def walk20():
    """기본 규칙으로 20번 걷고 결과 숫자를 모아요"""
    r = [run_once(load(), s) for s in range(20)]
    return np.array([[x['dist'], x['height']]
                     for x in r])


if __name__ == '__main__':
    now = walk20()
    print('엔진 위치:', mujoco.__file__)
    if sys.argv[1] == '저장':
        np.save(FILE, now)
        print('저장했어요')
    else:
        gap = np.abs(now - np.load(FILE)).max()
        print(f'가장 큰 차이: {gap:.1e}')
