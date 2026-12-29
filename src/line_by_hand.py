"""제일 잘 맞는 선을 손으로 구해요. fit_soil.py와 같은 답이 나와야 해요.
실행: python src/line_by_hand.py"""
import numpy as np
from fit_soil import force, depth

x = np.log(depth / 1000)       # 깊이에 로그
y = np.log(force)              # 힘에 로그
dx, dy = x - x.mean(), y - y.mean()

n = (dx * dy).sum() / (dx ** 2).sum()     # 기울기
k = np.exp(y.mean() - n * x.mean())       # 높이

for a, b, c, e in zip(x, y, dx, dy):
    print(f'x {a:6.3f}  y {b:5.3f}  '
          f'dx {c:+.3f}  dy {e:+.3f}  곱 {c * e:.3f}')
print(f'위 {(dx * dy).sum():.3f} / '
      f'아래 {(dx ** 2).sum():.3f} = n {n:.2f}')
print(f'k {k:.0f}')
