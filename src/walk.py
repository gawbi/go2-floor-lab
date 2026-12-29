"""Go2를 20초 걷게 하고 영상으로 저장해요.
실행: python src/walk.py"""
import numpy as np
import mujoco
import onnxruntime as ort

ROBOT = 'mujoco_menagerie/unitree_go2/scene.xml'
POLICY = ('newton-assets/unitree_go2/'
          'rl_policies/mjw_go2.onnx')

# 기본 자세: 다리마다 엉덩이, 허벅지, 무릎
Q0 = np.array([
    0.1, 0.8, -1.5,    # 앞왼쪽
    -0.1, 0.8, -1.5,   # 앞오른쪽
    0.1, 1.0, -1.5,    # 뒤왼쪽
    -0.1, 1.0, -1.5])  # 뒤오른쪽
FEET = ['FL', 'FR', 'RL', 'RR']
DOWN = np.array([0, 0, -1.0])

_net = ort.InferenceSession(
    POLICY, providers=['CPUExecutionProvider'])


def brain(obs):
    """정책: 숫자 48개 -> 숫자 12개"""
    x = {'observation': obs[None].astype('f')}
    return _net.run(None, x)[0][0]


def load(mu=0.8, dt=0.005):
    """로봇과 바닥을 불러와요."""
    m = mujoco.MjModel.from_xml_path(ROBOT)
    m.opt.timestep = dt        # 계산 간격
    m.dof_armature[6:] = 0.1   # 이 세 줄은
    m.dof_damping[6:] = 0      # 연습 때와
    m.dof_frictionloss[6:] = 0 # 같은 값
    m.geom_friction[:, 0] = mu # 마찰
    return m


def to_body(quat, v):
    """세상 기준 -> 몸 기준"""
    back, out = np.zeros(4), np.zeros(3)
    mujoco.mju_negQuat(back, quat)
    mujoco.mju_rotVecQuat(out, v, back)
    return out


def observe(d, cmd, last):
    """몸 상태를 숫자 48개로 모아요."""
    quat = d.qpos[3:7]
    return np.concatenate([
        to_body(quat, d.qvel[0:3]),  # 속도
        d.qvel[3:6],                 # 회전
        to_body(quat, DOWN),         # 중력
        cmd,                         # 명령
        d.qpos[7:] - Q0,     # 관절 각도 12
        d.qvel[6:],          # 관절 속도 12
        last,                # 직전 출력 12
    ])


def walk(m, seconds=20, cmd=(0.5, 0, 0),
         each=None):
    """걷기. each는 0.02초마다 불려요."""
    d = mujoco.MjData(m)
    d.qpos[2] = 0.36
    d.qpos[7:] = Q0
    last = np.zeros(12)
    repeat = round(0.02 / m.opt.timestep)

    for step in range(seconds * 50):
        obs = observe(d, cmd, last)
        last = brain(obs)
        target = Q0 + 0.25 * last
        for _ in range(repeat):
            now, speed = d.qpos[7:], d.qvel[6:]
            torque = 50 * (target - now) - speed
            d.ctrl[:] = torque
            mujoco.mj_step(m, d)
        if each:
            each(step, d)
    return d


if __name__ == '__main__':
    import imageio, os
    m = load()
    os.makedirs('figures', exist_ok=True)
    film = imageio.get_writer(
        'figures/step1_walk.mp4', fps=25)
    view = mujoco.Renderer(m, 480, 640)
    cam = mujoco.MjvCamera()
    cam.distance, cam.azimuth = 2.2, 120
    cam.elevation = -15

    def shoot(step, d):
        if step % 2 == 0:      # 1초에 25장
            cam.lookat[:] = d.qpos[:3]
            view.update_scene(d, cam)
            film.append_data(view.render())

    d = walk(m, 20, each=shoot)
    film.close()
    print(f'앞으로 간 거리 {d.qpos[0]:.1f} m, '
          f'몸 높이 {d.qpos[2]:.2f} m')
