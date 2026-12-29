"""머릿속 시뮬레이터가 틀리면 얼마나 버틸까? 늦음은 0.1초
실행: python src/wrong_dream.py (10분쯤. 뒤에 숫자를 붙이면
      그 줄만: python src/wrong_dream.py 10 11 12)"""
import sys
from collections import deque
from multiprocessing import Pool
import numpy as np
import mujoco
from walk import load, observe, brain, Q0
from score import tilt, belly_touches
from predict_delay import blurry, H

LATE = 100                              # 진짜 늦음 (ms)
WRONG = [('그대로', {}),
         ('늦음을 60 ms로 앎', dict(late=60)),
         ('늦음을 80 ms로 앎', dict(late=80)),
         ('늦음을 120 ms로 앎', dict(late=120)),
         ('늦음을 140 ms로 앎', dict(late=140)),
         ('바닥을 얼음(0.1)으로 앎', dict(mu=.1)),
         ('짐 5 kg을 모름', dict(more=5)),
         ('모터를 30% 세게 앎', dict(kp=1.3)),
         ('모터를 30% 약하게 앎', dict(kp=.7)),
         ('센서 잡음 3배', dict(noise=3)),
         ('돌 2 cm를 모름', dict(stone=.02)),
         ('돌 2 cm인데 안 늦음', dict(stone=.02, real=0, late=0)),
         ('돌 4 cm를 모름', dict(stone=.04)),
         ('돌 4 cm인데 안 늦음', dict(stone=.04, real=0, late=0))]


def world(stone):
    """돌은 진짜 바닥에만 있어요. 머릿속엔 없고요"""
    if not stone:
        return load(.8)
    s = mujoco.MjSpec.from_file('mujoco_menagerie/unitree_go2/scene.xml')
    rng = np.random.default_rng(3)
    for _ in range(160):
        x, y = rng.uniform(.6, 6), rng.uniform(-1, 1)
        s.worldbody.add_geom(
            type=mujoco.mjtGeom.mjGEOM_BOX, pos=[x, y, 0],
            size=[.06, .06, stone * rng.uniform(.3, 1)])
    m = s.compile()
    m.opt.timestep = H
    m.dof_armature[6:], m.dof_damping[6:] = .1, 0
    m.dof_frictionloss[6:] = 0
    return m


def trial(a):
    w, seed = WRONG[a[0]][1], a[1]
    rng = np.random.default_rng(seed)
    m = world(w.get('stone', 0))
    m.geom_friction[:, 0] = rng.uniform(.5, 1.)
    m.body('base').mass[0] += rng.uniform(-1, 3) + w.get('more', 0)
    dream = load(w.get('mu', .8))
    d, dd = mujoco.MjData(m), mujoco.MjData(dream)
    d.qpos[2], d.qpos[7:] = .36 + w.get('stone', 0), Q0
    last, goal = np.zeros(12), Q0.copy()
    n = round(w.get('real', LATE) / 1000 / H)
    think = round(w.get('late', LATE) / 1000 / H)
    wait, sent = deque([goal] * n), deque([goal] * 60, 60)
    kp = 50 * w.get('kp', 1)
    for i in range(2000):
        if i % 4 == 0:
            see = blurry(dd, d, rng)
            for _ in range(w.get('noise', 1) - 1):
                see.qpos[7:] += rng.uniform(-.01, .01, 12)
                see.qvel[6:] += rng.uniform(-1.5, 1.5, 12)
                see.qvel[:3] += rng.uniform(-.1, .1, 3)
            for old in list(sent)[60 - think:]:      # 내다보기
                see.ctrl[:] = kp * (old - see.qpos[7:]) - see.qvel[6:]
                mujoco.mj_step(dream, see)
            last = brain(observe(see, (.5, 0, 0), last))
            goal = Q0 + .25 * last
        wait.append(goal)
        sent.append(goal)
        now = wait.popleft()
        d.ctrl[:] = 50 * (now - d.qpos[7:]) - d.qvel[6:]
        mujoco.mj_step(m, d)
        if i % 20 == 0 and (belly_touches(m, d) or tilt(d) > 66):
            return False
    return bool(d.qpos[0] > .7 * .5 * 10)


if __name__ == '__main__':
    N, ok = 40, []
    pick = [int(v) for v in sys.argv[1:]] or range(len(WRONG))
    with Pool(2) as p:
        for k in pick:
            name = WRONG[k][0]
            ok.append(sum(p.map(trial, [(k, s) for s in range(N)], 4)))
            print(f'{name}: {ok[-1]} / {N}', flush=True)
    if len(ok) == len(WRONG):
        np.savez('results/wrong_dream.npz', ok=ok,
                 name=[w[0] for w in WRONG])
