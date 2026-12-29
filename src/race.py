"""여럿이 한 칸에 동시에 더하면 생기는 일.
실행: python src/race.py"""
import numpy as np
import warp as wp

wp.config.quiet = True


@wp.kernel
def add_wrong(robot: wp.array(dtype=int),
              force: wp.array(dtype=float),
              total: wp.array(dtype=float)):
    i = wp.tid()
    r = robot[i]
    total[r] = total[r] + force[i]    # 읽고, 더하고, 쓰기


@wp.kernel
def add_right(robot: wp.array(dtype=int),
              force: wp.array(dtype=float),
              total: wp.array(dtype=float)):
    i = wp.tid()
    wp.atomic_add(total, robot[i], force[i])  # 한 번에


if __name__ == '__main__':
    robot = np.repeat(np.arange(3), 4)   # 로봇 3대, 발 4개씩
    force = np.full(12, 37.3)            # 발마다 37.3 N

    lost = np.zeros(3)
    lost[robot] += force                 # 동시에 더하는 척
    safe = np.zeros(3)
    np.add.at(safe, robot, force)        # 줄 서서 더하기
    print('동시에 더하기 ', lost)
    print('줄 서서 더하기', safe)

    r, f = wp.array(robot, dtype=int), wp.array(force, dtype=float)
    t = wp.zeros(3, dtype=float)
    wp.launch(add_right, dim=12, inputs=[r, f, t])
    print('커널 atomic   ', t.numpy().round(1))
