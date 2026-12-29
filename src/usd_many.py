"""돌멩이 깔기: 하나씩 놓기 vs 목록 하나로 놓기.
실행: python src/usd_many.py"""
import os
import subprocess
import sys
import time
import numpy as np
from pxr import Usd, UsdGeom, Gf, Vt


def one_by_one(s, P):
    for i, p in enumerate(P):
        x = UsdGeom.Xform.Define(s, f'/World/r{i}')
        x.AddTranslateOp().Set(Gf.Vec3d(*map(float, p)))
        prim = x.GetPrim()
        prim.GetReferences().AddInternalReference('/Stone')
        prim.SetInstanceable(True)


def one_list(s, P):
    many = UsdGeom.PointInstancer.Define(s, '/World')
    many.CreatePrototypesRel().AddTarget('/Stone')
    many.CreatePositionsAttr(Vt.Vec3fArray.FromNumpy(P))
    many.CreateProtoIndicesAttr(
        Vt.IntArray.FromNumpy(np.zeros(len(P), 'i')))


def build(name, n):
    rng = np.random.default_rng(0)
    P = rng.uniform(0, 30, (n, 3)).astype('f')
    s = Usd.Stage.CreateNew(f'usd/{name}.usdc')
    UsdGeom.Sphere.Define(s, '/Stone/Shape')
    (one_list if name == 'list' else one_by_one)(s, P)
    s.Save()


def ram():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) / 1024


def look(name, n):
    before, t = ram(), time.time()
    s = Usd.Stage.Open(f'usd/{name}.usdc')
    k = sum(1 for _ in s.Traverse())
    if name == 'list':                 # 자리 목록까지 읽기
        UsdGeom.PointInstancer(s.GetPrimAtPath(
            '/World')).GetPositionsAttr().Get()
    mb = os.path.getsize(f'usd/{name}.usdc') / 1e6
    print(f'{name} {int(n):,}개: 파일 {mb:.2f} MB, '
          f'열기 {time.time() - t:.2f}초, '
          f'메모리 {ram() - before:.0f} MB, 프림 {k:,}개')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        look(*sys.argv[1:])
        sys.exit()
    for name, n in (('each', 10_000), ('list', 10_000),
                    ('list', 1_000_000)):
        t = time.time()
        build(name, n)
        print(f'  만드는 데 {time.time() - t:.1f}초', flush=True)
        subprocess.run([sys.executable, __file__, name, str(n)])
