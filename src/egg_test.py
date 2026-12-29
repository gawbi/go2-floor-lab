"""달걀 30개를 양동이에 부어보기
부딪히는 모양에 따라 몇 개가 들어갈까?
실행: python src/egg_test.py"""
import numpy as np
import mujoco
from pxr import Usd, UsdGeom, UsdPhysics


def shapes(path, only_hit=True):
    """USD에서 부딪히는 조각들의 점을 꺼내요"""
    s = Usd.Stage.Open(path)
    out = []
    for p in s.Traverse():
        hit = p.HasAPI(UsdPhysics.CollisionAPI)
        if p.IsA(UsdGeom.Mesh) and (
                hit if only_hit else not hit):
            v = UsdGeom.Mesh(p).GetPointsAttr()
            out.append(np.array(v.Get(), 'f8'))
    return out


def add_bucket(world, spec, parts, mass=1.2):
    """점 묶음 하나하나가 부딪히는 조각"""
    b = world.add_body(name='bucket')
    b.add_freejoint()
    for i, v in enumerate(parts):
        spec.add_mesh(name=f'hit{i}',
                      uservert=v.reshape(-1))
        b.add_geom(
            type=mujoco.mjtGeom.mjGEOM_MESH,
            meshname=f'hit{i}', friction=[.5]*3,
            mass=mass / len(parts))
    return b


def pour(parts, eggs=30, seconds=4, each=None):
    """양동이 위에서 달걀을 하나씩 떨어뜨려요"""
    spec = mujoco.MjSpec()
    spec.option.timestep = .002
    w = spec.worldbody
    w.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE,
               size=[3, 3, .1])
    add_bucket(w, spec, parts)
    rng = np.random.default_rng(1)
    for i in range(eggs):
        x, y = rng.uniform(-.06, .06, 2)
        e = w.add_body(name=f'egg{i}',
                       pos=[x, y, .36 + .055 * i])
        e.add_freejoint()
        e.add_geom(
            type=mujoco.mjtGeom.mjGEOM_ELLIPSOID,
            size=[.022, .022, .028], mass=.06,
            condim=4, friction=[.5, .005, .001])
    m = spec.compile()
    d = mujoco.MjData(m)
    while d.time < seconds:
        mujoco.mj_step(m, d)
        if each:
            each(m, d)
    p = np.array([d.body(f'egg{i}').xpos
                  for i in range(eggs)])
    r = np.hypot(*(p - d.body('bucket').xpos)
                 [:, :2].T)
    return int(((r < .16) & (p[:, 2] < .30)).sum())


if __name__ == '__main__':
    f = 'usd/bucket.usda'
    hull = [np.concatenate(shapes(f))]
    print('통째로 감싼 모양:', pour(hull), '/ 30개')
    print('벽 조각 17개:   ', pour(shapes(f)),
          '/ 30개')
