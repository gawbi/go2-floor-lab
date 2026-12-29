"""물리 한 걸음에서 어디가 제일 오래 걸릴까?
실행: python src/where_time.py"""
import time
import mujoco
from walk import load, walk

T = mujoco.mjtTimer
PART = {'닿은 곳 찾기': T.mjTIMER_POS_COLLISION,
        '안 뚫게 풀기': T.mjTIMER_CONSTRAINT,
        '관절 자리 계산': T.mjTIMER_POS_KINEMATICS,
        '무게표 만들기': T.mjTIMER_POS_INERTIA,
        '속도와 쏠림': T.mjTIMER_VELOCITY,
        '앞으로 가기': T.mjTIMER_ADVANCE}

if __name__ == '__main__':
    mujoco.set_mjcb_time(lambda: 1000 * time.perf_counter())
    d = walk(load(), 10)
    mujoco.set_mjcb_time(None)
    total = d.timer[T.mjTIMER_STEP]
    each = total.duration / total.number
    print(f'한 걸음 {1000 * each:.0f} µs')
    for name, k in PART.items():
        t = d.timer[k].duration / max(1, total.number)
        print(f'  {name}: {100 * t / each:4.0f}%')
