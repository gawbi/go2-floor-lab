"""최근 0.5초의 관절만 보고 바닥과 짐 맞히기
RMA 논문의 생각을 작게 흉내 낸 실험이에요
실행: python src/feel_ground.py"""
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0


def walk_once(seed):
    """바닥과 짐을 몰래 바꾸고 6초 걷기"""
    rng = np.random.default_rng(seed)
    mu, kg = rng.uniform(.25, 1), rng.uniform(0, 6)
    m = load(mu)
    m.body('base').mass[0] += kg
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last, log = np.zeros(12), []
    speed = rng.uniform(.4, .8)
    for step in range(300):
        last = brain(observe(d, (speed, 0, 0), last))
        goal = Q0 + .25 * last
        for _ in range(4):
            q, w = d.qpos[7:], d.qvel[6:]
            d.ctrl[:] = 50 * (goal - q) - w
            mujoco.mj_step(m, d)
        # 진짜 로봇이 느낄 수 있는 것만
        log.append(np.concatenate([
            goal - d.qpos[7:], d.qvel[6:],
            d.qvel[3:6]]) + rng.normal(0, .01, 27))
    log = np.array(log)
    X = [np.concatenate([w.mean(0), w.std(0),
                         [speed]])
         for w in (log[t - 25:t]
                   for t in (150, 200, 250, 300))]
    return X, (mu, kg)


if __name__ == '__main__':
    from sklearn.ensemble import ExtraTreesRegressor
    with Pool(2) as p:
        R = p.map(walk_once, range(600), 10)
    cut = 480                      # 나머지는 시험용
    X = np.array([r[0] for r in R])
    Y = np.array([r[1] for r in R])
    f = ExtraTreesRegressor(300, random_state=0,
                            min_samples_leaf=2)
    f.fit(X[:cut].reshape(-1, X.shape[2]),
          Y[:cut].repeat(4, 0))
    guess = f.predict(X[cut:, -1])
    true = Y[cut:]
    for k, name, unit in ((0, '마찰', ''),
                          (1, '짐', ' kg')):
        miss = np.abs(guess[:, k] - true[:, k]).mean()
        blind = np.abs(true[:, k].mean()
                       - true[:, k]).mean()
        print(f'{name}: 평균 {miss:.2f}{unit} 빗나감 '
              f'(안 보고 찍으면 {blind:.2f}{unit})')
    np.savez('results/feel.npz', guess=guess,
             true=true)
