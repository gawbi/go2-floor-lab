"""시험장부터 시험하기: 바보 로봇과 정답 로봇을 먼저 세워요.
실행: python src/dumb_first.py"""
import numpy as np
from toy_vla import scene, exam, S

rng = np.random.default_rng(5)
data = scene(rng, 4000, words=8)
img, word, goal, others = data
n = len(goal)
cups = np.concatenate([goal[:, None], others], 1)

ROBOTS = {
    '정답을 아는 로봇': lambda *_: goal,
    '아무 데나 가기': lambda *_: rng.uniform(0, S - 1, (n, 2)),
    '늘 한가운데': lambda *_: np.full((n, 2), S / 2 - .5),
    '말은 안 듣고 컵으로': lambda *_: cups[
        np.arange(n), rng.integers(3, size=n)],
}
if __name__ == '__main__':
    luck = 1 / 3                    # 컵 셋 중 하나
    for name, robot in ROBOTS.items():
        ok, wrong, miss = exam(robot, None, data)
        real = (ok / 100 - luck) / (1 - luck)
        gap = ' ' * (20 - sum(2 if c > '~' else 1 for c in name))
        print(f'{name}{gap}{ok:4d}점  엉뚱한 컵 {wrong:3d}  '
              f'빗나감 {miss:3d}   진짜 실력 {real:+.2f}')
