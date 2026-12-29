"""외운 답을 믿어도 될까? 신경망 여덟에게 물어보고 갈리는지 보기
먼저: sand_net.py       실행: python src/ask_eight.py"""
import warnings
import numpy as np
from sklearn.neural_network import MLPRegressor
from learned_sand import DEPTH
from sand_net import rows

warnings.filterwarnings('ignore')

if __name__ == '__main__':
    z, y = np.load('results/learned_sand.npz'), np.load('results/sand_far.npz')
    feet, F, far, G = z['feet'], z['F'], y['feet'], y['F']
    rng, ok = np.random.default_rng(3), DEPTH > .01
    hide = rng.permutation(36)[:8]               # 여덟 개는 숨기고
    rest = np.setdiff1d(np.arange(36), hide)
    nets = []
    for k in range(8):                           # 조금씩 다르게 배운 여덟
        some = rng.choice(rest, len(rest))
        nets.append(MLPRegressor(
            hidden_layer_sizes=(32, 32), activation='tanh',
            solver='lbfgs', alpha=1e-3, max_iter=3000,
            random_state=k).fit(rows(feet[some]),
                                F[some].ravel() / 1000))
    out = []
    for name, f, t in (('숨긴 발', feet[hide], F[hide]),
                       ('범위 밖', far, G)):
        A = np.array([1000 * n.predict(rows(f)).reshape(-1, len(DEPTH))
                      for n in nets])[:, :, ok]
        split = 100 * (A.std(0) / A.mean(0)).mean(1)
        miss = 100 * np.abs(A.mean(0) / t[:, ok] - 1).mean(1)
        out.append((split, miss))
        for p, s, e in zip(f, split, miss):
            print(f'{name} (굽음 {p[0]:+.1f}, 기울기 {p[1]:+3.0f}도): '
                  f'대답이 갈린 정도 {s:4.0f}%, 진짜 오차 {e:4.0f}%')
    np.savez('results/ask_eight.npz', split=np.r_[out[0][0], out[1][0]],
             miss=np.r_[out[0][1], out[1][1]])
