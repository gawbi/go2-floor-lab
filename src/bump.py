"""로봇이 양동이에 부딪히면? 무게만 바꿔보기
실행: python src/bump.py"""
import numpy as np
import mujoco
from walk import ROBOT, walk
from egg_test import shapes, add_bucket


def world(mass, at=(1.5, 0.05)):
    """로봇 앞에 양동이를 하나 놓아요"""
    spec = mujoco.MjSpec.from_file(ROBOT)
    b = add_bucket(spec.worldbody, spec,
                   shapes('usd/bucket.usda'), mass)
    b.pos = [*at, 0]
    m = spec.compile()
    m.opt.timestep = .005
    m.dof_armature[6:18] = .1
    m.dof_damping[6:18] = 0
    m.dof_frictionloss[6:18] = 0
    m.geom_friction[:, 0] = .8
    return m


def bump(mass, seconds=10):
    """walk()의 로봇 부분만 떼어 써요"""
    m = world(mass)
    log = []
    d = walk_with(m, seconds, log)
    return d, np.array(log)


def walk_with(m, seconds, log):
    from walk import observe, brain, Q0
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:19] = .36, Q0
    last, robot = np.zeros(12), View(d)
    for _ in range(seconds * 50):
        last = brain(observe(robot, (.5, 0, 0),
                             last))
        for _ in range(4):
            q, w = d.qpos[7:19], d.qvel[6:18]
            d.ctrl[:] = 50 * (Q0 + .25 * last
                              - q) - w
            mujoco.mj_step(m, d)
        log.append(d.qpos.copy())
    return d


class View:
    """상태에서 로봇 것만 보여주는 창문"""
    def __init__(self, d):
        self.qpos, self.qvel = d.qpos[:19], d.qvel[:18]


if __name__ == '__main__':
    for mass in (1.2, 18.4):
        d, log = bump(mass)
        moved = d.body('bucket').xpos[0] - 1.5
        print(f'양동이 {mass:4.1f} kg: 로봇은 '
              f'{d.qpos[0]:.1f} m 전진, 양동이는 '
              f'{moved:.1f} m 밀림')
