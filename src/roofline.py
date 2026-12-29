"""계산이 느릴까, 가져오기가 느릴까? 지붕 그래프 재보기
실행: python src/roofline.py"""
import ctypes
import subprocess
import time
import numpy as np

subprocess.run('gcc -O3 -march=native -fno-loop-interchange '
               '-shared -fPIC -o src/libroof.so src/roofline.c',
               shell=True, check=True)
L = ctypes.CDLL('src/libroof.so')
F = np.ctypeslib.ndpointer('f4')
N = 32_000_000                     # 128 MB. 캐시에 안 들어가게


def speed(k, z, f):
    fn = getattr(L, f'run_{k}')
    fn.argtypes = [F, F, ctypes.c_size_t]
    best = 9e9
    for _ in range(3):
        t = time.perf_counter()
        fn(z, f, N)
        best = min(best, time.perf_counter() - t)
    return 2 * k * N / best / 1e9, 8 * N / best / 1e9


if __name__ == '__main__':
    z, f = np.ones(N, 'f4'), np.zeros(N, 'f4')
    rows = []
    for k in (1, 2, 4, 8, 16, 32, 64, 128):
        calc, move = speed(k, z, f)
        rows.append((2 * k / 8, calc, move))
        print(f'한 바이트에 계산 {2 * k / 8:5.2f}번:  '
              f'1초에 계산 {10 * calc:5.0f}억 번,  {move:4.1f} GB 옮김')
    np.savez('results/roofline.npz', rows=np.array(rows))
