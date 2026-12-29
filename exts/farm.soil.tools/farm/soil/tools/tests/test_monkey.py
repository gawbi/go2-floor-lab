"""원숭이 시험: 아무 버튼이나 마구 누르고, 전부 되돌리면
처음 장면과 글자 하나까지 똑같아야 해요"""
import random
import unittest
from pxr import Sdf, Usd, UsdGeom, UsdPhysics
from farm.soil.tools.tests import fake_kit
fake_kit.install()
from farm.soil.tools import extension      # noqa: E402


def playground(kind):
    """원숭이가 놀 장면 세 가지"""
    s = Usd.Stage.CreateInMemory()
    soil = UsdGeom.Cube.Define(s, '/World/Soil').GetPrim()
    if kind != '마찰 없는 바닥':
        m = UsdPhysics.MaterialAPI.Apply(soil)
        m.CreateStaticFrictionAttr(.6)
        m.CreateDynamicFrictionAttr(.5)
    if kind == '내 층에서 고치기':
        mine = Sdf.Layer.CreateAnonymous()
        s.GetSessionLayer().subLayerPaths.append(mine.identifier)
        s.SetEditTarget(mine)
    return s


KINDS = '마찰 없는 바닥', '마찰 있는 바닥', '내 층에서 고치기'


def look(stage):
    """장면의 모든 층을 글자로"""
    return [x.ExportToString() for x in (
        stage.GetRootLayer(), stage.GetEditTarget().GetLayer())]


def monkey(stage, seed, presses=30):
    """누르고, 가끔 되돌리고, 마지막엔 끝까지 되돌리기"""
    fake_kit.STAGE[0], fake_kit.HISTORY[:] = stage, []
    fake_kit.BUTTONS.clear()
    start = look(stage)
    tool = extension.SoilTools()
    tool.on_startup('farm.soil.tools')
    rng, story = random.Random(seed), []
    for _ in range(presses):
        if fake_kit.HISTORY and rng.random() < .3:
            fake_kit.HISTORY.pop().undo()
            story.append('되돌리기')
        else:
            name = rng.choice(sorted(fake_kit.BUTTONS))
            fake_kit.BUTTONS[name]()
            story.append(name)
    while fake_kit.HISTORY:
        fake_kit.HISTORY.pop().undo()
    tool.on_shutdown()
    return look(stage) == start, story


def shortest(kind, seed):
    """실패를 다시 일으키는 제일 짧은 이야기"""
    for n in range(1, 31):
        ok, story = monkey(playground(kind), seed, n)
        if not ok:
            return story


class Monkey(unittest.TestCase):
    def test_undo_everything(self):
        for kind in KINDS:
            for seed in range(20):       # 넉넉히 보려면 100
                ok, _ = monkey(playground(kind), seed)
                self.assertTrue(ok, (kind, seed,
                                     shortest(kind, seed)))


if __name__ == '__main__':
    unittest.main()
