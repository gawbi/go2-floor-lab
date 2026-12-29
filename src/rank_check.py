"""두 시험장의 등수가 얼마나 같은지 숫자로 재기
SIMPLER 논문이 쓰는 두 가지 잣대예요
실행: python src/rank_check.py"""
import csv
import numpy as np


def scores(file):
    """정책마다, 시험마다 성공률"""
    box = {}
    for r in csv.DictReader(open(file)):
        box.setdefault((r['exam'], r['who']),
                       []).append(r['ok'] == 'True')
    return {k: np.mean(v) for k, v in box.items()}


def line_up(a, b):
    """피어슨: 한쪽이 오르면 다른 쪽도 오르나 (1이 최고)"""
    return np.corrcoef(a, b)[0, 1]


def wrong_order(sim, real):
    """MMRV: 등수가 뒤집혔을 때 최악의 손해 (0이 최고)"""
    n, worst = len(sim), []
    for i in range(n):
        bad = [abs(real[i] - real[j]) for j in range(n)
               if (sim[i] < sim[j]) != (real[i] < real[j])]
        worst.append(max(bad, default=0))
    return np.mean(worst)


if __name__ == '__main__':
    A = scores('results/arena_0.01.csv')
    B = scores('results/arena_0.1.csv')
    who = ['newton', 'robot_lab', 'himloco']
    exams = sorted({k[0] for k in A})
    mean = lambda S: np.array([np.mean(
        [S[e, w] for e in exams]) for w in who])
    a, b = mean(A), mean(B)
    print('정책         ', *who)
    print('모터 0.01 시험장', np.round(100 * a))
    print('모터 0.1 시험장 ', np.round(100 * b))
    print(f'피어슨 {line_up(a, b):+.2f},  '
          f'MMRV {wrong_order(a, b):.2f}')
    # 같은 시험장을 반씩 나눠서 재면?
    R = list(csv.DictReader(
        open('results/arena_0.1.csv')))
    half = [np.array([np.mean([
        r['ok'] == 'True' for r in R if r['who'] == w
        and int(r['seed']) % 2 == k]) for w in who])
        for k in (0, 1)]
    print(f'같은 시험장끼리: 피어슨 '
          f'{line_up(*half):+.2f}, MMRV '
          f'{wrong_order(*half):.2f}')
