"""조각내기를 도구에 맡기기: CoACD (pip install coacd)
실행: python src/auto_pieces.py"""
import time
import numpy as np
import coacd
from scipy.spatial import ConvexHull
from mesh_math import bucket, volume
from egg_test import pour


def triangles(faces):
    return np.array([[f[0], b, c] for f in faces
                     for b, c in zip(f[1:-1], f[2:])])


def split(p, faces, close):
    """close: 얼마나 딱 맞게 감쌀까. 작을수록 꼼꼼하다"""
    coacd.set_log_level('error')
    mesh = coacd.Mesh(p, triangles(faces))
    return [np.array(v) for v, _ in
            coacd.run_coacd(mesh, threshold=close, seed=0)]


if __name__ == '__main__':
    p, faces = bucket()
    real = volume(p, faces)
    for close in (.5, .1, .05):
        t = time.time()
        parts = split(p, faces, close)
        t = time.time() - t
        fat = sum(ConvexHull(v).volume for v in parts) / real
        print(f'꼼꼼함 {close:4.2f}: {len(parts):3d}조각, '
              f'부피는 진짜의 {fat:4.1f}배, '
              f'달걀 {pour(parts):2d}/30, {t:4.1f}초')
