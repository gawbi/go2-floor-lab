"""천 번에 한 번 넘어지는 로봇을 200번 만에 재기
로봇은 3편에서 잰 절벽(마찰 0.256)을 그대로 써요
실행: python src/rare_fall.py"""
import numpy as np

MID, STEEP = .256, 88                # 3편 cliff.py가 찾은 절벽
FARM, WIDE = .60, .11                # 우리 농장 바닥: 보통 0.6
AIM, NEAR = .27, .06                 # 골라 던질 곳: 절벽 근처


def bell(x, mid, wide):
    return np.exp(-.5 * ((x - mid) / wide) ** 2) / wide


def falls(rng, mu):
    """이 바닥에서 넘어졌나 (0 또는 1)"""
    return rng.random(len(mu)) > 1 / (1 + np.exp(-STEEP * (mu - MID)))


def just_try(rng, n):
    """농장 바닥을 있는 그대로 뽑아서 n번"""
    return falls(rng, rng.normal(FARM, WIDE, n)).mean()


def aim_try(rng, n):
    """절벽 근처를 자주 뽑고, 자주 뽑은 만큼 나누기"""
    mu = rng.normal(AIM, NEAR, n)
    weight = bell(mu, FARM, WIDE) / bell(mu, AIM, NEAR)
    return (falls(rng, mu) * weight).mean()


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    truth = 100 * just_try(rng, 20_000_000)
    print(f'진짜 넘어질 확률: {truth:.3f}% (2천만 번 굴려서)')
    out = []
    for name, f in (('그냥 200번', just_try), ('골라서 200번', aim_try)):
        e = np.array([100 * f(rng, 200) for _ in range(5000)])
        lo, hi = np.quantile(e, [.05, .95])
        out.append((e.mean(), lo, hi, (e == 0).mean()))
        print(f'{name}: 평균 {e.mean():.3f}%, 열에 아홉은 {lo:.3f}~{hi:.3f}%, '
              f'"한 번도 안 넘어짐"이 {100 * (e == 0).mean():.0f}%')
    v = [np.var([f(rng, 200) for _ in range(5000)])
         for f in (just_try, aim_try)]
    print(f'그냥 던져서 이만큼 정확하려면 {200 * v[0] / v[1]:,.0f}번')
    np.savez('results/rare_fall.npz', truth=truth, out=out,
             need=200 * v[0] / v[1])
