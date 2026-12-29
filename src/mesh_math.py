"""점과 면만 가지고 부피, 무게, 구멍, 뒤집힌 면 찾기
실행: python src/mesh_math.py"""
from collections import Counter
import numpy as np

R0, R1, H, T, N = .13, .1625, .28, .004, 48


def ring(r, z):
    a = np.arange(N) * 2 * np.pi / N
    return np.stack([r * np.cos(a), r * np.sin(a),
                     np.full(N, z)], 1)


def bucket():
    """동그라미 네 줄을 이어 만든 양동이"""
    p = np.concatenate([ring(R0, 0), ring(R1, H),
                        ring(R1 - T, H), ring(R0 - T, T)])
    faces = []
    for s in range(3):                   # 바깥벽, 테두리, 안벽
        for i in range(N):
            j = (i + 1) % N
            a, b = s * N, (s + 1) * N
            faces.append([a + i, a + j, b + j, b + i])
    faces.append(list(range(N))[::-1])           # 바깥 바닥
    faces.append([3 * N + i for i in range(N)])  # 안쪽 바닥
    return p, faces


def donut(n=24, k=12, R=.1, r=.03):
    """구멍이 하나 뚫린 도넛"""
    p = np.array([((R + r * np.cos(b)) * np.cos(a),
                   (R + r * np.cos(b)) * np.sin(a), r * np.sin(b))
                  for a in np.arange(n) * 2 * np.pi / n
                  for b in np.arange(k) * 2 * np.pi / k])
    at = lambda i, j: (i % n) * k + j % k
    return p, [[at(i, j), at(i + 1, j), at(i + 1, j + 1),
                at(i, j + 1)] for i in range(n) for j in range(k)]


def volume(p, faces):
    """원점에서 면마다 뾰족한 조각을 세워 더하기"""
    v = 0
    for f in faces:
        for b, c in zip(f[1:-1], f[2:]):     # 삼각형으로
            v += p[f[0]] @ np.cross(p[b], p[c]) / 6
    return v


def edges(faces):
    """선마다 방향까지 세기"""
    return Counter((a, b) for f in faces
                   for a, b in zip(f, f[1:] + f[:1]))


def report(name, p, faces):
    e = edges(faces)
    holes = sum((b, a) not in e for a, b in e)
    twist = sum(n > 1 for n in e.values())
    lines = len({frozenset(k) for k in e})
    v = volume(p, faces)
    gap = ' ' * (16 - sum(2 if c > '~' else 1 for c in name))
    print(f'{name}{gap}{v * 1000:6.2f} L  구멍난 선 {holes:2d}  '
          f'꼬인 선 {twist}  점-선+면 = '
          f'{len(p) - lines + len(faces)}')
    return v


if __name__ == '__main__':
    p, faces = bucket()
    v = report('멀쩡한 양동이', p, faces)
    one = [f[::-1] if i == 5 else f for i, f in enumerate(faces)]
    report('면 하나 뒤집힘', p, one)
    report('전부 뒤집힘', p, [f[::-1] for f in faces])
    report('면 하나 빠짐', p, faces[:5] + faces[6:])
    report('도넛', *donut())
    full = np.pi * H / 3 * (R0**2 + R0 * R1 + R1**2)
    print(f'플라스틱(900):  {900 * v:.2f} kg')
    print(f'양철(7850):     {7850 * v:.2f} kg')
    print(f'속까지 물(1000): {1000 * full:.1f} kg')
    print(f'통째로 감싼 부피 / 진짜 부피 = {full / v:.1f}배')
