"""어떻게 흔들어야 모터의 숫자가 보일까? 천천히, 빠르게, 둘 다
실행: python src/which_shake.py (5분쯤)"""
import numpy as np
import mujoco
import motor_id as M

HALF = 2.0                                # 앞 2초, 뒤 2초


def swinger(first, then):
    """앞 2초는 first Hz로, 뒤 2초는 then Hz로 흔들기"""
    def swing(p, noise=0):
        m = M.MODEL
        m.dof_armature[:], m.dof_damping[:] = p[0], p[1]
        m.dof_frictionloss[:] = p[2]
        d, out, turn = mujoco.MjData(m), [], 0.0
        d.qpos[:] = M.Q0
        for i in range(int(2 * HALF / .0025)):
            turn += (first if i * .0025 < HALF else then) * .0025
            goal = M.Q0.copy()
            goal[:3] += np.array([.2, .25, .3]) \
                * np.sin(2 * np.pi * turn)
            d.ctrl[:] = 25 * (goal - d.qpos) - .5 * d.qvel
            mujoco.mj_step(m, d)
            if i % 4 == 0:
                out.append(d.qpos[:3].copy())
        out = np.array(out)
        rng = np.random.default_rng(0)
        return out + rng.normal(0, noise, out.shape)
    return swing


WAYS = (('천천히만', .3, .3), ('빠르게만', 3, 3), ('둘 다    ', .3, 3))

if __name__ == '__main__':
    base = np.array([.07, .35, .25])
    print('숫자를 20% 바꾸면 움직임이 얼마나 달라질까 (도)')
    for name, a, b in WAYS[:2]:
        s, r = swinger(a, b), []
        for k in range(3):
            p = base.copy()
            p[k] *= 1.2
            r.append(np.degrees(np.sqrt(np.mean((s(p) - s(base)) ** 2))))
        print(f'{name}  무게감 {r[0]:.2f}  끈적임 {r[1]:.2f}  '
              f'뻑뻑함 {r[2]:.2f}', flush=True)

    rng = np.random.default_rng(3)
    robots = [np.array([rng.uniform(.03, .15), rng.uniform(.2, 1),
                        rng.uniform(.1, .6)]) for _ in range(3)]
    print('숨긴 숫자를 찾아보면 (평균 몇 % 틀리나)')
    for name, a, b in WAYS:
        M.swing, err = swinger(a, b), []
        for hidden in robots:
            found, _ = M.fit(M.swing(hidden, noise=.01))
            err.append(np.abs(found - hidden) / hidden)
        e = 100 * np.mean(err, 0)
        print(f'{name}  무게감 {e[0]:.0f}%  끈적임 {e[1]:.0f}%  '
              f'뻑뻑함 {e[2]:.0f}%', flush=True)
