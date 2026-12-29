"""물리 엔진 속을 들여다보는 작은 실험 세 개
실행: python src/engine_lab.py"""
import math
import numpy as np
import mujoco

TOWER = '''
<mujoco>
  <option timestep="0.005" solver="PGS"
          iterations="{it}" tolerance="0"/>
  <worldbody>
    <geom type="plane" size="5 5 .1"/>
    {boxes}
  </worldbody>
</mujoco>'''
BOX = '''<body pos="0 0 {z}"><freejoint/>
<geom type="box" size=".1 .1 .1" mass="1"/>
</body>'''


def tower(iterations, n=8, seconds=3):
    """상자 8개를 쌓은 탑"""
    boxes = ''.join(
        BOX.format(z=.1 + .2 * i)
        for i in range(n))
    m = mujoco.MjModel.from_xml_string(
        TOWER.format(it=iterations, boxes=boxes))
    d = mujoco.MjData(m)
    path = []
    while d.time < seconds:
        mujoco.mj_step(m, d)
        path.append(d.qpos.reshape(n, 7).copy())
    return np.array(path)


def creep(impratio, seconds=10, deg=12):
    """마찰이 충분한 경사에서 조금씩 밀리는 거리"""
    m = mujoco.MjModel.from_xml_string(f'''
<mujoco>
  <option cone="elliptic" impratio="{impratio}"/>
  <worldbody>
    <geom type="plane" size="9 9 .1" friction=".6"/>
    <body pos="0 0 .1"><freejoint/>
      <geom type="box" size=".1 .1 .1" friction=".6"/>
    </body>
  </worldbody>
</mujoco>''')
    a = math.radians(deg)
    m.opt.gravity[:] = (9.81 * math.sin(a), 0,
                        -9.81 * math.cos(a))
    d = mujoco.MjData(m)
    while d.time < seconds:
        mujoco.mj_step(m, d)
    return 1000 * d.qpos[0]


def spring(method, dt=.02, seconds=6):
    """스프링에 매단 공: 계산 방법만 바꿔보기"""
    x, v, out = 1., 0., []
    for _ in range(int(seconds / dt)):
        if method == 'explicit':     # 위치 먼저
            x, v = x + dt * v, v - dt * 25 * x
        else:                        # 속도 먼저
            v -= dt * 25 * x
            x += dt * v
        out.append(x)
    return np.array(out)


if __name__ == '__main__':
    from walk import load, walk
    m = load()
    hits = []
    walk(m, 10, each=lambda s, d: hits.append(d.ncon))
    pairs = m.ngeom * (m.ngeom - 1) // 2
    print(f'모양 {m.ngeom}개, 가능한 쌍 {pairs:,}개, '
          f'실제로 닿은 곳 평균 {np.mean(hits):.1f}개')
    for it in (1, 5, 20):
        p = tower(it)
        top = p[-1, -1, 2]
        print(f'반복 {it:2d}번: 맨 위 상자 높이 '
              f'{top:.2f} m (정답 1.50)')
    for r in (1, 10, 100):
        print(f'impratio {r:3d}: 10초에 '
              f'{creep(r):.1f} mm 밀림')
    for k in ('explicit', 'implicit'):
        print(k, '6초 뒤 흔들림 크기',
              f'{np.abs(spring(k)[-60:]).max():.2f}')
