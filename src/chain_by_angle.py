"""밧줄을 자리 말고 각도로 적으면? 늘어날 자리가 없어요
rope.py와 같은 밧줄: 40마디, 1 m, 끝에 100배 무거운 공
실행: python src/chain_by_angle.py"""
import numpy as np
import mujoco

N, LONG, HEAVY = 40, 1.0, 100
R = LONG / N


def nest(i=0):
    """마디 속에 마디. 관절은 각도 하나뿐이에요"""
    if i == N:
        return ''
    w = .01 * (HEAVY if i == N - 1 else 1)
    return (f'<body pos="{R if i else 0} 0 0">'
            f'<joint type="hinge" axis="0 1 0"/>'
            f'<geom type="sphere" size=".01" pos="{R} 0 0" '
            f'mass="{w}" contype="0" conaffinity="0"/>'
            f'<site pos="{R} 0 0"/>{nest(i + 1)}</body>')


def run(substeps, frames=240):
    m = mujoco.MjModel.from_xml_string(
        f'<mujoco><option timestep="{1 / 60 / substeps}"/>'
        f'<worldbody>{nest()}</worldbody></mujoco>')
    d, long = mujoco.MjData(m), []
    for k in range(frames * substeps):
        mujoco.mj_step(m, d)
        if d.warning[mujoco.mjtWarning.mjWARN_BADQACC].number:
            return None, k / 60 / substeps
        p = np.vstack([[0, 0, 0], d.site_xpos])
        long.append(np.linalg.norm(np.diff(p, axis=0),
                                   axis=1).sum())
    return 100 * (max(long) / LONG - 1), None


if __name__ == '__main__':
    for s in (1, 2, 4, 8, 16, 32):
        far, when = run(s)
        print(f'걸음 {s:2d}번: ' + (f'{when:.2f}초에 터짐' if when is not None
                                  else f'제일 많이 {abs(far):.4f}% 늘어남'))
