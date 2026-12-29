"""에셋 검사기: 시뮬레이션에 넣기 전에 확인"""
import sys
from pxr import Usd, UsdGeom, UsdPhysics


def check(path):
    s = Usd.Stage.Open(path)
    prims = list(s.Traverse())
    has = lambda api: [p for p in prims
                       if p.HasAPI(api)]
    size = UsdGeom.BBoxCache(
        0, ['default', 'guide']).ComputeWorldBound(
        s.GetDefaultPrim()).GetRange().GetSize()
    mass = [UsdPhysics.MassAPI(p).GetMassAttr().Get()
            for p in has(UsdPhysics.MassAPI)]
    return [
        ('위쪽이 Z', UsdGeom.GetStageUpAxis(s) == 'Z'),
        ('1이 1m', UsdGeom.GetStageMetersPerUnit(s) == 1),
        ('크기가 말이 됨', .01 < max(size) < 10),
        ('부딪히는 모양', bool(has(UsdPhysics.CollisionAPI))),
        ('무게가 있음', bool(mass) and min(mass) > 0),
        ('주소의 시작점', bool(s.GetDefaultPrim())),
    ]


if __name__ == '__main__':
    for name in sys.argv[1:]:
        print(name + '.usda')
        r = [('통과 ' if ok else '실패 ') + what
             for what, ok in check(f'usd/{name}.usda')]
        for a, b in zip(r[::2], r[1::2]):
            wide = sum(1 + (c > '가') for c in a)
            print(f'  {a}{" " * (22 - wide)}{b}')
