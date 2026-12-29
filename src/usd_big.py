"""돌멩이 40개가 박힌 흙판을 2,500장 깔기.
복사해서 깔 때와 인스턴스로 깔 때를 비교해요."""
import os, subprocess, sys, time
import numpy as np
from pxr import Usd, UsdGeom, Gf

N = 50               # 50 x 50 = 2,500장


def tile(stage, path):
    """흙판 하나: 판 1개 + 돌멩이 40개"""
    rng = np.random.default_rng(0)
    UsdGeom.Cube.Define(stage, path + '/Soil')
    for i in range(40):
        s = UsdGeom.Sphere.Define(
            stage, f'{path}/Stone{i}')
        x, y = rng.uniform(0, 1, 2)
        s.AddTranslateOp().Set(Gf.Vec3d(x, y, 0))
        s.CreateRadiusAttr(.02)


def build(name, how):
    s = Usd.Stage.CreateNew(f'usd/{name}.usda')
    for a in range(N):
        for b in range(N):
            p = f'/World/t{a}_{b}'
            x = UsdGeom.Xform.Define(s, p)
            x.AddTranslateOp().Set(
                Gf.Vec3d(a, b, 0))
            if how == 'copy':
                tile(s, p)          # 통째로 복사
                continue
            prim = x.GetPrim()
            prim.GetReferences().AddReference(
                './stone_tile.usda')
            if how == 'instance':   # 한 줄 추가
                prim.SetInstanceable(True)
    s.Save()


def ram():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) / 1024


def look(name):
    """새로 켠 프로그램에서 열어보고 재기"""
    before, t = ram(), time.time()
    s = Usd.Stage.Open(f'usd/{name}.usda')
    n = sum(1 for _ in s.Traverse())
    for q in s.GetPrototypes():
        n += sum(1 for _ in Usd.PrimRange(q))
    sec = time.time() - t
    mb = os.path.getsize(f'usd/{name}.usda') / 1e6
    print(f'{name:9s} 파일 {mb:5.1f} MB  '
          f'열기 {sec:4.1f}초  '
          f'메모리 {ram() - before:4.0f} MB  '
          f'프림 {n:,}개', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        look(sys.argv[1])
        sys.exit()
    t = Usd.Stage.CreateNew('usd/stone_tile.usda')
    r = UsdGeom.Xform.Define(t, '/Tile')
    t.SetDefaultPrim(r.GetPrim())
    tile(t, '/Tile')
    t.Save()
    for how in ('copy', 'reference', 'instance'):
        build(how, how)
        subprocess.run([sys.executable, __file__, how])
