"""다리 순서가 다르면? 이름으로 짝을 맞추고, 틀렸을 때도 보기
실행: python src/leg_order.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, Q0

MINE = ['FL', 'FR', 'RL', 'RR']          # 정책이 배운 순서
ROBOT = ['FR', 'FL', 'RR', 'RL']         # 유니트리의 순서


def order(give, take):
    """give 순서의 숫자 12개를 take 순서로 바꾸는 번호"""
    return np.array([3 * give.index(leg) + k
                     for leg in take for k in range(3)])


def walk(swap, seconds=10):
    """swap이 참이면 다리 순서를 안 바꾸고 그냥 보낸다"""
    m = load()
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = .36, Q0
    last = np.zeros(12)
    for i in range(seconds * 50):
        last = brain(observe(d, (.5, 0, 0), last))
        goal = Q0 + .25 * last
        if swap:
            goal = goal[order(MINE, ROBOT)]
        for _ in range(4):
            d.ctrl[:] = 50 * (goal - d.qpos[7:]) - d.qvel[6:]
            mujoco.mj_step(m, d)
        if 1 - 2 * (d.qpos[4] ** 2 + d.qpos[5] ** 2) < .5:
            return i / 50, d.qpos[0]
    return None, d.qpos[0]


if __name__ == '__main__':
    k = order(MINE, ROBOT)
    print('바꾸는 번호:', k.tolist())
    x = np.arange(12)
    print('두 번 바꾸면 원래대로:', np.array_equal(x[k][k], x))
    for name, swap in (('이름으로 맞춤', False), ('그냥 보냄', True)):
        t, far = walk(swap)
        print(name, '->', f'{t:.2f}초 만에 넘어짐' if t
              else f'10초 동안 {far:.1f} m 걸음')
