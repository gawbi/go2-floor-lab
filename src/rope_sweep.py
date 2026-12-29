"""걸음을 몇 번으로 나눌까, 공은 얼마나 무거워도 될까
실행: python src/rope_sweep.py"""
import numpy as np
from rope import swing, stretch

if __name__ == '__main__':
    print('고치는 횟수는 전부 32번. 나누는 법만 바꾸기 (공 100배)')
    S, A = (1, 2, 4, 8, 16, 32), []
    for sub in S:
        A.append(stretch(swing(sub, 32 // sub, 240, 100.)).mean())
        gap = 9.81 * (1 / 60 / sub) ** 2 * 1000
        print(f'{sub:2d}걸음 x {32 // sub:2d}번: 늘어남 {A[-1]:5.1f}%   '
              f'한 걸음에 떨어지는 거리 {gap:.4f} mm')
    print('공을 점점 무겁게 (32번을 다르게 쓰기)')
    H, B = (1, 10, 100, 1000), []
    for heavy in H:
        a, b = (stretch(swing(s, 32 // s, 240, float(heavy))).mean()
                for s in (1, 32))
        B.append((a, b))
        print(f'끈 한 마디의 {heavy:4d}배: 1걸음 {a:6.1f}%,  '
              f'32걸음 {b:5.1f}%')
    np.savez('results/rope_sweep.npz', S=np.array(S), A=np.array(A),
             H=np.array(H), B=np.array(B))
