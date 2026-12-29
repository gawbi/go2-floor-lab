"""껐다 켰다 열 번: 꺼도 안 사라진 유령이 몇 개 남을까?
실행: python src/ghosts.py"""
import gc
import sys
import weakref
sys.path.insert(0, 'exts/farm.soil.tools')
from pxr import Usd, UsdGeom                        # noqa: E402
from farm.soil.tools.tests import fake_kit          # noqa: E402
fake_kit.install()
from farm.soil.tools import extension               # noqa: E402

if __name__ == '__main__':
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.Cube.Define(stage, '/World/Soil')
    fake_kit.STAGE[0] = stage
    gc.disable()                        # 청소부 없이 세어보기
    soft = weakref.proxy
    for name, hold in (('꽉 잡기', lambda x: x), ('살짝 잡기', soft)):
        extension.weakref.proxy = hold
        kept, ghosts = [], []           # 창 프로그램이 버튼을 들고 있다
        for _ in range(10):
            tool = extension.SoilTools()
            tool.on_startup('farm.soil.tools')
            kept.append(dict(fake_kit.BUTTONS))
            ghosts.append(weakref.ref(tool))
            tool.on_shutdown()
            del tool
        print(f'{name}: 열 번 껐는데 살아 있는 도구 '
              f'{sum(g() is not None for g in ghosts)}개')
    extension.weakref.proxy = soft
