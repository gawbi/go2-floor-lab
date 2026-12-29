"""MuJoCo의 바닥은 사실 아주 센 스프링이에요. 얼마나 들어갈까?
실행: python src/soft_floor.py"""
import mujoco


def sink(tc, mass=3.8):
    """발 하나가 받치는 무게를 올려놓고 들어간 깊이 (mm)"""
    m = mujoco.MjModel.from_xml_string(f'''<mujoco>
      <option timestep="0.001"/><worldbody>
      <geom type="plane" size="1 1 .1" solref="{tc} 1"/>
      <body pos="0 0 .022"><freejoint/>
        <geom type="sphere" size=".022" mass="{mass}"
              solref="{tc} 1"/></body>
      </worldbody></mujoco>''')
    d = mujoco.MjData(m)
    for _ in range(3000):
        mujoco.mj_step(m, d)
    return 1000 * (0.022 - d.qpos[2])


if __name__ == '__main__':
    for tc in (0.005, 0.01, 0.02, 0.04, 0.08):
        a, b = sink(tc), sink(tc, 7.6)
        print(f'시간 {1000 * tc:3.0f} ms: {a:6.3f} mm, '
              f'두 배 무거우면 {b:6.3f} mm')
