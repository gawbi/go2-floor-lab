"""미끄러지다 멈추는 거리. 식과 시뮬레이터를 비교해요.
실행: python src/stop.py"""
import mujoco
from slope_box import WORLD


def slide_stop(mu, v, kg, tell):
    """속도 v로 밀린 상자가 멈출 때까지 간 거리"""
    text = WORLD.format(mu=mu)
    m = mujoco.MjModel.from_xml_string(text)
    m.opt.timestep = 0.0005
    d = mujoco.MjData(m)
    m.body_mass[1] *= kg          # 1 kg을 kg배로
    m.body_inertia[1] *= kg
    if tell:                      # 무게가 바뀌었다고 알리기
        mujoco.mj_setConst(m, d)
    mujoco.mj_step(m, d, 400)     # 바닥에 자리 잡기
    d.qvel[0], start = v, d.qpos[0]
    while abs(d.qvel[0]) > 1e-3 and d.time < 20:
        mujoco.mj_step(m, d)
    return 100 * (d.qpos[0] - start)


if __name__ == '__main__':
    for mu, v, kg in ((0.5, 1, 1), (0.5, 2, 1),
                      (0.1, 1, 1), (0.1, 1, 10)):
        rule = 100 * v * v / (2 * mu * 9.81)
        print(f'마찰 {mu}, 초속 {v} m, {kg:2d} kg: '
              f'식 {rule:4.1f} cm, '
              f'시뮬 {slide_stop(mu, v, kg, False):4.1f} cm, '
              f'알린 뒤 {slide_stop(mu, v, kg, True):4.1f} cm')
