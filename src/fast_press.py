"""같은 모래를 천천히, 그리고 빠르게 눌러보기
실행: python src/fast_press.py (4분쯤)"""
import numpy as np
from rft import push, WIDE

RHO = 1600

if __name__ == '__main__':
    flat = [(-WIDE / 2, 0), (WIDE / 2, 0)]
    V = np.array([.25, .5, 1., 2., 3.])
    F = []
    for v in V:
        d, f = push(flat, depth=.045, speed=v)
        ok = (d > .015) & (d < .035)     # 1.5~3.5 cm 깊이의 평균
        F.append(f[ok].mean())
        print(f'초속 {v:4.2f} m로 누르기: {F[-1]:6.0f} N', flush=True)
    F = np.array(F)
    extra = RHO * WIDE * V ** 2          # 밀려나는 모래의 기세
    c = np.polyfit(extra, F, 1)
    print(f'힘 = {c[1]:.0f} + {c[0]:.1f} x (밀도 x 넓이 x 속도²)')
    np.savez('results/fast_press.npz', V=V, F=F, fit=c)
