"""중간에 점수판을 훔쳐보면 얼마나 속을까?
똑같은 로봇 둘을 비교하는 가짜 실험을 5천 번 해요.
실행: python src/peek.py"""
import numpy as np
from compare import lucky

rng = np.random.default_rng(0)
TRIES = 5000
once = peeked = 0

for _ in range(TRIES):
    a = rng.random(100) < 0.5      # 실력이 똑같은
    b = rng.random(100) < 0.5      # 두 로봇
    A = np.cumsum(a & ~b)          # A만 성공한 횟수
    B = np.cumsum(b & ~a)
    p = [lucky(A[n - 1], B[n - 1])
         for n in range(10, 101, 10)]
    once += p[-1] < 0.05           # 100번 다 하고 한 번 보기
    peeked += min(p) < 0.05        # 10번마다 보다가 멈추기

print(f'끝까지 하고 한 번만 보기: '
      f'{100 * once / TRIES:.0f}% 속음')
print(f'10번마다 훔쳐보기: '
      f'{100 * peeked / TRIES:.0f}% 속음')
