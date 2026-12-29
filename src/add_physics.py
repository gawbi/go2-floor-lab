"""블렌더에서 온 양동이에 물리 붙이기
모양 파일은 그대로 두고, 새 파일에서 불러와요
실행: python src/add_physics.py"""
import math
import numpy as np
from pxr import Usd, UsdGeom, UsdPhysics, Vt

R0, R1, H, THICK = .13, .1625, .28, .008
PIECES = 16


def wall(k):
    """벽을 세로로 16등분한 k번째 조각의 점 8개"""
    a = 2 * math.pi * k / PIECES
    b = 2 * math.pi * (k + 1) / PIECES
    return np.array([
        ((r - t) * math.cos(s),
         (r - t) * math.sin(s), z)
        for r, z in ((R0, 0), (R1, H))
        for t in (0, THICK) for s in (a, b)])


def floor():
    """바닥판의 점들"""
    a = np.arange(PIECES) * 2 * math.pi / PIECES
    return np.array([
        (R0 * math.cos(s), R0 * math.sin(s), z)
        for z in (0, THICK) for s in a])


def add_shape(stage, path, points):
    """보이지 않는 부딪힘 조각 하나"""
    from scipy.spatial import ConvexHull
    f = ConvexHull(points).simplices
    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(
        points.astype('f')))
    m.CreateFaceVertexCountsAttr([3] * len(f))
    m.CreateFaceVertexIndicesAttr(
        Vt.IntArray.FromNumpy(
            f.reshape(-1).astype('i')))
    m.CreatePurposeAttr('guide')
    UsdPhysics.CollisionAPI.Apply(m.GetPrim())
    c = UsdPhysics.MeshCollisionAPI.Apply(
        m.GetPrim())
    c.CreateApproximationAttr('convexHull')


def main():
    s = Usd.Stage.CreateNew('usd/bucket.usda')
    UsdGeom.SetStageUpAxis(s, 'Z')
    UsdGeom.SetStageMetersPerUnit(s, 1.0)
    b = s.DefinePrim('/Bucket', 'Xform')
    s.SetDefaultPrim(b)

    # 1. 보이는 모양은 블렌더 파일을 빌려온다
    b.GetReferences().AddReference(
        'bucket_look.usda')

    # 2. 움직이는 물체, 무게는 직접 적는다
    UsdPhysics.RigidBodyAPI.Apply(b)
    mass = UsdPhysics.MassAPI.Apply(b)
    mass.CreateMassAttr(1.2)

    # 3. 부딪히는 모양: 벽 16조각 + 바닥
    for k in range(PIECES):
        add_shape(s, f'/Bucket/Hit/Wall{k}',
                  wall(k))
    add_shape(s, '/Bucket/Hit/Floor', floor())
    s.Save()


if __name__ == '__main__':
    main()
    print('usd/bucket.usda 저장')
