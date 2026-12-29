"""카메라의 한계 세 가지를 숫자로: 깊이, 흔들림, 대충 그리기.
실행: python src/camera_limits.py"""
import numpy as np


def depth_step(z, near, far=1000.0, bits=24):
    """거리 z에서 구별할 수 있는 제일 작은 차이 (m)"""
    full = 1 / near - 1 / far
    d = (1 / near - 1 / z) / full            # 0~1로 저장되는 값
    d2 = d + 1 / 2 ** bits                   # 바로 다음 눈금
    return 1 / (1 / near - d2 * full) - z


def smear(speed, shutter, z, f=554.0):
    """찍는 동안 물건이 사진에서 번지는 길이 (점)"""
    return f * speed * shutter / z


def far_enough(error, f=554.0, pixels=1.0):
    """모양이 error(m)만큼 틀려도 티 안 나는 거리"""
    return f * error / pixels


if __name__ == '__main__':
    for near in (0.1, 0.001, 0.0001):
        print(f'제일 가까운 거리 {near} m: 10 m 앞에서 '
              f'{1000 * depth_step(10, near):7.2f} mm까지 구별')
    for ms in (1, 10, 30):
        print(f'셔터 {ms:2d} ms: 0.5 m 앞 바닥이 '
              f'{smear(1.0, ms / 1000, 0.5):4.1f}점 번짐')
    for cm in (0.5, 2, 5):
        print(f'{cm} cm 틀린 모양: '
              f'{far_enough(cm / 100):4.1f} m부터 티 안 남')
