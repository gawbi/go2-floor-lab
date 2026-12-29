"""마찰 두 개를 어떻게 섞을까? 규칙만 바꿔보기
실행: python src/fricmix.py
(average, multiply는 고친 엔진에서만 돌아가요)"""
import math
import numpy as np
import mujoco
from walk import load, FEET
from score import run_once, passed

RULES = ['max', 'average', 'geometric',
         'min', 'multiply']
FOOT, FLOOR = .2, .8
N = 40


def slope(rule, deg=24, seconds=2):
    """경사에 놓은 상자가 미끄러진 거리 (m)"""
    m = mujoco.MjModel.from_xml_string(f'''
<mujoco>
  <option fricmix="{rule}" cone="elliptic"
          impratio="100"/>
  <worldbody>
    <geom type="plane" size="9 9 .1"
          friction="{FLOOR}"/>
    <body pos="0 0 .1"><freejoint/>
      <geom type="box" size=".1 .1 .1"
            friction="{FOOT}"/>
    </body>
  </worldbody>
</mujoco>''')
    a = math.radians(deg)
    m.opt.gravity[:] = (9.81 * math.sin(a), 0,
                        -9.81 * math.cos(a))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    mu = d.contact[0].friction[0]  # 섞은 값
    while d.time < seconds:
        mujoco.mj_step(m, d)
    return mu, d.qpos[0]


def robot(k, n=N):
    """발만 미끄러운 로봇을 n번 걷게 해요"""
    ok = 0
    for seed in range(n):
        m = load()
        m.opt.fricmix = k      # 규칙 번호
        m.geom_priority[:] = 0 # 우선순위 끄기
        for f in FEET:
            m.geom(f).friction[0] = FOOT
        m.geom('floor').friction[0] = FLOOR
        ok += passed(run_once(m, seed))
    return ok


if __name__ == '__main__':
    code = {'max': 0, 'geometric': 1, 'min': 2,
            'average': 3, 'multiply': 4}
    print(f'발 {FOOT}, 바닥 {FLOOR}, 경사 24도')
    for rule in RULES:
        try:
            mu, x = slope(rule)
        except ValueError:
            print(f'{rule:9s} 이 엔진에는 없어요')
            continue
        ok = robot(code[rule])
        print(f'{rule:9s} 섞은 값 {mu:.2f}  '
              f'상자 {x:4.2f} m  로봇 {ok}/40')
