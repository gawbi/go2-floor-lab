"""컵에 공을 떨어뜨려요. 부딪히는 모양에 따라 결과가 달라져요.
실행: python src/cup.py"""
import numpy as np
import mujoco

R, H, T = 0.045, 0.10, 0.005      # 컵 반지름, 높이, 두께


def ring(n):
    """벽을 상자 n개로 나눠 둘러 세우기"""
    out = f'<geom type="cylinder" size="{R} {T}" pos="0 0 {T}"/>'
    for i in range(n):
        a = 2 * np.pi * i / n
        x, y = R * np.cos(a), R * np.sin(a)
        w = np.pi * R / n
        out += (f'<geom type="box" size="{T} {w} {H / 2}" '
                f'pos="{x} {y} {H / 2}" '
                f'euler="0 0 {np.degrees(a)}"/>')
    return out


HULL = f'<geom type="cylinder" size="{R} {H / 2}" pos="0 0 {H / 2}"/>'


def drop(cup):
    m = mujoco.MjModel.from_xml_string(f'''<mujoco>
      <option timestep="0.002"/>
      <worldbody><geom type="plane" size="1 1 .1"/>{cup}
      <body pos="0.01 0 0.25"><freejoint/>
        <geom type="sphere" size="0.02" mass="0.03"/>
      </body></worldbody></mujoco>''')
    d = mujoco.MjData(m)
    for _ in range(1500):
        mujoco.mj_step(m, d)
    return d.qpos[:3].copy()


if __name__ == '__main__':
    for name, cup in (('껍데기 하나', HULL),
                      ('조각 6개', ring(6)),
                      ('조각 16개', ring(16))):
        x, y, z = drop(cup)
        where = ('컵 안' if z < H / 2 and np.hypot(x, y) < R
                 else '컵 밖')
        print(f'{name}: 공의 높이 {100 * z:.1f} cm, '
              f'가운데에서 {100 * np.hypot(x, y):.1f} cm → {where}')
