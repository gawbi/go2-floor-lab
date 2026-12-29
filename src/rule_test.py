"""고친 엔진을 아무 숫자로나 두드려보기 (고친 엔진에서만 돌아가요)
실행: PYTHONPATH=고친엔진폴더 python src/rule_test.py"""
import numpy as np
import mujoco

RULES = {'max': np.maximum, 'geometric': lambda a, b: np.sqrt(a * b),
         'min': np.minimum, 'average': lambda a, b: (a + b) / 2,
         'multiply': lambda a, b: a * b}


def world(rule):
    return mujoco.MjModel.from_xml_string(f'''
<mujoco><option fricmix="{rule}"/><worldbody>
  <geom type="plane" size="9 9 .1"/>
  <body pos="0 0 .099"><freejoint/>
    <geom type="sphere" size=".1"/></body>
</worldbody></mujoco>''')


def ask(m, d, a, b):
    """엔진에게 물어보기: a와 b를 섞으면?"""
    m.geom_friction[:, 0] = a, b
    mujoco.mj_forward(m, d)
    return d.contact[0].friction[0]


def need_new_engine():
    try:
        world('average')
    except ValueError:
        raise SystemExit('고친 엔진이 필요해요. README 6번을 보세요')


if __name__ == '__main__':
    need_new_engine()
    rng = np.random.default_rng(0)
    pairs = rng.uniform(.01, 2, (2000, 2))
    for rule, by_hand in RULES.items():
        m = world(rule)
        d = mujoco.MjData(m)
        got = np.array([ask(m, d, a, b) for a, b in pairs])
        swap = np.array([ask(m, d, b, a) for a, b in pairs])
        same = ask(m, d, .5, .5)
        gap = np.abs(got - by_hand(*pairs.T)).max()
        inside = ((got >= pairs.min(1) - 1e-12)
                  & (got <= pairs.max(1) + 1e-12)).mean()
        print(f'{rule:9s} 식과 차이 {gap:.0e}  '
              f'순서 바꿔도 같음 {np.array_equal(got, swap)}  '
              f'사이에 있음 {100 * inside:3.0f}%  '
              f'0.5와 0.5 -> {same:.2f}')
