"""가상 센서를 일부러 더럽히고, 두 센서를 섞어서 되살리기.
실행: python src/dirty_sensor.py"""
import numpy as np
import mujoco
from walk import load, observe, brain, to_body, Q0

UP, DT = np.array([0, 0, 1.0]), 0.005


def record(seconds=60):
    """걷는 로봇의 위쪽 방향, 회전 속도, 가속도 (진짜 값)"""
    m = load()
    d = mujoco.MjData(m)
    d.qpos[2], d.qpos[7:] = 0.36, Q0
    last, log = np.zeros(12), []
    for i in range(int(seconds / DT)):
        if i % 4 == 0:
            last = brain(observe(d, (0.5, 0, 0), last))
        t = Q0 + 0.25 * last - d.qpos[7:]
        d.ctrl[:] = 50 * t - d.qvel[6:]
        v, turn = d.qvel[:3].copy(), d.qvel[3:6].copy()
        mujoco.mj_step(m, d)
        push = (d.qvel[:3] - v) / DT + 9.81 * UP
        log.append([to_body(d.qpos[3:7], UP), turn,
                    to_body(d.qpos[3:7], push)])
    return np.array(log).transpose(1, 0, 2)


def mix(turn, push, keep):
    """회전으로 굴리고, 가속도 쪽으로 살짝 당기기"""
    up, out = UP.copy(), []
    for w, a in zip(turn, push):
        up = up + np.cross(up, w) * DT
        up = keep * up + (1 - keep) * a / 9.81
        up /= np.linalg.norm(up)
        out.append(up)
    return np.array(out)


def miss(guess, true):
    """두 방향 사이의 각도"""
    c = np.clip((guess * true).sum(1), -1, 1)
    return np.degrees(np.arccos(c))


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    true, turn, push = record()
    turn = turn + np.radians(0.5)       # 0.5도/초씩 쏠림
    turn = turn + rng.normal(0, 0.01, turn.shape)
    push = push + rng.normal(0, 0.3, push.shape)
    box = {}
    for name, keep in (('회전만', 1.0), ('가속도만', 0.0),
                       ('섞기', 0.995)):
        e = miss(mix(turn, push, keep), true)
        box[name] = e
        print(f'{name}: 보통 {np.median(e):5.2f}도, '
              f'1분 뒤 {e[-200:].mean():5.2f}도 틀림')
    np.savez('results/dirty.npz', gyro=box['회전만'],
             acc=box['가속도만'], mix=box['섞기'])
