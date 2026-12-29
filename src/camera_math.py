"""이 카메라로 달걀이 몇 m까지 보일까?
실행: python src/camera_math.py"""
import numpy as np


def focal(width, fov):
    """가로 점 수와 보이는 각도 -> 초점 거리(점 단위)"""
    return width / (2 * np.tan(np.radians(fov) / 2))


def project(p, f, cx, cy):
    """카메라 앞의 점 (오른쪽, 아래, 앞) -> 사진 속 자리"""
    x, y, z = p
    return f * x / z + cx, f * y / z + cy


def unproject(u, v, depth, f, cx, cy):
    """사진 속 자리 + 거리 -> 다시 세상의 점"""
    return ((u - cx) * depth / f,
            (v - cy) * depth / f, depth)


if __name__ == '__main__':
    f = focal(640, 60)
    print(f'초점 거리 {f:.1f}점')
    for z in (1, 2, 5, 10):
        print(f'{z:2d} m 앞의 달걀(5 cm): '
              f'{f * 0.05 / z:5.1f}점')
    p = (0.3, 0.2, 2.0)
    u, v = project(p, f, 320, 240)
    print(f'세상 {p} -> 사진 ({u:.1f}, {v:.1f})')
    print('다시 세상으로:',
          np.round(unproject(u, v, 2.0, f, 320, 240), 3))
    for w in (640, 1280, 1920):
        far = focal(w, 60) * 0.05 / 10
        print(f'가로 {w}점이면 10점 크기로 {far:.1f} m까지')
