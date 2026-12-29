"""데이터를 어떻게 저장하느냐로 갈리는 시간
실행: python src/save_speed.py"""
import json
import os
import queue
import shutil
import threading
import time
import numpy as np

OUT = 'results/save'
STEPS, ROBOTS, NUMS = 200, 256, 48


def steps():
    """가짜 실험 데이터: 200걸음 x 로봇 256대"""
    rng = np.random.default_rng(0)
    return rng.normal(size=(STEPS, ROBOTS, NUMS)).astype('f4')


def size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(p, f))
               for f in os.listdir(p))


def as_csv(x, p):
    with open(p, 'w') as f:
        for s in x:
            for r in s:
                f.write(','.join(map(str, r)) + '\n')


def as_json(x, p):
    json.dump(x.tolist(), open(p, 'w'))


def as_small_files(x, p):
    os.makedirs(p)
    for i, s in enumerate(x):
        for j, r in enumerate(s):
            np.save(f'{p}/{i}_{j}.npy', r)


def as_one_file(x, p):
    np.save(p, x)


def as_zip(x, p):
    np.savez_compressed(p, x=x)


def slow_disk(x):
    """느린 저장 장치 흉내: 한 걸음에 5 ms"""
    time.sleep(.005)


def wait_for_save(x):
    """시뮬레이션 2 ms -> 저장 -> 시뮬레이션..."""
    t = time.perf_counter()
    for s in x:
        time.sleep(.002)
        slow_disk(s)
    return time.perf_counter() - t


def helper_saves(x, helpers=3):
    """저장은 도우미에게 맡기고 계속 달리기"""
    jobs = queue.Queue(maxsize=64)

    def work():
        while (s := jobs.get()) is not None:
            slow_disk(s)

    team = [threading.Thread(target=work)
            for _ in range(helpers)]
    for h in team:
        h.start()
    t = time.perf_counter()
    for s in x:
        time.sleep(.002)
        jobs.put(s.copy())
    for h in team:
        jobs.put(None)
    for h in team:
        h.join()
    return time.perf_counter() - t


if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    x = steps()
    print(f'숫자 {x.size:,}개, 원래 크기 {x.nbytes / 1e6:.1f} MB')
    for name, f, p in (
            ('CSV 글자', as_csv, 'a.csv'),
            ('JSON 글자', as_json, 'a.json'),
            ('작은 파일 수만 개', as_small_files, 'many'),
            ('파일 하나 (npy)', as_one_file, 'a.npy'),
            ('압축 (npz)', as_zip, 'a.npz')):
        p = f'{OUT}/{p}'
        t = time.perf_counter()
        f(x, p)
        t = time.perf_counter() - t
        print(f'{name}: {t:.3f}초, {size(p) / 1e6:.1f} MB')
    print(f'저장을 기다리면 {wait_for_save(x):.2f}초')
    print(f'도우미가 저장하면 {helper_saves(x):.2f}초')
    shutil.rmtree(OUT, ignore_errors=True)
