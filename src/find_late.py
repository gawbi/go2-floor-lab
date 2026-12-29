"""숨은 늦음 찾기: 명령과 다리의 움직임을 밀어서 겹쳐보기
실행: python src/find_late.py"""
from collections import deque
import numpy as np
import mujoco
from walk import load, Q0

H = .002


def wiggle(late, sec=8, seed=0):
    """공중에 매단 로봇. 허벅지에 아무렇게나 흔드는 명령을 줘요"""
    m = load(.8, H)
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 1., Q0
    rng = np.random.default_rng(seed)
    f, p = rng.uniform(.5, 4, 6), rng.uniform(0, 6.3, 6)
    wait = deque([0.] * round(late / 1000 / H))
    said, did = [], []
    for i in range(round(sec / H)):
        u = .06 * np.sin(2 * np.pi * f * i * H + p).sum()
        wait.append(u)
        goal = Q0.copy()
        goal[1] += wait.popleft()            # 늦게 도착한 명령
        d.qpos[:7], d.qvel[:6] = [0, 0, 1, 1, 0, 0, 0], 0
        d.ctrl[:] = 50 * (goal - d.qpos[7:]) - d.qvel[6:]
        mujoco.mj_step(m, d)
        said.append(u)
        did.append(d.qpos[8] - Q0[1])
    return np.array(said), np.array(did)


def slide(said, did, most=150):
    """몇 칸 밀었을 때 제일 닮았나"""
    same = [np.corrcoef(said[:len(said) - s], did[s:])[0, 1]
            for s in range(most)]
    return int(np.argmax(same)), same


if __name__ == '__main__':
    base, keep = None, {}
    for late in (0, 20, 40, 60, 80, 100):
        u, q = wiggle(late)
        s, same = slide(u, q)
        ms = 1000 * s * H
        base = ms if base is None else base
        keep[f's{late}'] = same
        print(f'숨긴 늦음 {late:3d} ms: 찾은 값 {ms:4.0f} ms '
              f'(닮은 정도 {max(same):.2f}), 모터 몫 {base:.0f}을 빼면 '
              f'{ms - base:.0f}')
        if late == 60:
            keep['u'], keep['q'] = u, q
    np.savez('results/find_late.npz', **keep)
