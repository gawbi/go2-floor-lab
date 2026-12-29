"""발은 지금 어디에 있을까? 변환 행렬을 이어서 구하고
MuJoCo의 답과 비교해요.   실행: python src/fk.py"""
import numpy as np
import mujoco
from walk import load, Q0


def move(x, y, z):
    """옮기기"""
    T = np.eye(4)
    T[:3, 3] = [x, y, z]
    return T


def turn(axis, angle):
    """돌리기 (축: x, y, z)"""
    c, s = np.cos(angle), np.sin(angle)
    i = 'xyz'.index(axis)
    a, b = [(1, 2), (2, 0), (0, 1)][i]
    T = np.eye(4)
    T[a, a] = T[b, b] = c
    T[a, b], T[b, a] = -s, s
    return T


def foot(hip, thigh, knee):
    """몸통에서 앞왼발까지 차례로 이어요"""
    T = move(.1934, .0465, 0)     # 엉덩이까지
    T = T @ turn('x', hip)
    T = T @ move(0, .0955, 0)     # 허벅지까지
    T = T @ turn('y', thigh)
    T = T @ move(0, 0, -.213)     # 무릎까지
    T = T @ turn('y', knee)
    T = T @ move(-.002, 0, -.213) # 발까지
    return T[:3, 3]


if __name__ == '__main__':
    m = load()
    d = mujoco.MjData(m)
    for q in (Q0[:3], (0.3, 1.1, -2.0)):
        d.qpos[:] = 0
        d.qpos[3] = 1
        d.qpos[7:10] = q
        mujoco.mj_kinematics(m, d)
        print('각도', np.round(q, 2))
        print('  내 계산 ', np.round(foot(*q), 4))
        print('  MuJoCo ', np.round(d.geom('FL').xpos, 4))
