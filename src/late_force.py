"""힘을 한 박자 늦게 계산하면 왜 터질까?
실행: python src/late_force.py"""
import numpy as np

W = 60.0                       # 출렁이는 빠르기 (rad/s)


def bounce(h, late, seconds=1.0):
    """마찰 없는 스프링. 원래는 영원히 같은 크기로 출렁"""
    x, v, seen, out = 1.0, 0.0, 1.0, []
    for _ in range(int(seconds / h)):
        look = seen if late else x   # 어느 위치를 볼까
        seen = x                     # 다음 번에 볼 값
        v -= h * W ** 2 * look
        x += h * v
        out.append(x)
    return np.array(out)


if __name__ == '__main__':
    for h in (0.005, 0.0025, 0.001):
        rule = (1 + (h * W) ** 2) ** (0.5 / h)
        ok = np.abs(bounce(h, False)[-60:]).max()
        bad = np.abs(bounce(h, True)[-60:]).max()
        print(f'간격 {1000 * h:3.1f} ms: 제때 {ok:.2f}배, '
              f'한 박자 늦게 {bad:12,.0f}배 '
              f'(식 {rule:12,.0f}배)')
