"""이 값, 어디서 왔지? 값이 이상할 때 제일 먼저 돌려요.
실행: python src/usd_why.py usd/today.usda /Tile/SoilMaterial physics:staticFriction"""
import sys
from pxr import Usd


def why(path, prim, name):
    s = Usd.Stage.Open(path)
    a = s.GetPrimAtPath(prim).GetAttribute(name)
    for i, spec in enumerate(a.GetPropertyStack()):
        file = spec.layer.identifier.split('/')[-1]
        print('이김' if i == 0 else '  짐',
              f'{spec.default:.2f}', file, spec.path)


if __name__ == '__main__':
    why(*sys.argv[1:4])
