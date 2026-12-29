"""물방울 세상에 발 디딜 바닥 만들기: 점구름 -> 높이표 -> 물리
실행: python src/splat_floor.py"""
import numpy as np
import mujoco

N, SIZE = 60, 3.0                          # 칸 60 x 60, 3 m 마당
CELL = SIZE / N


def hill(x, y):
    """진짜 땅: 완만한 언덕과 밭고랑"""
    return .10 * np.sin(1.3 * x) * np.cos(1.1 * y) + .03 * np.sin(9 * x)


def drops(rng, n=60000):
    """사진으로 만든 물방울의 가운데 점들. 3%는 허공에 뜬 가짜"""
    x, y = rng.uniform(0, SIZE, (2, n))
    z = hill(x, y) + rng.normal(0, .01, n)
    ghost = rng.random(n) < .03
    z[ghost] += rng.uniform(.1, 1.2, ghost.sum())
    return x, y, z


def table(x, y, z, how):
    """칸마다 높이 하나로 줄이기"""
    i = (x / CELL).astype(int) * N + (y / CELL).astype(int)
    order = np.argsort(i)
    cut = np.searchsorted(i[order], np.arange(N * N + 1))
    return np.array([how(z[order[a:b]]) for a, b in
                     zip(cut[:-1], cut[1:])]).reshape(N, N)


def world(h):
    """높이표를 바닥으로 깔고 공 하나 올려두기"""
    low, top = h.min(), h.max() - h.min()
    m = mujoco.MjModel.from_xml_string(f'''<mujoco><asset>
      <hfield name="f" nrow="{N}" ncol="{N}"
        size="{SIZE / 2} {SIZE / 2} {top} .1"/></asset><worldbody>
      <geom type="hfield" hfield="f" pos="{SIZE / 2} {SIZE / 2} {low}"
        friction="1 .1 .1"/>
      <body pos="1.5 1.5 .6"><freejoint/>
      <geom size=".05" mass=".2" friction="1 .1 .1"/></body>
      </worldbody></mujoco>''')
    m.hfield_data[:] = ((h - low) / top).T.ravel()
    return m


if __name__ == '__main__':
    x, y, z = drops(np.random.default_rng(0))
    g = (np.arange(N) + .5) * CELL
    truth = hill(*np.meshgrid(g, g, indexing='ij'))
    keep = {}
    for name, how in (('평균', np.mean), ('제일 높은 점', np.max),
                      ('가운데 값', np.median)):
        h = table(x, y, z, how)
        e = 1000 * np.abs(h - truth)
        keep[name] = h
        print(f'{name:7s}: 땅이 평균 {e.mean():5.1f} mm, 심하면 '
              f'{np.quantile(e, .99):5.0f} mm 틀림')
    m = world(keep['가운데 값'])
    d = mujoco.MjData(m)
    for _ in range(300):
        mujoco.mj_step(m, d)
    print(f'공: 0.6 m에서 떨어져 높이 {d.qpos[2]:.3f} m에 있음 '
          f'(그 자리 땅 {hill(d.qpos[0], d.qpos[1]):+.3f} m + 반지름 0.05)')
    np.savez('results/splat_floor.npz', truth=truth, x=x[:4000], y=y[:4000],
             z=z[:4000], mean=keep['평균'], high=keep['제일 높은 점'],
             mid=keep['가운데 값'])
