"""색과 숫자를 헷갈리면: 거칠기 0.5를 '색'으로 읽어버린 공
실행: python src/color_trap.py"""
import numpy as np

W = 512


def to_light(c):
    """화면 색(0~1)을 진짜 빛의 양으로"""
    return np.where(c < .04045, c / 12.92,
                    ((c + .055) / 1.055) ** 2.4)


def to_screen(x):
    x = np.clip(x, 0, 1)
    return np.where(x < .0031308, x * 12.92,
                    1.055 * x ** (1 / 2.4) - .055)


def ball(rough, color=(.55, .2, .12)):
    """공 하나에 빛 하나. 14편의 식에 반짝임을 더하기"""
    y, x = np.mgrid[1:-1:W * 1j, -1:1:W * 1j] * 1.15
    r2 = x * x + y * y
    n = np.stack([x, y, np.sqrt(np.maximum(1 - r2, 0))], -1)
    sun = np.array([-.5, .6, .8]) / np.linalg.norm([.5, .6, .8])
    half = sun + [0, 0, 1]
    half /= np.linalg.norm(half)
    nl, nh = np.maximum(n @ sun, 0), np.maximum(n @ half, 0)
    a2 = rough ** 4
    shine = a2 / (np.pi * (nh**2 * (a2 - 1) + 1) ** 2)
    c = to_light(np.array(color))
    lit = nl[..., None] * (c * 2.2 + .04 * shine[..., None])
    img = to_screen(lit + c * .12)
    edge = np.clip((1 - np.sqrt(r2)) * W / 2.3, 0, 1)[..., None]
    return img * edge + np.array([.92, .91, .89]) * (1 - edge)


if __name__ == '__main__':
    bad = float(to_light(np.array(.5)))
    peak = lambda r: 1 / (np.pi * r ** 4)
    print(f'화면 색 0.5는 빛으로 {bad:.3f}')
    print(f'거칠기 0.500: 제일 반짝이는 곳 {peak(.5):6.1f}')
    print(f'거칠기 {bad:.3f}: 제일 반짝이는 곳 {peak(bad):6.1f}'
          f'  ({peak(bad) / peak(.5):.0f}배)')
    np.savez('results/color_trap.npz', ok=ball(.5), bad=ball(bad))
