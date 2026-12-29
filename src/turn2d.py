"""돌리기를 손으로: 세상 기준과 몸 기준 오가기.
실행: python src/turn2d.py"""
import numpy as np
import mujoco
from walk import to_body


def turn(deg):
    """왼쪽으로 deg도 돌리는 표 (3 x 3)"""
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0],
                     [s, c, 0],
                     [0, 0, 1]])


if __name__ == '__main__':
    np.set_printoptions(precision=3, suppress=True)
    R = turn(30)
    print('몸 앞 1 m는 세상에서  ', R @ [1, 0, 0])
    v = np.array([0.5, 0, 0])            # 세상 기준 속도
    print('세상 속도를 몸 기준으로', R.T @ v)
    q = np.zeros(4)
    mujoco.mju_axisAngle2Quat(q, np.array([0, 0, 1.0]),
                              np.radians(30))
    print('  1편의 to_body 답    ', to_body(q, v))
    print('R을 눕혀 곱하면', '1' if np.allclose(
        R.T @ R, np.eye(3)) else '?', '(되돌리기 = 눕히기)')
