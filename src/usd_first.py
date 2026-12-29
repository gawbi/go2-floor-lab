"""첫 USD 파일: 흙판 하나에 마찰까지 넣기"""
from pxr import (Usd, UsdGeom, UsdPhysics,
                 UsdShade)

s = Usd.Stage.CreateNew('usd/tile.usda')
UsdGeom.SetStageUpAxis(s, 'Z')
UsdGeom.SetStageMetersPerUnit(s, 1.0)

tile = UsdGeom.Xform.Define(s, '/Tile')
s.SetDefaultPrim(tile.GetPrim())

box = UsdGeom.Cube.Define(s, '/Tile/Soil')
box.CreateSizeAttr(1.0)
UsdPhysics.CollisionAPI.Apply(box.GetPrim())

mat = UsdShade.Material.Define(
    s, '/Tile/SoilMaterial')
phys = UsdPhysics.MaterialAPI.Apply(
    mat.GetPrim())
phys.CreateStaticFrictionAttr(0.55)
phys.CreateDynamicFrictionAttr(0.45)

UsdShade.MaterialBindingAPI.Apply(
    box.GetPrim()).Bind(
    mat, materialPurpose='physics')
s.Save()
print(s.GetRootLayer().ExportToString())
