"""종이 두 장을 바꿔 들며 물 흘려보내기 (워프)
실행: python src/swap_sheets.py"""
import numpy as np
import warp as wp

wp.config.quiet = True


@wp.kernel
def flow(a: wp.array(dtype=float), b: wp.array(dtype=float)):
    i = wp.tid()
    if i == 0:
        b[i] = 0.0
    else:
        b[i] = a[i - 1]          # 읽기는 a, 쓰기는 b


if __name__ == '__main__':
    n = 200
    start = np.zeros(n, 'f4')
    start[3:9] = 1
    a = wp.array(start)       # 읽는 종이
    b = wp.zeros_like(a)      # 쓰는 종이

    for _ in range(100):
        wp.launch(flow, dim=n, inputs=[a, b])
        a, b = b, a           # 바꿔 들기
    print('처음 3~8번 칸에 있던 물:',
          np.flatnonzero(a.numpy()))
