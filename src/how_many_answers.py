"""정답지는 몇 장이면 될까? 배울 발의 수를 늘려가며
먼저: learned_sand.py      실행: python src/how_many_answers.py"""
import warnings
import numpy as np
from sklearn.neural_network import MLPRegressor
from learned_sand import DEPTH
from sand_net import rows, miss

warnings.filterwarnings('ignore')

if __name__ == '__main__':
    z = np.load('results/learned_sand.npz')
    feet, F, out = z['feet'], z['F'], []
    for n in (4, 8, 16, 28):
        e = []
        for s in range(6):                      # 여섯 번 섞어서 평균
            p = np.random.default_rng(s).permutation(36)
            hide, learn = p[:8], p[8:8 + n]
            net = MLPRegressor(
                hidden_layer_sizes=(32, 32), activation='tanh',
                solver='lbfgs', alpha=1e-3, max_iter=2000,
                random_state=s).fit(rows(feet[learn]),
                                    F[learn].ravel() / 1000)
            g = 1000 * net.predict(rows(feet[hide]))
            e.append(miss(g.reshape(-1, len(DEPTH)), F[hide]).mean())
        out.append((n, np.mean(e), np.max(e)))
        print(f'정답 {n:2d}장: 평균 {out[-1][1]:4.1f}% 틀림, 운 나쁘면 '
              f'{out[-1][2]:4.1f}%  (만드는 데 {n * 40 / 60:.0f}분)',
              flush=True)
    np.savez('results/how_many_answers.npz', rows=np.array(out))
