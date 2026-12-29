"""빨리 밟을 때의 힘을 속도의 제곱으로 바꿔보기 (2023년 논문처럼)
실행: python src/fast_soil.py (3분쯤)"""
from multiprocessing import Pool
import numpy as np
from score import run_once, passed
from soil import Soil, load_soft, feel

RHO, AREA, C = 1600, .0015, 6.4        # 모래, 발 넓이, 잰 숫자


class FastSoil(Soil):
    """들어갈 때만, 속도의 제곱만큼 더 버티는 흙"""
    def push(self, i, bottom, v):
        F = super().push(i, bottom, v)
        if bottom < 0 and v[2] < 0:
            more = C * RHO * AREA * v[2] ** 2
            side = max(np.hypot(v[0], v[1]), self.slow)
            F += [-self.mu * more * v[0] / side,
                  -self.mu * more * v[1] / side, more]
        self.seen = max(getattr(self, 'seen', 0), self.deepest.max())
        return F


KINDS = {'속도 힘 없음': (Soil, 0), '5편: 속도에 비례': (Soil, 60),
         '논문처럼: 속도의 제곱': (FastSoil, 0)}


def job(a):
    name, mm, seed = a
    kind, c = KINDS[name]
    s = kind(k=75 / (mm / 1000), mu=.6, c=c)
    deep, push = [], s.push

    def watch(i, bottom, v):           # 디딜 때마다 제일 깊은 곳
        if bottom >= 0 and s.deepest[i] > 0:
            deep.append(s.deepest[i])
        return push(i, bottom, v)
    s.push = watch
    r = run_once(load_soft(.6, .0025), seed, before=feel(s))
    return passed(r), 1000 * np.median(deep)


if __name__ == '__main__':
    with Pool(2) as p:
        for mm in (10, 30):
            for name in KINDS:
                r = p.map(job, [(name, mm, s) for s in range(40)], 2)
                print(f'{mm} mm 흙, {name}: 통과 {sum(q[0] for q in r)}/40, '
                      f'발자국 깊이 {np.mean([q[1] for q in r]):.1f} mm',
                      flush=True)
