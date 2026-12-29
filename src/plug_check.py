"""플러그 검사: 시험장에 꽂기 전에 다섯 가지 확인하기
실행: python src/plug_check.py"""
import copy
import time
import numpy as np
from policies import ALL, Newton


def fake(rng):
    """그럴듯한 센서 값 하나"""
    return dict(vel=rng.normal(0, .5, 3), gyro=rng.normal(0, 1, 3),
                down=np.array([0, 0, -1.]), cmd=np.array([.5, 0, 0]),
                q=Newton.pose + rng.normal(0, .2, 12),
                dq=rng.normal(0, 3, 12))


def check(make):
    rng = np.random.default_rng(0)
    seq = [fake(rng) for _ in range(20)]
    robot, bad = make(), []
    robot.reset()
    before = copy.deepcopy(seq)
    first = [np.array(robot.act(s)) for s in seq]
    if any(a.shape != (12,) for a in first):
        bad.append('모양이 12개가 아님')
    if not all(np.isfinite(a).all() for a in first):
        bad.append('이상한 숫자(nan)')
    if any((s[k] != b[k]).any() for s, b in zip(seq, before)
           for k in s):
        bad.append('센서 값을 몰래 바꿈')
    robot.reset()                    # 처음부터 다시 하면 똑같아야
    again = [np.array(robot.act(s)) for s in seq]
    if any((a != b).any() for a, b in zip(first, again)):
        bad.append('reset을 해도 기억이 남음')
    t = time.perf_counter()
    for s in seq * 10:
        robot.act(s)
    ms = (time.perf_counter() - t) / 200 * 1000
    if ms > 20:
        bad.append('0.02초 안에 못 끝냄')
    return bad, ms


class Forgetful(Newton):
    """일부러 고장 낸 정책: reset을 깜빡함"""
    last = np.zeros(12)

    def reset(self):
        pass


class Greedy(Newton):
    """일부러 고장 낸 정책: 센서 값을 고쳐 씀"""

    def act(self, s):
        s['dq'] *= .05
        return super().act(s)


if __name__ == '__main__':
    for name, make in {**ALL, '깜빡이': Forgetful,
                       '욕심쟁이': Greedy}.items():
        bad, ms = check(make)
        gap = ' ' * (12 - sum(2 if c > '~' else 1 for c in name))
        print(name + gap, f'{ms:5.2f} ms ',
              '통과' if not bad else '불합격: ' + ', '.join(bad))
