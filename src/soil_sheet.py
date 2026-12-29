"""기록표를 읽어서 흙마다 마찰과 단단함을 정리해요.
data/pull.csv, data/press.csv를 내 숫자로 바꾸세요.
실행: python src/soil_sheet.py"""
import csv
from collections import defaultdict
import numpy as np

# 5번 재면 2.8, 3번이면 4.3 (t 분포)
T95 = {3: 4.3, 4: 3.2, 5: 2.8, 6: 2.6, 10: 2.3}
CLIFF, DEEP = 0.26, 10         # 3편의 절벽, 10 mm


def read(path):
    """흙 이름마다 숫자 줄을 모아요"""
    box = defaultdict(list)
    for r in csv.DictReader(open(path)):
        name, *nums = r.values()
        box[name].append([float(v) for v in nums])
    return {k: np.array(v) for k, v in box.items()}


pull, press = read('data/pull.csv'), read('data/press.csv')

for soil in pull:
    mu = pull[soil][:, 1] / pull[soil][:, 0]
    half = T95[len(mu)] * mu.std(ddof=1) / len(mu) ** .5
    kg, mm = press[soil].T
    n, logk = np.polyfit(np.log(mm / 1000),
                         np.log(kg * 9.81), 1)
    todo = []
    if mu.mean() - 2 * mu.std(ddof=1) < CLIFF:
        todo.append('미끄러움')
    if mm[-1] > DEEP:
        todo.append('꺼짐')
    print(f'{soil:8s} 마찰 {mu.mean():.2f} ± {half:.2f}  '
          f'k {np.exp(logk):6.0f}  n {n:.2f}  '
          f'-> {", ".join(todo) or "문제없음"}')
