"""레이어로 덮어쓰기: 원본은 그대로, 비 온 날만 바꾸기"""
from pxr import Usd, UsdPhysics, Sdf

# 1. 비 온 날 레이어: 마찰만 적혀 있어요
wet = Usd.Stage.CreateNew('usd/rain.usda')
over = wet.OverridePrim('/Tile/SoilMaterial')
UsdPhysics.MaterialAPI.Apply(over)
UsdPhysics.MaterialAPI(
    over).CreateStaticFrictionAttr(0.31)
wet.Save()

# 2. 두 장을 겹친 무대. 앞에 있는 게 이겨요
root = Sdf.Layer.CreateNew('usd/today.usda')
root.subLayerPaths = ['./rain.usda',
                      './tile.usda']
root.defaultPrim = 'Tile'
root.Save()

for name in ('tile', 'today'):
    s = Usd.Stage.Open(f'usd/{name}.usda')
    p = s.GetPrimAtPath('/Tile/SoilMaterial')
    mu = UsdPhysics.MaterialAPI(
        p).GetStaticFrictionAttr().Get()
    print(f'{name}: 마찰 {mu:.2f}')
