"""회전 속도를 더해서 방향 구하기: 세 가지 방법 겨루기.
실행: python src/spin.py"""
import numpy as np


def times(a, b):
    """쿼터니언 곱하기: 회전 이어 붙이기"""
    w, x, y, z = a
    W, X, Y, Z = b
    return np.array([w*W - x*X - y*Y - z*Z,
                     w*X + x*W + y*Z - z*Y,
                     w*Y - x*Z + y*W + z*X,
                     w*Z + x*Y - y*X + z*W])


def small(w, dt):
    """아주 짧은 시간의 회전 하나"""
    a = np.linalg.norm(w) * dt
    n = w / max(np.linalg.norm(w), 1e-12)
    return np.r_[np.cos(a / 2), np.sin(a / 2) * n]


def apart(a, b):
    """두 방향 사이의 각도 (도)"""
    return np.degrees(2 * np.arccos(min(1, abs(a @ b))))


def spin(way, dt, seconds=60):
    """빙글 도는 몸을 따라가기"""
    q = np.array([1.0, 0, 0, 0])
    for i in range(int(seconds / dt)):
        t = i * dt
        w = np.array([2 * np.sin(3 * t), 1.5 * np.cos(2 * t), 1])
        if way == '그냥 더하기':
            q = q + 0.5 * dt * times(q, np.r_[0, w])
        elif way == '더하고 길이 맞추기':
            q = q + 0.5 * dt * times(q, np.r_[0, w])
            q /= np.linalg.norm(q)
        else:
            q = times(q, small(w, dt))
    return q


if __name__ == '__main__':
    true = spin('곱하기', 1e-4)
    for way in ('그냥 더하기', '더하고 길이 맞추기', '곱하기'):
        q = spin(way, 0.005)
        size = np.linalg.norm(q)
        print(f'{way}: 길이 {size:.3f}, '
              f'{apart(q / size, true):.2f}도 틀림')
