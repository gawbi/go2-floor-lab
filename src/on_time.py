"""5 ms마다 일어나기로 했는데, 정말 제때 일어날까?
실행: sudo python src/on_time.py (진짜 우선순위는 관리자만)"""
import multiprocessing as mp
import os
import time
import numpy as np

STEP = 0.005


def busy():
    while True:                      # 옆에서 떠드는 프로그램
        sum(range(1000))


def alarm(first, n=2000):
    """제때보다 몇 ms 늦게 깼는지 재기"""
    if first:                        # 나를 제일 먼저!
        os.sched_setscheduler(0, os.SCHED_FIFO,
                              os.sched_param(50))
    late, goal = [], time.perf_counter()
    for _ in range(n):
        goal += STEP
        time.sleep(max(0, goal - time.perf_counter()))
        late.append(1000 * (time.perf_counter() - goal))
    return np.array(late)


def child(first, box):
    box.put(alarm(first))


if __name__ == '__main__':
    noise = [mp.Process(target=busy, daemon=True)
             for _ in range(2 * mp.cpu_count())]
    for p in noise:
        p.start()
    for name, first in (('그냥', False), ('나 먼저', True)):
        box = mp.Queue()
        p = mp.Process(target=child, args=(first, box))
        p.start()
        t = box.get()
        p.join()
        print(f'{name:5s} 평균 {t.mean():.2f} ms, 느린 1% '
              f'{np.quantile(t, .99):.2f} ms, '
              f'제일 늦은 것 {t.max():.1f} ms')
