"""발을 원하는 곳에 놓으려면 관절을 몇 도로? 그리고 힘은 얼마나?
실행: python src/ik.py"""
import numpy as np
import mujoco
from fk import foot
from walk import load, Q0


def jacobian(q, h=1e-6):
    """관절을 아주 조금 움직이면 발이 얼마나 움직이나"""
    J = np.zeros((3, 3))
    for i in range(3):
        e = np.zeros(3)
        e[i] = h
        J[:, i] = (foot(*(q + e)) - foot(*(q - e))) / (2 * h)
    return J


def reach(goal, q, times=6):
    """모자란 만큼을 관절로 바꿔 고치기를 반복"""
    for k in range(times):
        miss = goal - foot(*q)
        print(f'  {k}번째: {1000 * np.linalg.norm(miss):9.4f} mm')
        q = q + np.linalg.solve(jacobian(q), miss)
    return q


if __name__ == '__main__':
    q = Q0[:3].copy()
    goal = foot(*q) + [0.08, 0.02, 0.05]
    print('발을 앞으로 8 cm, 옆으로 2 cm, 위로 5 cm')
    new = reach(goal, q)
    print('관절 각도', np.round(np.degrees(q)), '->',
          np.round(np.degrees(new)))

    J = jacobian(Q0[:3])
    m = load()
    d = mujoco.MjData(m)
    d.qpos[3], d.qpos[7:] = 1, Q0
    mujoco.mj_forward(m, d)
    big = np.zeros((3, m.nv))
    mujoco.mj_jacGeom(m, d, big, None, m.geom('FL').id)
    print('MuJoCo의 표와 제일 큰 차이',
          f'{np.abs(J - big[:, 6:9]).max():.1e}')
    push = np.array([0, 0, 15.2 * 9.81 / 4])
    print('발 하나가 버틸 때 관절 힘 (N·m)',
          np.round(-J.T @ push, 1))
