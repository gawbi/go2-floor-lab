"""동그라미를 몇 각형으로 바꿀까? 제일 많이 잃는 방향
실행: python src/pyramid.py"""
import numpy as np

if __name__ == '__main__':
    for n in (4, 6, 8, 16, 32):
        lose = 1 - np.cos(np.pi / n)
        print(f'{n:2d}각형: 제일 약한 방향은 {100 * lose:4.1f}% 덜 버틴다,  '
              f'풀어야 할 힘 {n}개')
    print('동그라미 그대로: 0%, 힘 2개. 대신 식이 휘어 있다')
