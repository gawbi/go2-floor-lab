"""로봇 전체의 운동 방정식이 정말 맞는지 확인하기.
실행: python src/robot_eq.py"""
import numpy as np
import mujoco
from walk import load, walk


def check(m, d):
    """무게표 x 가속도 = 모터 + 바닥이 미는 힘 - 쏠리는 힘"""
    mujoco.mj_forward(m, d)
    M = np.zeros((m.nv, m.nv))
    mujoco.mj_fullM(m, d, M)               # 무게표
    left = M @ d.qacc
    right = (d.qfrc_actuator + d.qfrc_passive
             + d.qfrc_constraint - d.qfrc_bias)
    return M, np.abs(left - right).max()


if __name__ == '__main__':
    m = load()
    d = walk(m, 3)
    M, gap = check(m, d)
    print(f'무게표 크기 {M.shape}, 0이 아닌 칸 '
          f'{100 * (np.abs(M) > 1e-9).mean():.0f}%')
    print(f'몸 전체 무게 {M[0, 0]:.1f} kg')
    print(f'무릎이 느끼는 무게감 {M[8, 8]:.3f} kg·m² '
          f'(그중 모터 {m.dof_armature[8]:.1f})')
    print(f'식의 왼쪽과 오른쪽 차이 {gap:.1e}')
    up = d.qfrc_constraint[2]
    print(f'바닥이 몸을 미는 힘 {up:.0f} N, '
          f'몸무게 {m.body_subtreemass[1] * 9.81:.0f} N')
