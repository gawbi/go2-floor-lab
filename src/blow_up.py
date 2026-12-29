"""얼마나 잘게 쪼개야 안 터질까? 스프링 하나로 알아보기.
실행: python src/blow_up.py"""
import numpy as np


def swing(dt, k=25.0, m=1.0, seconds=60, old=False):
    """스프링에 매단 공. 제일 크게 흔들린 폭을 돌려줘요"""
    x, v, big = 1.0, 0.0, 1.0
    for _ in range(int(seconds / dt)):
        if old:                      # 옛날 값으로 한꺼번에
            x, v = x + dt * v, v - dt * k / m * x
        else:                        # 속도 먼저, 새 속도로 자리
            v -= dt * k / m * x
            x += dt * v
        big = max(big, abs(x))
        if big > 1e6:
            return np.inf
    return big


if __name__ == '__main__':
    w = np.sqrt(25.0)
    print(f'터지는 선: 2 / {w:.0f} = {2 / w:.3f}초')
    for dt in (0.02, 0.2, 0.39, 0.41):
        print(f'간격 {dt:.2f}초: 속도 먼저 {swing(dt):.2f}배, '
              f'한꺼번에 {swing(dt, seconds=6, old=True):.2f}배')
    for name, k, m in (('관절 스프링', 50, 0.12),
                       ('흙', 40_000, 3.8),
                       ('단단한 땅', 1_000_000, 3.8)):
        w = np.sqrt(k / m)
        print(f'{name}: 간격은 {1000 * 2 / w:.1f} ms보다 작게')
