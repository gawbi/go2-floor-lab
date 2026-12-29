"""양동이를 밀면 미끄러질까, 넘어질까? 미는 높이만 바꿔보기
실행: python src/tip.py"""
import numpy as np
import mujoco
from egg_test import shapes, add_bucket

R0, KG, G = .13, 1.2, 9.81


def push(height, mu, seconds=3):
    """손가락 하나로 천천히 밀고, 기울기를 본다"""
    spec = mujoco.MjSpec()
    spec.option.timestep = .002
    w = spec.worldbody
    w.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE, size=[3, 3, .1],
               friction=[mu, .005, .0001])
    add_bucket(w, spec, shapes('usd/bucket.usda'), KG)
    f = w.add_body(name='finger', pos=[-.22, 0, height],
                   mocap=True)
    f.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[.015] * 3,
               friction=[.01, .005, .0001], priority=1)
    m = spec.compile()
    for g in range(m.ngeom):             # 바닥 마찰만 바꾸기
        if m.geom_bodyid[g] == m.body('bucket').id:
            m.geom_friction[g, 0] = mu
    d = mujoco.MjData(m)
    tilt = 0
    for i in range(int(seconds / .002)):
        d.mocap_pos[0, 0] = -.22 + .15 * i * .002
        mujoco.mj_step(m, d)
        up = d.body('bucket').xmat[8]
        tilt = max(tilt, np.degrees(np.arccos(np.clip(up, -1, 1))))
    return tilt, d.body('bucket').xpos[0]


if __name__ == '__main__':
    for mu in (.5, .8):
        print(f'마찰 {mu}: 계산으로는 {100 * R0 / mu:.0f} cm보다 '
              '높이 밀면 넘어진다')
        for h in (.08, .12, .16, .20, .24, .27):
            tilt, x = push(h, mu)
            what = '넘어졌다' if tilt > 45 else '미끄러졌다'
            print(f'   {100 * h:3.0f} cm에서 밀기: {what}'
                  f' (제일 기운 각도 {tilt:3.0f}도)')
