"""머리와 얼굴을 둘 다 시험해요 (아이작 심 없이)"""
import gc
import unittest
import weakref
from pxr import Usd, UsdGeom, UsdPhysics
from farm.soil.tools.tests import fake_kit
fake_kit.install()
from farm.soil.tools import logic          # noqa: E402
from farm.soil.tools import extension      # noqa: E402

SOIL = '/World/Soil'


def scene():
    s = Usd.Stage.CreateInMemory()
    UsdGeom.Cube.Define(s, SOIL)
    logic.set_friction(s, SOIL, .6)
    return s


def friction(s):
    m = UsdPhysics.MaterialAPI(s.GetPrimAtPath(SOIL))
    return round(m.GetStaticFrictionAttr().Get(), 3)


class Head(unittest.TestCase):
    """머리: logic.py"""
    def test_friction_changes(self):
        s = scene()
        old = logic.set_friction(s, SOIL, .31)
        self.assertAlmostEqual(old, .6, 3)
        self.assertEqual(friction(s), .31)

    def test_bad_number_is_refused(self):
        s = scene()
        with self.assertRaises(ValueError):
            logic.set_friction(s, SOIL, -1)
        self.assertEqual(friction(s), .6)

    def test_same_seed_same_stones(self):
        def spots(seed):
            s = scene()
            logic.scatter(s, 20, seed)
            box = UsdGeom.XformCache()
            return [tuple(
                box.GetLocalToWorldTransform(p)
                .ExtractTranslation()) for p in
                s.GetPrimAtPath('/World/Stones')
                .GetChildren()]
        self.assertEqual(spots(1), spots(1))
        self.assertNotEqual(spots(1), spots(2))

    def test_scatter_twice_does_not_pile_up(self):
        s = scene()
        logic.scatter(s, 20, 1)
        logic.scatter(s, 5, 1)
        self.assertEqual(
            logic.snapshot(s, SOIL)['돌'], 5)


class Face(unittest.TestCase):
    """얼굴: extension.py를 가짜 화면으로"""
    def setUp(self):
        fake_kit.STAGE[0] = scene()
        self.ext = extension.SoilTools()
        self.ext.on_startup('farm.soil.tools')

    def test_button_changes_the_floor(self):
        fake_kit.BUTTONS['비 온 흙']()
        self.assertEqual(friction(fake_kit.STAGE[0]),
                         .31)
        self.assertIn('0.31', self.ext.note.text)

    def test_undo(self):
        fake_kit.BUTTONS['눈']()
        fake_kit.HISTORY[-1].undo()
        self.assertEqual(friction(fake_kit.STAGE[0]),
                         .6)

    def test_really_gone_after_shutdown(self):
        gc.disable()              # 청소부를 재워두고
        ghost = weakref.ref(self.ext)
        self.ext.on_shutdown()
        self.ext = None
        gc.enable()
        self.assertIsNone(ghost())


if __name__ == '__main__':
    unittest.main()
