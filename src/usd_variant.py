"""한 파일에 마른 흙, 젖은 흙, 진흙을 담기"""
from pxr import Usd, UsdPhysics

s = Usd.Stage.Open('usd/tile.usda')
tile = s.GetPrimAtPath('/Tile')
water = tile.GetVariantSets().AddVariantSet('water')

for name, mu in (('dry', .55), ('wet', .31),
                 ('mud', .18)):
    water.AddVariant(name)
    water.SetVariantSelection(name)
    with water.GetVariantEditContext():
        m = s.OverridePrim('/Tile/SoilMaterial')
        a = UsdPhysics.MaterialAPI.Apply(m)
        a.CreateStaticFrictionAttr(mu)

# 바깥에 직접 적힌 값은 지워요 (안 그러면 그게 이겨요)
m = s.GetPrimAtPath('/Tile/SoilMaterial')
layer = s.GetRootLayer()
spec = layer.GetPrimAtPath('/Tile/SoilMaterial')
del spec.properties['physics:staticFriction']

for name in ('dry', 'wet', 'mud'):
    water.SetVariantSelection(name)
    mu = UsdPhysics.MaterialAPI(
        m).GetStaticFrictionAttr().Get()
    print(f'{name}: 마찰 {mu:.2f}')
s.GetRootLayer().Export('usd/tile_variant.usda')
