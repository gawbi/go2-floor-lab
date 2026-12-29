"""로봇이 걸은 길을 USD에 담고, 적지 않은 순간을 물어보기.
실행: python src/usd_time.py"""
import os
import numpy as np
from pxr import Usd, UsdGeom, Gf
from walk import load, walk

FPS = 10                       # 1초에 열 번만 적어요


def record():
    path = []
    walk(load(), 5, each=lambda i, d: path.append(
        d.qpos[:3].copy()))
    return np.array(path)      # 1초에 50번


if __name__ == '__main__':
    real = record()
    s = Usd.Stage.CreateNew('usd/walk.usda')
    s.SetTimeCodesPerSecond(FPS)
    s.SetStartTimeCode(0)
    s.SetEndTimeCode(5 * FPS - 1)
    x = UsdGeom.Xform.Define(s, '/Go2')
    move = x.AddTranslateOp()
    for k, p in enumerate(real[::5]):
        move.Set(Gf.Vec3d(*map(float, p)), k)
    s.Save()
    a, b = np.array(move.Get(20)), np.array(move.Get(21))
    print('20번 칸', a[0].round(3), ' 21번 칸', b[0].round(3))
    print('20.4번에 물어보면', round(move.Get(20.4)[0], 3))
    print('손으로 섞으면    ', round(a[0] + .4 * (b[0] - a[0]), 3))
    guess = np.array([move.Get(i / 5) for i in range(245)])
    miss = 1000 * np.abs(guess - real[:245]).max(0)
    print('실제와 제일 많이 다른 곳: 앞뒤 %.1f mm, '
          '위아래 %.1f mm' % (miss[0], miss[2]))
    print('파일', os.path.getsize('usd/walk.usda') // 1024, 'KB')
