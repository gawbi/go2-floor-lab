"""휘는 로봇을 한 줄로 똑바로 걷게 해요.
실행: python src/straight.py"""
import numpy as np
from walk import load, walk


def yaw(d):
    """지금 보는 방향 (라디안, 왼쪽이 +)"""
    w, x, y, z = d.qpos[3:7]
    return np.arctan2(2 * (w * z + x * y),
                      1 - 2 * (y * y + z * z))


def run(k, speed=1.0, seconds=20):
    cmd = [speed, 0, 0]        # 앞, 옆, 도는 속도
    path = []

    def fix(step, d):
        cmd[2] = -k * yaw(d)   # 틀어진 만큼 되돌리기
        path.append(d.qpos[:2].copy())
    d = walk(load(), seconds, cmd, each=fix)
    return d, np.array(path)


if __name__ == '__main__':
    for name, k in (('그냥', 0), ('한 줄 추가', 1.0)):
        d, path = run(k)
        print(f'{name}: 앞으로 {d.qpos[0]:.1f} m, '
              f'옆으로 {d.qpos[1]:+.1f} m, '
              f'방향 {np.degrees(yaw(d)):+.0f}도')
