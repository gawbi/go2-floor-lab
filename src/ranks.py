"""등수가 얼마나 같은지, 그리고 우연히 맞을 확률.
실행: python src/ranks.py"""
from itertools import combinations, permutations
import math


def kendall(sim, real):
    """켄달 타우: 짝마다 순서가 같으면 +1, 꼬이면 -1"""
    good = bad = 0
    for i, j in combinations(range(len(sim)), 2):
        s = (sim[i] - sim[j]) * (real[i] - real[j])
        good += s > 0
        bad += s < 0
    return (good - bad) / (good + bad)


def by_luck(n, tau):
    """아무렇게나 줄 세워도 타우가 이만큼 나올 확률"""
    base = list(range(n))
    hit = sum(kendall(base, p) >= tau
              for p in permutations(base))
    return hit / math.factorial(n)


if __name__ == '__main__':
    sim = [88, 74, 61, 35]         # 정책 A B C D
    real = [70, 75, 48, 20]
    print(f'타우 {kendall(sim, real):+.2f}')
    for n in (3, 4, 5, 6):
        print(f'정책 {n}개: 등수가 완벽히 맞을 우연 '
              f'{100 * by_luck(n, 1.0):.1f}%')
    for gap in (0.4, 0.2, 0.1):
        n = 16 * 0.21 / gap ** 2   # 성공률 70% 근처일 때
        print(f'{100 * gap:.0f}점 차이를 가려내려면 '
              f'정책마다 {math.ceil(n)}번')
