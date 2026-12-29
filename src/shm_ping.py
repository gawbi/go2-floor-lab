"""같은 컴퓨터 안이라면: 메모리를 같이 쓰기"""
import time
import multiprocessing as mp
from multiprocessing import shared_memory
import numpy as np

SIZE = 900_000            # 작은 사진 한 장


def camera(name, seq, stop):
    """사진을 공유 메모리에 써넣는 쪽"""
    m = shared_memory.SharedMemory(name=name)
    img = np.ndarray(SIZE, 'u1', m.buf)
    photo = np.random.randint(0, 255, SIZE, 'u1')
    while not stop.is_set():
        if seq.value % 2 == 1:     # 새 사진 줘
            img[:] = photo
            seq.value += 1         # 다 썼어
        time.sleep(0)


if __name__ == '__main__':
    m = shared_memory.SharedMemory(create=True, size=SIZE)
    img = np.ndarray(SIZE, 'u1', m.buf)
    seq, stop = mp.Value('q', 0, lock=False), mp.Event()
    p = mp.Process(target=camera, args=(m.name, seq, stop))
    p.start(); time.sleep(.5)
    T = []
    for i in range(200):
        t = time.perf_counter()
        seq.value += 1
        while seq.value % 2 == 1:
            time.sleep(0)
        total = img[::4096].sum()  # 읽어보기
        T.append((time.perf_counter() - t) * 1000)
    print(f'공유 메모리 {SIZE:,}바이트: 보통 {np.median(T):.2f} ms')
    stop.set(); p.join(); m.close(); m.unlink()
