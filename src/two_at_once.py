"""두 개를 한꺼번에 바꾸면 범인을 못 찾아요.
실행: python src/two_at_once.py"""
from multiprocessing import Pool
from walk import load
from score import run_once, passed


def job(a):
    mu, kg, seed = a
    m = load(mu)
    m.body('base').mass[0] += kg
    return passed(run_once(m, seed))


if __name__ == '__main__':
    with Pool() as pool:
        for mu in (0.40, 0.28):
            for kg in (0, 5):
                ok = pool.map(job, [(mu, kg, s)
                                    for s in range(100)])
                print(f'마찰 {mu:.2f}, 짐 +{kg} kg: '
                      f'{sum(ok)}점', flush=True)
