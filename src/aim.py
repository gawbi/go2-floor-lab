"""시뮬레이션을 거꾸로: 3 m 앞에 떨어뜨리려면 얼마로 던질까?
실행: python src/aim.py"""
import warp as wp

wp.config.quiet = True
STEPS, DT, GOAL = 100, 0.01, 3.0


@wp.kernel
def step(p: wp.array(dtype=wp.vec2), v: wp.array(dtype=wp.vec2),
         p2: wp.array(dtype=wp.vec2),
         v2: wp.array(dtype=wp.vec2), dt: float):
    v2[0] = v[0] + wp.vec2(0.0, -9.81) * dt - 0.3 * v[0] * dt
    p2[0] = p[0] + v2[0] * dt


@wp.kernel
def miss(p: wp.array(dtype=wp.vec2),
         loss: wp.array(dtype=float), goal: float):
    d = p[0][0] - goal
    loss[0] = d * d


def shoot(speed):
    """1초 뒤 떨어진 자리와, 속도를 어느 쪽으로 고칠지"""
    make = lambda x: wp.array([x], dtype=wp.vec2,
                              requires_grad=True)
    P = [make((0.0, 0.0))] + [make((0, 0)) for _ in range(STEPS)]
    V = [make((speed, 4.9))] + [make((0, 0)) for _ in range(STEPS)]
    loss = wp.zeros(1, dtype=float, requires_grad=True)
    with wp.Tape() as tape:            # 계산을 전부 녹화하고
        for i in range(STEPS):
            wp.launch(step, dim=1, inputs=[
                P[i], V[i], P[i + 1], V[i + 1], DT])
        wp.launch(miss, dim=1, inputs=[P[-1], loss, GOAL])
    tape.backward(loss)                # 거꾸로 감기
    return P[-1].numpy()[0][0], V[0].grad.numpy()[0][0]


if __name__ == '__main__':
    speed = 1.0
    for k in range(8):
        x, slope = shoot(speed)
        print(f'{k}번째: 초속 {speed:.3f} m로 던지면 '
              f'{x:.3f} m에 떨어짐')
        speed -= 0.5 * float(slope)    # 틀린 만큼 고치기
