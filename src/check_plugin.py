"""플러그인 흙과 5편의 파이썬 흙 견주기
실행: python src/check_plugin.py"""
import time
import numpy as np
import mujoco
from walk import ROBOT, FEET
from score import run_once
from soil import Soil, load_soft, feel

mujoco.mj_loadPluginLibrary('src/libsoil.so')


def load_plugin(k=7500, mu=.6, dt=.0025):
    """흙 플러그인을 끼운 로봇"""
    s = mujoco.MjSpec.from_file(ROBOT)
    s.activate_plugin('farm.soil')
    p = s.add_plugin(name='soil',
                     plugin_name='farm.soil')
    p.config = {'k': str(k), 'mu': str(mu)}
    b = s.body('base')
    b.plugin.name = 'soil'
    b.plugin.plugin_name = 'farm.soil'
    b.plugin.active = True
    m = s.compile()
    m.opt.timestep = dt
    m.dof_armature[6:] = .1
    m.dof_damping[6:] = 0
    m.dof_frictionloss[6:] = 0
    m.geom_friction[:, 0] = mu
    for f in FEET:
        m.geom(f).contype[0] = 0
        m.geom(f).conaffinity[0] = 0
    return m


def main(n=20):
    for name in ('파이썬', '플러그인'):
        t, r = time.perf_counter(), []
        for seed in range(n):
            if name == '파이썬':
                m = load_soft(.6)
                r.append(run_once(
                    m, seed, before=feel(Soil(7500))))
            else:
                r.append(run_once(
                    load_plugin(), seed))
        t = (time.perf_counter() - t) / n
        ok = sum(not x['fell'] for x in r)
        far = 100 * np.mean([x['dist'] for x in r])
        print(f'{name}: 안 넘어짐 {ok}/{n}, '
              f'간 거리 {far:.1f}%, 한 번에 {t:.2f}초')


if __name__ == '__main__':
    main()
