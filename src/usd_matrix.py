"""USD의 자리 계산을 손으로 해보고 맞는지 확인하기.
실행: python src/usd_matrix.py"""
import numpy as np
from pxr import Usd, UsdGeom, Gf

np.set_printoptions(precision=3, suppress=True)


def move(x, y, z):
    M = np.eye(4)
    M[3, :3] = x, y, z          # USD는 맨 아랫줄에 적어요
    return M


def turn_z(deg):
    a = np.radians(deg)
    M = np.eye(4)
    M[:2, :2] = [[np.cos(a), np.sin(a)],
                 [-np.sin(a), np.cos(a)]]
    return M


def usd(first, second):
    """같은 두 동작을 USD에게 시키기"""
    s = Usd.Stage.CreateInMemory()
    x = UsdGeom.Xform.Define(s, '/Robot')
    for op in (first, second):
        if op == 'move':
            x.AddTranslateOp().Set(Gf.Vec3d(2, 0, 0))
        else:
            x.AddRotateZOp().Set(90.0)
    return np.array(x.ComputeLocalToWorldTransform(0))


if __name__ == '__main__':
    p = np.array([1, 0, 0, 1])          # 로봇 코끝
    T, R = move(2, 0, 0), turn_z(90)
    print('돌고 나서 옮기기 p R T =', (p @ R @ T)[:3])
    print('  USD [옮기기, 돌리기] ', (p @ usd('move', 'turn'))[:3])
    print('옮기고 나서 돌기 p T R =', (p @ T @ R)[:3])
    print('  USD [돌리기, 옮기기] ', (p @ usd('turn', 'move'))[:3])
