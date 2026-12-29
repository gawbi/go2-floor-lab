"""두 방향 사이를 부드럽게: 섞기 두 가지.
실행: python src/slerp.py"""
import numpy as np
from spin import apart

A = np.array([1.0, 0, 0, 0])
T = np.radians(170)
B = np.array([np.cos(T / 2), 0, 0, np.sin(T / 2)])


def straight(a, b, u):
    """숫자끼리 섞고 길이 맞추기"""
    q = (1 - u) * a + u * b
    return q / np.linalg.norm(q)


def around(a, b, u):
    """둥글게 섞기 (slerp)"""
    h = np.arccos(a @ b)
    return (np.sin((1 - u) * h) * a
            + np.sin(u * h) * b) / np.sin(h)


if __name__ == '__main__':
    U = np.linspace(0, 1, 11)
    for name, f in (('그냥 섞기  ', straight),
                    ('둥글게 섞기', around)):
        a = np.array([apart(A, f(A, B, u)) for u in U])
        print(name, *[f'{q:4.0f}' for q in a],
              f'  제일 빠를 때/느릴 때 '
              f'{np.diff(a).max() / np.diff(a).min():.1f}배')
