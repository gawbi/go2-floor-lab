"""push.cu를 진짜 CUDA 번역기로 번역하고,
그래픽카드 대신 CPU 일꾼들로 돌려봐요
실행: python src/cuda_lab.py"""
import ctypes
import subprocess
import numpy as np
import warp as wp

# 1. 엔비디아 번역기(NVRTC)로 번역하기
wp.config.log_level = wp.LOG_ERROR
wp.init()
from warp._src.build import build_cuda
build_cuda('src/push.cu', 75, 'results/push.ptx',
           pch_dir=None, use_precompiled_headers=False)
ptx = open('results/push.ptx').read()
print('번역 성공. 그래픽카드 말로', ptx.count('\n'), '줄')
for word in ('sub.f32', 'mul.f32', 'atom.global.add'):
    print(' ', next(s.strip() for s in ptx.split('\n')
                    if word in s))

# 2. CPU 일꾼 넷으로 흉내 내서 돌리기
subprocess.run('g++ -O2 -shared -fPIC -pthread -o '
               'src/libpush.so src/cuda_on_cpu.cpp',
               shell=True, check=True)
L = ctypes.CDLL('src/libpush.so')
F = np.ctypeslib.ndpointer('f4')
I = np.ctypeslib.ndpointer('i4')
L.run_push.argtypes = [F, ctypes.c_float, F,
                       ctypes.c_int]
L.run_bad.argtypes = L.run_ok.argtypes = [
    I, I, ctypes.c_int]

n = 4096 * 4                       # 로봇 4,096대의 발
z = np.random.default_rng(0).uniform(
    0, .05, n).astype('f4')
force = np.zeros(n, 'f4')
L.run_push(z, 5000, force, n)
answer = np.maximum(.022 - z, 0) * 5000
print(f'힘: 넘파이와 가장 큰 차이 '
      f'{np.abs(force - answer).max():.0e} N')

# 3. 다 같이 한 칸에 더하면?
n = 4_000_000
one = np.ones(n, 'i4')
for name, run in (('그냥 더하기  ', L.run_bad),
                  ('차례로 더하기', L.run_ok)):
    out = np.zeros(1, 'i4')
    run(one, out, n)
    print(f'{name} {out[0]:>9,} / {n:,}')
