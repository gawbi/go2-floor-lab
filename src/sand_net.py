"""눌러본 기록을 작은 신경망이 외우면, 처음 보는 발도 맞힐까?
먼저: learned_sand.py, sand_far.py
실행: python src/sand_net.py"""
import time
import warnings
import numpy as np
from sklearn.neural_network import MLPRegressor
from learned_sand import foot, DEPTH
from rft import add_up

warnings.filterwarnings('ignore')
z, y = np.load('results/learned_sand.npz'), np.load('results/sand_far.npz')
tab = dict(zip(z['deg'], z['a']))


def plates(feet):
    """조각 더하기의 답"""
    return np.array([[add_up(foot(*p), tab, d) for d in DEPTH]
                     for p in feet])


def rows(feet):
    """신경망이 볼 숫자 셋: 굽은 정도, 기울기, 깊이"""
    return np.array([(c, t / 25, d / .04)
                     for c, t in feet for d in DEPTH])


def learn(feet, goal, seed=0):
    """4개를 가르쳐서 평균. goal은 맞혀야 할 숫자"""
    nets = [MLPRegressor(hidden_layer_sizes=(32, 32),
                         activation='tanh', solver='lbfgs',
                         alpha=1e-3, max_iter=3000,
                         random_state=seed + k)
            .fit(rows(feet), goal.ravel()) for k in range(4)]
    return lambda f: np.mean([n.predict(rows(f)) for n in nets],
                             0).reshape(-1, len(DEPTH))


def miss(guess, F):
    """1 cm보다 깊은 곳에서 평균 몇 % 틀리나 (발마다)"""
    ok = DEPTH > .01
    return 100 * np.abs(guess / F - 1)[:, ok].mean(1)


if __name__ == '__main__':
    feet, F = z['feet'], z['F']
    P, N = plates(feet), len(feet)
    out = {k: np.zeros_like(F) for k in ('외움', '고침')}
    order = np.random.default_rng(1).permutation(N)
    for part in np.array_split(order, 9):      # 4개씩 숨기고
        rest = np.setdiff1d(order, part)
        out['외움'][part] = 1000 * learn(
            feet[rest], F[rest] / 1000)(feet[part])
        out['고침'][part] = P[part] * learn(
            feet[rest], F[rest] / P[rest])(feet[part])
    print(f'처음 보는 발 {N}개 (배울 때 숨긴 발)')
    print(f'  조각 더하기:        {miss(P, F).mean():5.1f}% 틀림')
    print(f'  외운 신경망:        {miss(out["외움"], F).mean():5.1f}%')
    print(f'  조각 + 고치는 신경망: {miss(out["고침"], F).mean():5.1f}%')

    a = learn(feet, F / 1000)
    b = learn(feet, F / P)
    far, G = y['feet'], y['F']
    Q = plates(far)
    for name, g in (('조각 더하기', Q), ('외운 신경망', 1000 * a(far)),
                    ('조각 + 고치기', Q * b(far))):
        print(f'범위 밖 {name}: ' + ', '.join(
            f'{v:.0f}%' for v in miss(g, G)))
    t = time.perf_counter()
    a(np.tile(feet[:1], (1000, 1)))
    t = (time.perf_counter() - t) / 1000 / len(DEPTH)
    print(f'대답 하나에 {1e6 * t:.1f} µs, 정답 하나 만드는 데 '
          f'{z["sec"].mean():.0f}초')
    np.savez('results/sand_net.npz', P=P, F=F, feet=feet, depth=DEPTH,
             net=out['외움'], fix=out['고침'], farP=Q, farF=G,
             farN=1000 * a(far), farX=Q * b(far), far=far)
