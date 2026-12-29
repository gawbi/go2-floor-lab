"""ROS 2 밑에서 일하는 통신(DDS)의 왕복 시간 재기"""
import sys, time, threading
from dataclasses import dataclass
import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.topic import Topic
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.idl import IdlStruct
from cyclonedds.idl.types import sequence, uint8
from cyclonedds.qos import Qos, Policy
from cyclonedds.util import duration


@dataclass
class Msg(IdlStruct):
    n: int
    data: sequence[uint8]


KEEP = Policy.History.KeepLast(1)


def pong(stop):
    dp = DomainParticipant()
    q = Qos(Policy.Reliability.Reliable(duration(seconds=1)), KEEP)
    r = DataReader(dp, Topic(dp, 'ping', Msg), qos=q)
    w = DataWriter(dp, Topic(dp, 'pong', Msg), qos=q)
    while not stop.is_set():
        for m in r.take(1):
            w.write(m)
        time.sleep(0)


if __name__ == '__main__':
    import multiprocessing as mp
    stop = mp.Event()
    p = mp.Process(target=pong, args=(stop,)); p.start()
    dp = DomainParticipant()
    q = Qos(Policy.Reliability.Reliable(duration(seconds=1)), KEEP)
    w = DataWriter(dp, Topic(dp, 'ping', Msg), qos=q)
    r = DataReader(dp, Topic(dp, 'pong', Msg), qos=q)
    time.sleep(1.5)
    for name, size in (('관절 명령', 400), ('라이다 점', 100_000), ('작은 사진', 900_000)):
        T = []; blob = bytes(size)
        for i in range(60):
            t = time.perf_counter(); w.write(Msg(i, blob)); ok = False
            while time.perf_counter() - t < 1:
                if any(m.n == i for m in r.take(1)): ok = True; break
            if ok: T.append((time.perf_counter() - t) * 1000)
            time.sleep(.01)
        T = np.array(T[5:])
        print(f'{name} {size:,}바이트: 보통 {np.median(T):.2f} ms, 느린 5% {np.quantile(T,.95):.2f} ms, 도착 {len(T)}/55', flush=True)
    stop.set(); p.terminate()
