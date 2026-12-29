"""마찰이 진짜 먹혔는지, 답을 아는 문제로 확인해요.   실행: python src/slope_box.py"""
import math
import mujoco

WORLD = '''
<mujoco>
  <worldbody>
    <geom type="plane" size="9 9 .1" friction="{mu}"/>
    <body pos="0 0 .1">
      <freejoint/>
      <geom type="box" size=".1 .1 .1" mass="1" friction="{mu}"/>
    </body>
  </worldbody>
</mujoco>'''


def slide(mu, deg=20, seconds=2):
    """기울기 deg도에서 seconds초 동안 미끄러진 거리 (m)."""
    m = mujoco.MjModel.from_xml_string(WORLD.format(mu=mu))
    a = math.radians(deg)
    m.opt.gravity[:] = 9.81 * math.sin(a), 0, -9.81 * math.cos(a)
    d = mujoco.MjData(m)
    while d.time < seconds:
        mujoco.mj_step(m, d)
    return d.qpos[0]


if __name__ == '__main__':
    print(f'미끄러지기 시작하는 마찰 = tan(20도) = {math.tan(math.radians(20)):.2f}')
    for mu in (0.30, 0.45):
        x = slide(mu)
        print(f'마찰 {mu:.2f}: {x:.2f} m 이동  ->', '미끄러짐' if x > .05 else '버팀')
