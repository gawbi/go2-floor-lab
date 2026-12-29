"""줄을 비스듬히 당기면 마찰이 얼마나 틀리게 나올까?
실행: python src/pull_angle.py"""
import math
import mujoco
from slope_box import WORLD

MU = 0.6                       # 정답을 아는 바닥


def rule(deg):
    """식: 비스듬히 당길 때 재는 값"""
    a = math.radians(deg)
    return MU / (math.cos(a) + MU * math.sin(a))


def pull(deg):
    """시뮬: 힘을 천천히 키우다가 움직이는 순간"""
    m = mujoco.MjModel.from_xml_string(
        WORLD.format(mu=MU))
    m.opt.timestep = 0.001
    d = mujoco.MjData(m)
    mujoco.mj_step(m, d, 500)
    a, force = math.radians(deg), 0.0
    while d.qvel[0] < 0.02:         # 툭 움직이는 순간까지
        force += 0.002              # 1초에 2 N씩
        d.xfrc_applied[1, 0] = force * math.cos(a)
        d.xfrc_applied[1, 2] = force * math.sin(a)
        mujoco.mj_step(m, d)
    return force / 9.81             # 저울 값 / 무게


if __name__ == '__main__':
    print(f'진짜 마찰은 {MU}')
    for deg in (0, 10, 20, 30, 45):
        print(f'{deg:2d}도로 당기면: 식 {rule(deg):.2f}, '
              f'시뮬 {pull(deg):.2f}')
