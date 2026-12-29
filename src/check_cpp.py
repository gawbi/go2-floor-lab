"""C++로 옮긴 흙이 파이썬 흙과 똑같은지, 얼마나 빠른지"""
import time
import numpy as np
from score import run_once, passed
from soil import Soil, load_soft, feel
import soil_cpp


def fast(soil):
    """soil.py의 feel과 같은 자리에 꽂는 함수"""
    def before(m, d):
        soil.apply(m._address, d._address)
    return before


def main(n=5):
    old, new, t_old, t_new = [], [], 0, 0
    for seed in range(n):
        m = load_soft(.6)
        t = time.process_time()
        old.append(run_once(m, seed,
                            before=feel(Soil(7500))))
        t_old += time.process_time() - t
        m = load_soft(.6)
        t = time.process_time()
        new.append(run_once(m, seed,
                            before=fast(soil_cpp.Soil(7500))))
        t_new += time.process_time() - t
    gap = max(abs(a['dist'] - b['dist'])
              for a, b in zip(old, new))
    print(f'걸은 거리의 차이: {gap:.1e}')
    print(f'파이썬 흙: 한 번에 {t_old / n:.2f}초')
    print(f'C++ 흙:    한 번에 {t_new / n:.2f}초')


if __name__ == '__main__':
    main()
