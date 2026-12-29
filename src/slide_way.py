"""상자를 똑바로 밀었는데 옆으로 휜다? 마찰의 모양 시험
실행: python src/slide_way.py"""
import numpy as np
import mujoco
from cone import BOX


def slide(cone, deg, speed=3.):
    """deg 쪽으로 툭 던지고 멈출 때까지 자리를 적기"""
    m = mujoco.MjModel.from_xml_string(BOX.format(cone=cone))
    d = mujoco.MjData(m)
    for _ in range(300):
        mujoco.mj_step(m, d)             # 먼저 가만히 앉히기
    d.qpos[:2] = 0
    a = np.radians(deg)
    d.qvel[:2] = speed * np.cos(a), speed * np.sin(a)
    path = [d.qpos[:2].copy()]
    for _ in range(1500):
        mujoco.mj_step(m, d)
        d.qvel[3:] = 0                   # 빙글 도는 건 막고
        path.append(d.qpos[:2].copy())
    return np.array(path)


if __name__ == '__main__':
    keep = {}
    for deg in (0, 10, 22.5, 35, 45):
        row = f'{deg:4.1f}도로 던지면: '
        for cone in ('pyramidal', 'elliptic'):
            p = slide(cone, deg)
            keep[f'{cone[0]}{deg:g}'] = p
            way = np.degrees(np.arctan2(p[-1, 1], p[-1, 0]))
            row += (f'{"네모" if cone[0] == "p" else "동그라미"} '
                    f'{np.hypot(*p[-1]):.2f} m, {way:4.1f}도 쪽   ')
        print(row)
    print(f'정답: {3**2 / 2 / .6 / 9.81:.2f} m, 던진 쪽 그대로')
    np.savez('results/slide_way.npz', **keep)
