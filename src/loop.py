"""한 번 밟았다 떼면 흙이 에너지를 얼마나 돌려줄까?
실행: python src/loop.py"""
import numpy as np
from soil import Soil

k = 7.5 * 9.81 / 0.010         # 7.5 kg에 10 mm 꺼지는 흙


def step(memory):
    """10 mm까지 천천히 밟았다가 뗄 때의 힘"""
    soil = Soil(k, memory=memory)
    down = np.linspace(0, 0.010, 200)
    z = np.concatenate([down, down[::-1]])
    F = np.array([soil.push(0, -d - 1e-12,
                            np.zeros(3))[2] for d in z])
    given = np.trapezoid(F[:200], z[:200])
    back = -np.trapezoid(F[200:], z[200:])
    return z, F, given, back


if __name__ == '__main__':
    for name, mem in (('흙', True), ('트램펄린', False)):
        z, F, given, back = step(mem)
        print(f'{name}: 준 에너지 {given:.3f} J, '
              f'돌려받은 것 {back:.3f} J '
              f'({100 * back / given:.0f}%)')
