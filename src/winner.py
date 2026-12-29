"""1등의 저주: 똑같은 정책 20개 중에 '1등'을 뽑으면?
실행: python src/winner.py"""
import numpy as np

rng = np.random.default_rng(0)
REAL, N = 0.70, 40                 # 진짜 실력은 전부 70점

if __name__ == '__main__':
    first, again, fooled = [], [], []
    for _ in range(2000):          # 대회를 2,000번 열어보기
        score = rng.binomial(N, REAL, 20) / N
        best = score.argmax()
        first.append(score[best])
        again.append(rng.binomial(N, REAL) / N)
        fooled.append(score[best] - score[0] > 0.15)
    print(f'대회에서 1등의 점수:   {100 * np.mean(first):.0f}점')
    print(f'1등을 다시 시험 보면: {100 * np.mean(again):.0f}점')
    print(f'"기존보다 15점 넘게 좋다!"고 속는 비율: '
          f'{100 * np.mean(fooled):.0f}%')
    for k in (1, 5, 20):
        print(f'{k:2d}개를 비교할 때 우연히 하나는 이길 확률: '
              f'{100 * (1 - 0.95 ** k):.0f}%')
