"""세 줄로 만든 첫 번째 세상: 1 m에서 공 떨어뜨리기
실행: python src/first_world.py"""
import math

G = 9.81                    # 1.62로 바꾸면 달


def drop(dt, h=1.0, g=G):
    y, v, t = h, 0.0, 0.0
    while y > 0:
        a = -g              # 1. 힘을 보고
        v += a * dt         # 2. 속도를 고치고
        y += v * dt         # 3. 자리를 고친다
        t += dt
    return t, v


def bounce(floor, dt=.001, seconds=3, m=1.0, k=5000, c=40):
    """바닥을 넣으면? 들어간 만큼 밀어주는 한 줄"""
    y, v, log = 1.0, 0.0, []
    for _ in range(int(seconds / dt)):
        F = -m * G                    # 중력
        if floor and y < 0:
            F += k * -y - c * v       # 바닥이 미는 힘
        v += F / m * dt
        y += v * dt
        log.append(y)
    return log


if __name__ == '__main__':
    real = math.sqrt(2 * 1.0 / G)
    print(f'식으로 푼 답      {real:.4f}초')
    for dt in (.1, .01, .001):
        t, v = drop(dt)
        print(f'{1000 * dt:5.0f} ms씩 계산  {t:.4f}초  '
              f'({100 * abs(t - real) / real:4.1f}% 틀림)')
    import numpy as np
    no, yes = np.array(bounce(False)), np.array(bounce(True))
    print(f'바닥 없이 3초: {no[-1]:.1f} m')
    print(f'바닥 있을 때:  {1000 * yes[-1]:.2f} mm  '
          f'(식: -{1000 * G / 5000:.2f} mm)')
    np.savez('results/first_world.npz', no=no, yes=yes)
