"""마찰은 정말 모든 방향으로 똑같이 버틸까?
상자를 여러 방향으로 밀어 미끄러지는 힘을 재요
실행: python src/cone.py"""
import numpy as np
import mujoco

BOX = '''
<mujoco>
  <option cone="{cone}" impratio="10" timestep=".001"/>
  <worldbody>
    <geom type="plane" size="9 9 .1" friction=".6"/>
    <body pos="0 0 .1"><freejoint/>
      <geom type="box" size=".1 .1 .1" mass="1"
            friction=".6"/>
    </body>
  </worldbody>
</mujoco>'''


def limit(cone, deg):
    """이 방향으로 얼마나 밀어야 미끄러지나"""
    m = mujoco.MjModel.from_xml_string(
        BOX.format(cone=cone))
    way = np.array([np.cos(np.radians(deg)),
                    np.sin(np.radians(deg)), 0])
    lo, hi = 0., 12.
    for _ in range(9):             # 반씩 좁혀가기
        F = (lo + hi) / 2
        d = mujoco.MjData(m)
        for _ in range(1500):      # 바닥 높이에서 밀기
            d.xfrc_applied[1, :3] = F * way
            d.xfrc_applied[1, 3:] = np.cross(
                [0, 0, -.1], F * way)
            mujoco.mj_step(m, d)
        slid = np.hypot(*d.qpos[:2]) > .02
        lo, hi = (lo, F) if slid else (F, hi)
    return (lo + hi) / 2


if __name__ == '__main__':
    A = np.arange(0, 91, 7.5)
    out = {}
    for cone in ('pyramidal', 'elliptic'):
        out[cone] = [limit(cone, a) for a in A]
        print(cone, '앞으로', f'{out[cone][0]:.1f} N,',
              '대각선으로', f'{out[cone][6]:.1f} N')
    print('정답은 어느 쪽으로든',
          f'{.6 * 9.81:.1f} N')
    np.savez('results/cone.npz', deg=A, **out)
