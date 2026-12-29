"""서른두 명이 한 조: 한 명만 오래 걸려도 다 같이 기다린다.
실행: python src/wait_group.py"""
import numpy as np

rng = np.random.default_rng(0)
N, GROUP = 4096, 32

if __name__ == '__main__':
    # 로봇 대부분은 5번이면 풀리는데, 3%는 100번이 필요하다
    need = np.where(rng.uniform(size=N) < 0.03, 100, 5)
    alone = need.sum()
    mixed = need.reshape(-1, GROUP).max(1).sum() * GROUP
    order = np.sort(need).reshape(-1, GROUP).max(1).sum() * GROUP
    print(f'진짜 필요한 일      {alone:8,}')
    print(f'섞여서 조를 짜면    {mixed:8,} '
          f'(쓸모 {100 * alone / mixed:.0f}%)')
    print(f'비슷한 것끼리 묶으면 {order:7,} '
          f'(쓸모 {100 * alone / order:.0f}%)')
