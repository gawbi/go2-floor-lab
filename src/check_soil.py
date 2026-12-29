"""바닥 검사 5개: 로봇 없이, 발 하나(무게 7.5 kg)로 먼저 확인해요."""
import numpy as np, mujoco
from soil import Soil, FOOT_R

BALL = '''
<mujoco>
  <worldbody>
    <body name="foot">
      <freejoint/>
      <geom type="sphere" size="0.022" mass="7.5"/>
    </body>
  </worldbody>
</mujoco>'''


def drop(soil, height=0.0, dt=0.0025, seconds=2, slowly=False):
    """발을 height에서 놓고, 맨 아래 높이를 기록해요."""
    m = mujoco.MjModel.from_xml_string(BALL)
    m.opt.timestep = dt
    d = mujoco.MjData(m)
    d.qpos[2] = height + FOOT_R
    path = []
    while d.time < seconds:
        if slowly:                          # 무게를 천천히 올려요
            m.opt.gravity[2] = -9.81 * min(1, d.time)
        f = soil.push(0, d.qpos[2] - FOOT_R, d.qvel[:3])
        d.xfrc_applied[1, :3] = f
        mujoco.mj_step(m, d)
        path.append(d.qpos[2] - FOOT_R)
    return np.array(path)


if __name__ == '__main__':
    k = 7.5 * 9.81 / 0.010                  # 7.5 kg에 10 mm 꺼지는 흙
    a = -drop(Soil(k), slowly=True)[-1] * 1000
    print(f'1. 천천히 누르기: {a:.1f} mm (정답 10.0)')
    p = drop(Soil(k), 0.05)
    top = p[p.argmin():].max() * 1000
    print(f'2. 5 cm에서 떨어뜨리기: {-top:.0f} mm 박힌 채 멈춤')
    p = drop(Soil(k, memory=False, c=0), 0.05)
    top = p[p.argmin():].max() * 1000
    print(f'   기억이 없으면(트램펄린): {top:.0f} mm까지 튐')
    a = -drop(Soil(k * 100), slowly=True)[-1] * 1000
    print(f'3. 100배 단단하게: {a:.2f} mm (콘크리트처럼 0에 가까움)')
    a, b = (-drop(Soil(k), 0.05, dt)[-1] * 1000 for dt in (.0025, .00125))
    print(f'4. 계산 간격 절반: {a:.1f} mm -> {b:.1f} mm')
    print(f'5. 땅 위에서의 힘: {Soil(k).push(0, 0.001, np.zeros(3))}')
