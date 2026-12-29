"""광선을 쏘아서 Go2 그리기
먼저: gcc -O3 -march=native -ffast-math -shared
      -fPIC src/trace.c -o src/libtrace.so -lm
실행: python src/trace.py --rays 4 --wet 1"""
import argparse
import ctypes as C
import os
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F3 = C.c_float * 3


class Scene(C.Structure):
    _fields_ = [
        ('cam', C.c_float * 13), ('sun', F3),
        ('sun_col', F3), ('sky_top', F3),
        ('sky_low', F3), ('ground', F3),
        ('wet', C.c_float), ('bump', C.c_float),
        ('exposure', C.c_float)]


lib = C.CDLL(os.path.join(HERE, 'libtrace.so'))
lib.height.restype = C.c_float
ptr = lambda a: a.ctypes.data_as(C.c_void_p)


def load(tri, nor, mat):
    """삼각형, 법선, 재질 번호를 넘기기"""
    tri = np.ascontiguousarray(tri, 'f4')
    nor = np.ascontiguousarray(nor, 'f4')
    mat = np.ascontiguousarray(mat, 'i4')
    lib.scene(ptr(tri), ptr(nor), ptr(mat), len(mat))


def draw(W, H, s, mats, spp=16, bounce=4, shadow=1,
         acc=None, start=0):
    """광선을 화소마다 spp번 쏘기"""
    if acc is None:
        acc = np.zeros((H, W, 3), 'f4')
    m = np.ascontiguousarray(mats, 'f4')
    lib.render(W, H, C.byref(s), ptr(m), len(m), spp,
               start, bounce, shadow, ptr(acc))
    return acc


def photo(acc, spp, exposure=1.):
    """밝기를 화면 색으로 바꾸기"""
    x = acc / spp * exposure
    x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14)
    x = np.clip(x, 0, 1) ** (1 / 2.2)
    return (x * 255 + .5).astype(np.uint8)


def robot():
    """로봇의 보이는 모양: 삼각형, 법선, 재질"""
    import mujoco
    from draw_robot import SCENE
    m = mujoco.MjModel.from_xml_path(SCENE)
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, 0)
    mujoco.mj_kinematics(m, d)
    tri, mat = [], []
    for g in range(m.ngeom):
        k = m.geom_dataid[g]
        if m.geom_group[g] != 2 or k < 0:
            continue
        a, n = m.mesh_vertadr[k], m.mesh_vertnum[k]
        b, c = m.mesh_faceadr[k], m.mesh_facenum[k]
        R = d.geom_xmat[g].reshape(3, 3)
        v = m.mesh_vert[a:a + n] @ R.T + d.geom_xpos[g]
        tri.append(v[m.mesh_face[b:b + c]])
        dark = m.mat_rgba[m.geom_matid[g]][:3].mean() < .5
        mat.append(np.full(c, int(dark)))
    tri, mat = np.concatenate(tri), np.concatenate(mat)
    n = np.cross(tri[:, 1] - tri[:, 0],
                 tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return (tri.reshape(-1, 9),
            np.repeat(n[:, None], 3, 1).reshape(-1, 9), mat)


if __name__ == '__main__':
    import imageio.v2 as imageio
    from draw_robot import camera
    p = argparse.ArgumentParser()
    p.add_argument('--rays', type=int, default=4)
    p.add_argument('--wet', type=float, default=1.)
    a = p.parse_args()
    s = Scene()
    eye, right, up, front, wide = camera(
        np.array([.03, 0, .18]), 1.9, 60, -16)
    s.cam[:] = [float(v) for v in
                [*eye, *right, *up, *front, wide]]
    sun = np.array([-.45, -.5, .62])
    s.sun[:] = [float(v) for v in
                sun / np.linalg.norm(sun)]
    s.sun_col[:] = 3.2, 3.0, 2.7
    s.sky_top[:] = .30, .48, .80
    s.sky_low[:] = .78, .84, .90
    s.ground[:] = .30, .205, .13    # 흙색
    s.wet, s.bump = a.wet, .55
    load(*robot())
    # 재질: 색 세 개, 거칠기, 금속
    look = [[.62, .62, .60, .28, 0], [.08, .08, .08, .5, 0]]
    t = time.time()
    acc = draw(720, 660, s, look, a.rays)
    imageio.imwrite('trace.png', photo(acc, a.rays, .6))
    print(f'광선 {a.rays}개, {time.time() - t:.1f}초, '
          'trace.png를 그렸어요')
