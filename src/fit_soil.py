"""잰 값으로 흙의 단단함 k와 n을 구해요.
실행: python src/fit_soil.py"""
import numpy as np

# 예시 숫자예요. 내가 잰 값으로 바꾸세요
kg = np.array([2, 4, 6, 8])
depth = np.array([3.0, 5.4, 7.6, 9.7])  # mm

force = kg * 9.81          # 뉴턴
n, logk = np.polyfit(
    np.log(depth / 1000),  # 미터
    np.log(force), 1)
k = np.exp(logk)

print(f'힘 = {k:.0f} x 깊이^{n:.2f}')
for f, d in zip(force, depth):
    guess = k * (d / 1000) ** n
    print(f'깊이 {d:4.1f} mm: 잰 힘 {f:5.1f} N,'
          f' 식 {guess:5.1f} N')
one = force[-1] / (depth[-1] / 1000)
print(f'n을 1로 두면 k = {one:.0f} N/m')
