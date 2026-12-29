"""돌 3,000개 뿌리기. 한 번에 하면 창이 얼고, 나눠 하면 안 언다
실행: python src/no_freeze.py"""
import random
import time
from pxr import Gf, Usd, UsdGeom

BUDGET = 1 / 60                       # 창은 1초에 60번 그려야 한다


def stones(stage, count):
    """하나 만들 때마다 잠깐 쉬어도 되는 일감 (yield)"""
    rng = random.Random(0)
    for i in range(count):
        s = UsdGeom.Sphere.Define(stage, f'/World/S{i}')
        s.CreateRadiusAttr(rng.uniform(.02, .07))
        s.AddTranslateOp().Set(Gf.Vec3d(
            rng.uniform(-2, 2), rng.uniform(-2, 2), 0))
        yield i


def frames(work, limit):
    """한 장 그릴 때마다 limit초만 일하기. 장마다 걸린 시간"""
    out, done = [], False
    while not done:
        t = time.perf_counter()
        while not done and time.perf_counter() - t < limit:
            done = next(work, None) is None
        out.append(time.perf_counter() - t)
    return out


if __name__ == '__main__':
    for name, limit in (('한 번에', 99), ('나눠서', .008)):
        stage = Usd.Stage.CreateInMemory()
        f = frames(stones(stage, 3000), limit)
        print(f'{name}: 화면 {len(f):3d}장에 나눠서, '
              f'제일 오래 언 시간 {1000 * max(f):6.1f} ms '
              f'(놓친 화면 {int(max(f) / BUDGET):3d}장), '
              f'전부 {sum(f):.2f}초')
