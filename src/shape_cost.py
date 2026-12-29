"""부딪히는 모양이 복잡하면 얼마나 느려질까?
실행: python src/shape_cost.py"""
import time
import numpy as np
import mujoco

rng = np.random.default_rng(0)


def stone(points):
    """울퉁불퉁한 돌: 점 개수로 복잡함을 정해요"""
    v = rng.normal(size=(points, 3))
    v = 0.05 * v / np.linalg.norm(v, axis=1)[:, None]
    return ' '.join(f'{q:.4f}' for q in v.ravel())


def pile(shape, asset='', n=60):
    """60개를 와르르 쏟고, 한 번 계산하는 시간 재기"""
    body = ''.join(
        f'<body pos="{x:.3f} {y:.3f} {0.1 + 0.06 * i:.3f}">'
        f'<freejoint/>{shape}</body>'
        for i, (x, y) in enumerate(rng.uniform(-.1, .1, (n, 2))))
    m = mujoco.MjModel.from_xml_string(f'''<mujoco>
      <asset>{asset}</asset><worldbody>
      <geom type="plane" size="1 1 .1"/>
      <geom type="box" size=".3 .01 .2" pos="0 .2 .2"/>
      <geom type="box" size=".3 .01 .2" pos="0 -.2 .2"/>
      <geom type="box" size=".01 .2 .2" pos=".2 0 .2"/>
      <geom type="box" size=".01 .2 .2" pos="-.2 0 .2"/>
      {body}</worldbody></mujoco>''')
    d = mujoco.MjData(m)
    for _ in range(1000):            # 쌓일 때까지
        mujoco.mj_step(m, d)
    for t in d.timer:
        t.duration = 0
    t = time.process_time()
    for _ in range(300):
        mujoco.mj_step(m, d)
    return 1000 * (time.process_time() - t) / 300, d.ncon


if __name__ == '__main__':
    ways = [('공', '<geom type="sphere" size=".05"/>', '')]
    ways += [('상자', '<geom type="box" size=".04 .04 .04"/>', '')]
    for n in (32, 64, 256, 1024):
        ways.append((f'껍데기 {n}점',
                     '<geom type="mesh" mesh="s"/>',
                     f'<mesh name="s" vertex="{stone(n)}"/>'))
    for name, shape, asset in ways:
        ms, con = pile(shape, asset)
        print(f'{name:9s} 한 번에 {ms:5.2f} ms, 닿은 곳 {con}개')
