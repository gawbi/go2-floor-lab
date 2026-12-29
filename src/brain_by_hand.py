"""정책을 곱하기와 더하기만으로 따라 해봐요.
준비: uv pip install onnx
실행: python src/brain_by_hand.py"""
import numpy as np
import onnx
from onnx import numpy_helper
from walk import POLICY, brain

net = onnx.load(POLICY)
box = {w.name: numpy_helper.to_array(w)
       for w in net.graph.initializer}
W = [v for v in box.values() if v.ndim == 2]
b = [v for v in box.values()
     if v.ndim == 1 and len(v) in (128, 12)]


def elu(x):
    """0보다 크면 그대로, 작으면 -1 근처로 눌러요"""
    return np.where(x > 0, x, np.exp(x) - 1)


def by_hand(obs):
    x = obs
    for k in range(3):
        x = elu(W[k] @ x + b[k])   # 층 하나
    return W[3] @ x + b[3]         # 마지막은 그대로


if __name__ == '__main__':
    for k in range(4):
        print(f'층 {k + 1}: 곱하는 표 {W[k].shape}, '
              f'더하는 줄 {b[k].shape}, '
              f'숫자 {W[k].size + b[k].size:,}개')
    print(f'모두 {sum(w.size for w in W + b):,}개')
    rng = np.random.default_rng(0)
    gap = max(np.abs(by_hand(o) - brain(o)).max()
              for o in rng.normal(size=(1000, 48)))
    print(f'진짜 정책과 제일 큰 차이: {gap:.1e}')
