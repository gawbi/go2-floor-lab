"""같은 마찰을 여섯 군데에 적으면 누가 이길까?
이긴 것을 지우고 또 물어봐요. 실행: python src/usd_who.py"""
from pxr import Usd, UsdGeom, UsdPhysics, Sdf

KEY = 'physics:staticFriction'


def note(stage, path, mu):
    """path에 마찰 mu를 적어요"""
    p = stage.OverridePrim(path)
    UsdPhysics.MaterialAPI.Apply(p)
    p.GetAttribute(KEY).Set(mu)
    return p


def outside(name, mu):
    """바깥 파일 하나"""
    s = Usd.Stage.CreateNew(f'usd/{name}.usda')
    s.SetDefaultPrim(s.DefinePrim('/Soil', 'Material'))
    note(s, '/Soil', mu)
    s.Save()


def build():
    outside('who_ref', .40)
    outside('who_pay', .50)
    s = Usd.Stage.CreateNew('usd/who.usda')
    p = s.DefinePrim('/Soil', 'Material')
    note(s, '/_class', .20)              # 물려받기
    note(s, '/_special', .60)            # 특별 버전
    p.GetInherits().AddInherit('/_class')
    p.GetSpecializes().AddSpecialize('/_special')
    p.GetReferences().AddReference('./who_ref.usda')
    p.GetPayloads().AddPayload('./who_pay.usda')
    v = p.GetVariantSets().AddVariantSet('water')
    v.AddVariant('wet')
    v.SetVariantSelection('wet')
    with v.GetVariantEditContext():
        note(s, '/Soil', .30)
    note(s, '/Soil', .10)                # 직접 적기
    return s, p


NAME = {.10: '직접 적기', .20: '물려받기', .30: '변형',
        .40: '참조', .50: '페이로드', .60: '특별 버전'}

if __name__ == '__main__':
    s, p = build()
    a = p.GetAttribute(KEY)
    while a.HasAuthoredValue():
        mu = round(a.Get(), 2)
        print(f'이긴 값 {mu:.2f}  {NAME[mu]}')
        top = a.GetPropertyStack()[0]    # 이긴 쪽지
        at = top.path.GetPrimOrPrimVariantSelectionPath()
        top.layer.GetPrimAtPath(at).RemoveProperty(top)
