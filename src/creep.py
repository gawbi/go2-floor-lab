"""비탈에 세워두면 이 흙은 조금씩 흘러내려요.
실행: python src/creep.py"""
import math
import mujoco
from soil import Soil, FOOT_R
from check_soil import BALL


def creep(deg, mu=0.6):
    m = mujoco.MjModel.from_xml_string(BALL)
    m.opt.timestep = 0.001
    r = math.radians(deg)
    m.opt.gravity[:] = (9.81 * math.sin(r), 0,
                        -9.81 * math.cos(r))
    d = mujoco.MjData(m)
    d.qpos[2], soil = FOOT_R, Soil(7358, mu)
    while d.time < 4:
        d.xfrc_applied[1, :3] = soil.push(
            0, d.qpos[2] - FOOT_R, d.qvel[:3])
        mujoco.mj_step(m, d)
    return d.qvel[0]


if __name__ == '__main__':
    for deg in (2, 5, 10):
        rule = 0.1 * math.tan(math.radians(deg)) / 0.6
        print(f'{deg:2d}도: 식 {100 * rule:.1f} cm/s, '
              f'시뮬 {100 * creep(deg):.1f} cm/s')
