"""또 하나의 얼굴: 명령줄. 머리는 버튼과 똑같은 걸 써요
python -m farm.soil.tools.cli 장면.usda --floor 눈 --stones 20"""
import argparse
from pxr import Usd
from farm.soil.tools import logic


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('scene')
    p.add_argument('--floor', choices=logic.FLOORS, default='마른 흙')
    p.add_argument('--stones', type=int, default=0)
    p.add_argument('--seed', type=int, default=1)
    a = p.parse_args(argv)
    stage = Usd.Stage.Open(a.scene)
    soil = '/World/Soil'
    logic.set_friction(stage, soil, logic.FLOORS[a.floor])
    logic.scatter(stage, a.stones, a.seed)
    stage.GetRootLayer().Save()
    note = a.scene.rsplit('.', 1)[0] + '.json'
    print(logic.save(stage, soil, note, 이름=a.floor, 시드=a.seed))


if __name__ == '__main__':
    main()
