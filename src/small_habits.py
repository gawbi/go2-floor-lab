"""작은 습관 세 가지: 걷는 방향, 줄 서는 횟수, 빈자리 없이 채우기
실행: python src/small_habits.py"""
import ctypes
import subprocess
import time
import numpy as np


def build(src, out):
    subprocess.run(f'g++ -O3 -march=native -ffast-math -shared -fPIC '
                   f'-pthread -x {"c" if src[-2:] == ".c" else "c++"} '
                   f'src/{src} -o src/{out}', shell=True, check=True)
    return ctypes.CDLL(f'src/{out}')


def best(fn, *a, n=5):
    t = []
    for _ in range(n):
        s = time.perf_counter()
        r = fn(*a)
        t.append(time.perf_counter() - s)
    return r, 1000 * min(t)


if __name__ == '__main__':
    P = lambda t: np.ctypeslib.ndpointer(t)
    L = build('grid_walk.c', 'libgrid.so')
    H = W = 8000
    u = np.ones((H, W), 'f4')
    for name, fn in (('가로로', L.by_row), ('세로로', L.by_col)):
        fn.restype = ctypes.c_float
        fn.argtypes = [P('f4'), ctypes.c_int, ctypes.c_int]
        print(f'{name} 걷기  {best(fn, u, H, W)[1]:6.0f} ms')

    M = build('ways_to_add.cpp', 'libways.so')
    n = 256 * 16000
    a = np.ones(n, 'i4')
    for name, fn in (('모두 줄 서기  ', M.one_by_one),
                     ('반 대표만     ', M.by_class)):
        fn.restype = ctypes.c_long
        fn.argtypes = [P('i4'), ctypes.c_int]
        r, ms = best(fn, a, n)
        print(f'{name} {r == n}  {ms:6.1f} ms')

    touch = np.array([1, 0, 1, 1, 0, 0, 1, 0])      # 닿은 발만 1
    start = np.cumsum(touch) - touch                # 내 앞에 몇 명?
    out = np.zeros(touch.sum(), int)
    for i in range(8):                              # 다 같이 해도 안전
        if touch[i]:
            out[start[i]] = i
    print('닿은 발', touch, '\n쓸 자리', start, '\n결과   ', out)
