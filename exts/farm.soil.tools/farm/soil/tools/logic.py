"""머리: 장면(USD)만 만져요. 창도 버튼도 몰라요
그래서 아이작 심이 없어도 시험할 수 있어요"""
import json
import random
from pxr import Gf, Sdf, UsdGeom, UsdPhysics

FLOORS = {'마른 흙': .60, '비 온 흙': .31,
          '눈': .20, '콘크리트': .80}


def set_friction(stage, path, mu):
    """바닥의 마찰을 바꾸고, 옛날 값을 돌려줘요"""
    if not isinstance(mu, (int, float)) or not 0 <= mu <= 2:
        raise ValueError(f'마찰 {mu}은 이상해요')
    prim = stage.GetPrimAtPath(path)
    if not prim:
        raise ValueError(f'{path}가 장면에 없어요')
    m = UsdPhysics.MaterialAPI.Apply(prim)
    old = m.GetStaticFrictionAttr().Get()
    m.CreateStaticFrictionAttr(mu)
    m.CreateDynamicFrictionAttr(mu * .9)
    return old


STONES = '/World/Stones'


def scatter(stage, count, seed, size=2.):
    """돌 뿌리기. 시드가 같으면 늘 같은 자리"""
    if not isinstance(count, int) or not 0 <= count <= 5000:
        raise ValueError(f'돌 {count}개는 이상해요')
    stage.RemovePrim(STONES)      # 옛날 돌 치우기
    UsdGeom.Xform.Define(stage, STONES)
    rng, spots = random.Random(seed), []
    for i in range(count):
        for _ in range(100):      # 안 겹칠 때까지 다시 던지기
            r = rng.uniform(.02, .07)
            x = rng.uniform(-size, size)
            y = rng.uniform(-size, size)
            if all((x - a) ** 2 + (y - b) ** 2 > (r + c) ** 2
                   for a, b, c in spots):
                break
        else:
            raise ValueError(f'돌 {count}개는 자리가 모자라요')
        spots.append((x, y, r))
        s = UsdGeom.Sphere.Define(
            stage, f'{STONES}/Stone{i:02d}')
        s.CreateRadiusAttr(r)
        s.AddTranslateOp().Set(Gf.Vec3d(x, y, r * .4))
        UsdPhysics.CollisionAPI.Apply(s.GetPrim())
    return count


def keep(stage, path):
    """바꾸기 전에, 지금 적고 있는 층에서 그 자리의 사본 뜨기"""
    layer, path = stage.GetEditTarget().GetLayer(), Sdf.Path(path)
    while (len(path.GetPrefixes()) > 1 and
           not layer.GetPrimAtPath(path.GetParentPath())):
        path = path.GetParentPath()   # 부모도 없으면 부모부터
    box = Sdf.Layer.CreateAnonymous()
    if layer.GetPrimAtPath(path):     # 아직 없으면 없는 채로
        Sdf.CreatePrimInLayer(box, path)
        Sdf.CopySpec(layer, path, box, path)
    return layer, path, box


def put_back(kept):
    """떠둔 사본을 그대로 돌려놓기. 원래 없었으면 지우기"""
    layer, path, box = kept
    if box.GetPrimAtPath(path):
        Sdf.CopySpec(box, path, layer, path)
    elif layer.GetPrimAtPath(path):
        edit = Sdf.BatchNamespaceEdit()
        edit.Add(path, Sdf.Path.emptyPath)
        layer.Apply(edit)


def snapshot(stage, path):
    """지금 바닥이 어떤지 한 줌으로 모으기"""
    m = UsdPhysics.MaterialAPI(
        stage.GetPrimAtPath(path))
    stones = stage.GetPrimAtPath(STONES)
    n = len(stones.GetChildren()) if stones else 0
    return {'바닥': path, '돌': n, '마찰': round(
        m.GetStaticFrictionAttr().Get(), 3)}


def save(stage, path, file, **note):
    """누가, 언제, 어떤 바닥으로 했는지 남기기"""
    data = {**snapshot(stage, path), **note}
    with open(file, 'w') as f:
        json.dump(data, f, ensure_ascii=False,
                  indent=2)
    return data
