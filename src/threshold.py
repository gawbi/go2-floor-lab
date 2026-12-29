"""합격선을 옮기면 등수가 바뀔까? 다시 안 돌리고 기록만 다시 채점
먼저: arena.py       실행: python src/threshold.py"""
import csv
import numpy as np

WHO = ['newton', 'robot_lab', 'himloco']


def grade(rows, line):
    """안 넘어지고, 시킨 거리의 line배 이상 갔으면 합격 (%)"""
    out = []
    for w in WHO:
        r = [q for q in rows if q['who'] == w]
        out.append(100 * np.mean([
            q['fell'] == 'False' and float(q['far']) >= line
            for q in r]))
    return out


if __name__ == '__main__':
    keep = {}
    for motor in ('0.01', '0.1'):
        rows = list(csv.DictReader(open(f'results/arena_{motor}.csv')))
        print(f'모터 {motor} 시험장        ', *WHO)
        t = []
        for line in (.5, .6, .7, .8, .9, 1.):
            g = grade(rows, line)
            t.append((line, *g))
            print(f'  합격선 {100 * line:3.0f}%: ',
                  *(f'{v:7.0f}' for v in g), '   1등:', WHO[int(np.argmax(g))])
        keep['m' + motor] = t
    np.savez('results/threshold.npz', **keep)
