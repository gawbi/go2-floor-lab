"""따라 하기의 함정: 전문가만 보고 배우면 왜 길을 벗어날까?
실행: python src/drift.py"""
import numpy as np

rng = np.random.default_rng(0)
DT, WIND = 0.1, 0.03


def expert(y, h):
    """차선 가운데로 돌아오는 운전. y: 벗어난 거리, h: 방향"""
    return -1.0 * y - 1.5 * h


def drive(who, steps, shake=0.0):
    """바람이 조금씩 부는 길을 달리기"""
    y = h = 0.0
    log = []
    for _ in range(steps):
        a = who(y, h)
        log.append((y, h, expert(y, h)))
        h += DT * (a + rng.normal(0, shake))
        y += DT * h + rng.normal(0, WIND)
    return np.array(log)


def copycat(data):
    """제일 비슷했던 순간의 행동을 그대로 따라 하기.
    본 적 없는 곳에서는 핸들을 놓아버린다"""
    def act(y, h):
        d = np.hypot(data[:, 0] - y, data[:, 1] - h)
        k = d.argmin()
        return data[k, 2] if d[k] < 0.05 else 0.0
    return act


if __name__ == '__main__':
    calm = np.concatenate([drive(expert, 20) for _ in range(20)])
    rough = np.concatenate([drive(expert, 20, 3.0)
                            for _ in range(20)])
    keep = {}
    print('                  50걸음  100걸음  200걸음')
    for name, who in (('전문가        ', expert),
                      ('잘한 것만 보기', copycat(calm)),
                      ('실수도 보기   ', copycat(rough))):
        far = np.mean([np.abs(drive(who, 201)[:, 0])
                       for _ in range(200)], 0)
        keep[name.strip()] = far
        print(name, *(f'{100 * far[k]:6.0f} cm'
                      for k in (50, 100, 200)))
    np.savez('results/drift.npz', a=keep['전문가'],
             b=keep['잘한 것만 보기'], c=keep['실수도 보기'])
