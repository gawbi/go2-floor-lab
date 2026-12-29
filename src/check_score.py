"""채점기 검사: 정답을 아는 문제 4개.   실행: python src/check_score.py"""
from multiprocessing import Pool
from walk import load, FEET
from score import run_once, passed


def normal():       return load(1.0), True      # 1. 보통 바닥
def ice():          return load(0.05), True     # 2. 얼음 바닥
def standing():     return load(1.0), False     # 3. 정책 끄고 서 있기
def feet_only():                                # 4. 발만 미끄럽게
    m = load(0.05)
    m.geom('floor').friction[0] = 1.0           # 바닥은 1.0 그대로
    for f in FEET:
        m.geom(f).priority[0] = 0               # 엔진의 기본 규칙 쓰기
    return m, True


TESTS = [('보통 바닥', normal,    lambda s: s >= 95),
         ('얼음 바닥', ice,       lambda s: s <= 5),
         ('서 있기만', standing,  lambda s: s == 0),
         ('발만 0.05', feet_only, None)]


def job(a):
    m, on = TESTS[a[0]][1]()
    return run_once(m, a[1], on)


if __name__ == '__main__':
    with Pool() as pool:
        for i, (name, _, right) in enumerate(TESTS):
            rs = pool.map(job, [(i, s) for s in range(100)])
            score = sum(passed(r) for r in rs)
            mark = '' if right is None else ('통과' if right(score) else '실패')
            print(f'{name}: {score}점 {mark}')
