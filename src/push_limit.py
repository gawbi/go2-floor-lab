"""로봇은 몇 kg까지 밀 수 있을까? 먼저 계산하고, 그다음 돌려보기
실행: python src/push_limit.py (1분쯤)"""
import mujoco
from bump import bump, world

MU, G = .8, 9.81

if __name__ == '__main__':
    m = world(1.2)
    robot = m.body_subtreemass[m.body('base').id]
    print(f'로봇 {robot:.1f} kg, 발이 낼 수 있는 힘은 '
          f'많아야 {MU * robot * G:.0f} N')
    for kg in (1.2, 5, 8, 10, 12, 15, 18.4):
        d, _ = bump(kg)
        moved = d.body('bucket').xpos[0] - 1.5
        need = MU * kg * G
        print(f'양동이 {kg:4.1f} kg: 필요한 힘 {need:4.0f} N   '
              f'{moved:4.1f} m 밀림')
