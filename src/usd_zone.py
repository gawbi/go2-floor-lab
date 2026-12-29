"""큰 농장: 문만 열어두고, 필요한 구역만 들어가기.
실행: python src/usd_zone.py"""
import subprocess
import sys
import time
import numpy as np
from pxr import Usd, UsdGeom, Gf, Sdf

ZONES, THINGS = 100, 1000


def build():
    rng = np.random.default_rng(0)
    farm = Usd.Stage.CreateNew('usd/farm.usda')
    for z in range(ZONES):
        layer = Sdf.Layer.CreateNew(f'usd/zone{z}.usdc')
        s = Usd.Stage.Open(layer)
        s.SetDefaultPrim(UsdGeom.Xform.Define(
            s, '/Zone').GetPrim())
        for i in range(THINGS):
            b = UsdGeom.Sphere.Define(s, f'/Zone/r{i}')
            b.AddTranslateOp().Set(
                Gf.Vec3d(*map(float, rng.uniform(0, 10, 3))))
        s.Save()
        door = farm.DefinePrim(f'/Farm/Zone{z}', 'Xform')
        door.GetPayloads().AddPayload(f'./zone{z}.usdc')
    farm.Save()


def ram():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) / 1024


def visit(how):
    before, t = ram(), time.time()
    s = Usd.Stage.Open('usd/farm.usda',
                       Usd.Stage.LoadNone)  # 문만 열기
    if how == 'one':
        s.Load('/Farm/Zone7')               # 한 구역만
    if how == 'all':
        s.Load()                            # 전부
    n = sum(1 for _ in s.Traverse())
    print(f'{how:4s} {time.time() - t:5.2f}초, '
          f'메모리 {ram() - before:4.0f} MB, 물건 {n:,}개')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        visit(sys.argv[1])
        sys.exit()
    build()
    for how in ('none', 'one', 'all'):
        subprocess.run([sys.executable, __file__, how])
