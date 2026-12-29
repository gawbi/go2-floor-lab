"""닿은 곳을 적을 자리가 모자라면 무슨 일이 생길까?
그래픽카드용 엔진은 자리를 미리 정해둬야 해요
실행: python src/no_room.py (mujoco-warp가 필요해요)"""
import numpy as np
import mujoco
import warp as wp
import mujoco_warp as mjw


def world(n=16):
    """바닥 위에 상자 n개를 바둑판으로"""
    box = ''.join(
        f'<body pos="{.4 * (i % 4)} {.4 * (i // 4)} .3"><freejoint/>'
        f'<geom type="box" size=".1 .1 .1"/></body>' for i in range(n))
    return mujoco.MjModel.from_xml_string(
        f'<mujoco><worldbody><geom type="plane" size="5 5 .1"/>'
        f'{box}</worldbody></mujoco>')


if __name__ == '__main__':
    wp.config.quiet = True
    m = world()
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    M, keep = mjw.put_model(m), {}
    for room in (64, 48, 32, 16):
        D = mjw.put_data(m, d, nconmax=room, njmax=4 * room)
        film = []
        for _ in range(500):             # 1초
            mjw.step(M, D)
            film.append(D.qpos.numpy()[0].reshape(-1, 7)[:, :3].copy())
        z = film[-1][:, 2]
        print(f'자리 {room:3d}개: 바닥 위 {(z > .05).sum():2d}개, '
              f'뚫고 떨어짐 {(z < 0).sum():2d}개', flush=True)
        keep[f'r{room}'] = np.array(film)
    np.savez('results/no_room.npz', **keep)
