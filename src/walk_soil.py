"""꺼지는 바닥 위에서 채점해요.   실행: python src/walk_soil.py"""
from multiprocessing import Pool
from score import run_once, passed
from soil import Soil, load_soft, feel


def job(a):
    depth_mm, mu, dt, fresh, seed = a
    soil = Soil(k=75 / (depth_mm / 1000), mu=mu)    # 7.5 kg에 이만큼 꺼짐
    return run_once(load_soft(mu, dt), seed,
                    before=feel(soil, fresh))


def soil_exam(depth_mm, mu=0.6, dt=0.0025, fresh=True,
              n=100):
    with Pool() as pool:
        rs = pool.map(job, [(depth_mm, mu, dt, fresh, s)
                            for s in range(n)])
    return sum(passed(r) for r in rs)


if __name__ == '__main__':
    for name, dt in (('5 ms   ', .005),
                     ('2.5 ms ', .0025),
                     ('1.25 ms', .00125)):
        late = soil_exam(10, dt=dt, fresh=False, n=40)
        now = soil_exam(10, dt=dt, n=40)
        print(f'계산 간격 {name}: 한 박자 늦으면 {late} / 40, '
              f'제때면 {now} / 40', flush=True)
