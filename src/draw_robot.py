"""Go2를 직접 만든 래스터라이저로 그리기
먼저: gcc -O3 -shared -fPIC src/raster.c
      -o src/libraster.so -lm
실행: python src/draw_robot.py  -> robot.png"""
import ctypes as C
import os
import imageio.v2 as imageio
import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE = 'mujoco_menagerie/unitree_go2/scene.xml'
W, H = 960, 880


def triangles():
    """로봇의 보이는 모양을 삼각형으로 모으기"""
    m = mujoco.MjModel.from_xml_path(SCENE)
    d = mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m, d, 0)
    mujoco.mj_kinematics(m, d)
    out = []
    for g in range(m.ngeom):
        if m.geom_group[g] != 2:      # 부딪히는 모양은 빼기
            continue
        k = m.geom_dataid[g]
        if k < 0:
            continue
        a, n = m.mesh_vertadr[k], m.mesh_vertnum[k]
        b, c = m.mesh_faceadr[k], m.mesh_facenum[k]
        R = d.geom_xmat[g].reshape(3, 3)
        v = m.mesh_vert[a:a + n] @ R.T + d.geom_xpos[g]
        out.append(v[m.mesh_face[b:b + c]])
    return np.concatenate(out)


def camera(look, dist, turn, down, angle=30):
    """카메라의 위치와 오른쪽, 위, 앞 방향"""
    a, e = np.radians(turn), np.radians(down)
    front = np.array([np.cos(e) * np.cos(a),
                      np.cos(e) * np.sin(a), np.sin(e)])
    right = np.cross(front, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, front)
    return (look - dist * front, right, up, front,
            np.tan(np.radians(angle) / 2))


def main():
    tri = triangles()
    eye, right, up, front, wide = camera(
        np.array([.03, 0, .2]), 1.9, 60, -16)

    # 1. 점이 화면 어디에 찍히나
    p = tri.reshape(-1, 3) - eye
    far = p @ front
    x = (p @ right / (far * wide * W / H) + 1) * W / 2
    y = (1 - p @ up / (far * wide)) * H / 2
    pts = np.stack([x, y, far], 1).astype('f4')
    pts = np.ascontiguousarray(pts)

    # 2. 삼각형을 화소로 칠하기
    depth = np.full((H, W), 1e9, 'f4')
    who = np.full((H, W), -1, 'i4')
    a, b = np.zeros((2, H, W), 'f4')
    lib = C.CDLL(os.path.join(HERE, 'libraster.so'))
    q = lambda z: z.ctypes.data_as(C.c_void_p)
    lib.raster(q(pts), len(tri), W, H,
               q(depth), q(who), q(a), q(b))

    # 3. 빛: 표면의 방향과 해의 방향을 내적
    n = np.cross(tri[:, 1] - tri[:, 0],
                 tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    sun = np.array([-.45, -.5, .62])
    sun /= np.linalg.norm(sun)
    light = .3 + .7 * np.clip(n @ sun, 0, 1)
    img = np.full((H, W), 240, np.uint8)
    img[who >= 0] = 230 * light[who[who >= 0]]
    imageio.imwrite('robot.png', img)
    print(f'삼각형 {len(tri):,}개로 robot.png를 그렸어요')


if __name__ == '__main__':
    main()
