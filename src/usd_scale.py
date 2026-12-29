"""로봇을 10% 키우면 무게와 돌리기 힘은 얼마나 늘까?
준비: pip install trimesh. 실행: python src/usd_scale.py"""
import numpy as np
import trimesh

SRC = 'mujoco_menagerie/unitree_go2/assets/base_4.obj'


def body(scale=1.0, density=1000.0):
    hull = trimesh.load(SRC, force='mesh').convex_hull
    hull.apply_scale(scale)
    hull.density = density
    return hull.mass, np.diag(hull.moment_inertia).max()


if __name__ == '__main__':
    m0, I0 = body()
    print(f'원래: {m0:.2f} kg, 돌리기 힘 {I0:.4f} kg·m²')
    for s in (1.1, 2.0, 100.0):
        m, I = body(s)
        print(f'{s:5.1f}배: 무게 {m / m0:,.2f}배, '
              f'돌리기 힘 {I / I0:,.2f}배')
