"""3D 모델을 시뮬레이션용 에셋으로 바꾸기
모양 줄이기 -> 충돌 모양 -> 무게와 마찰 -> 검사"""
import numpy as np
import trimesh
import fast_simplification as fs
from pxr import Usd, UsdGeom, UsdPhysics, Vt

SRC = 'mujoco_menagerie/unitree_go2/assets/base_4.obj'


def add_mesh(stage, path, v, f):
    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(
        Vt.Vec3fArray.FromNumpy(v.astype('f')))
    m.CreateFaceVertexCountsAttr([3] * len(f))
    m.CreateFaceVertexIndicesAttr(
        Vt.IntArray.FromNumpy(f.reshape(-1).astype('i')))
    return m


def main():
    full = trimesh.load(SRC, force='mesh')
    # 겹쳐 있는 점 붙이기. 안 하면 줄일 때 찢어진다
    full.merge_vertices(merge_tex=True,
                        merge_norm=True)

    # 1. 보이는 모양: 삼각형을 10분의 1로
    v, f = fs.simplify(
        full.vertices.astype('f'),
        full.faces.astype('i4'), 0.9)

    # 2. 부딪히는 모양: 겉을 감싸는 껍데기
    hull = trimesh.Trimesh(v, f).convex_hull

    # 3. USD로 저장하고 물리 붙이기
    s = Usd.Stage.CreateNew('usd/go2_body.usda')
    UsdGeom.SetStageUpAxis(s, 'Z')
    UsdGeom.SetStageMetersPerUnit(s, 1.0)
    body = UsdGeom.Xform.Define(s, '/Body')
    s.SetDefaultPrim(body.GetPrim())
    UsdPhysics.RigidBodyAPI.Apply(body.GetPrim())
    mass = UsdPhysics.MassAPI.Apply(body.GetPrim())
    mass.CreateMassAttr(6.92)

    add_mesh(s, '/Body/Look', v, f)
    c = add_mesh(s, '/Body/Collision',
                 hull.vertices, hull.faces)
    c.CreatePurposeAttr('guide')     # 화면엔 숨김
    UsdPhysics.CollisionAPI.Apply(c.GetPrim())
    s.Save()

    print(f'원본        삼각형 {len(full.faces):,}개')
    print(f'보이는 모양 삼각형 {len(f):,}개')
    print(f'충돌 모양   삼각형 {len(hull.faces):,}개')


if __name__ == '__main__':
    main()
