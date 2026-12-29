"""숫자로 찾은 '다른 점'을 고쳐서 다시 가르치기
먼저: what_is_missing.py (무엇이 다른지), fake_eyes.py
실행: python src/tuned_eyes.py (30분쯤)"""
import sys
import numpy as np
import fake_eyes as fe
from what_is_missing import numbers

INNER = slice(96, 168)               # 양동이 안쪽 벽과 바닥의 삼각형


def photo(rng):
    """여전히 마구 바꾸되, 진짜와 달랐던 네 가지를 고친 그림"""
    x, y = rng.uniform(-.55, .55), rng.uniform(-.5, .6)
    sun = rng.normal(size=3)
    sun[2] = abs(sun[2]) + .4                    # 1. 해가 낮을 때도
    sun /= np.linalg.norm(sun)

    def paint():
        c = rng.uniform(.1, .95, 3)
        return c.mean() + (c - c.mean()) * rng.uniform(0, .7)
    floor = np.tile(paint(), (fe.FINE, fe.FINE, 1))
    floor += fe.spots(rng, rng.uniform(.005, .05))  # 2. 잔잔한 바닥
    tri, col = fe.bucket(x, y), paint()
    out = np.delete(tri, np.arange(*INNER.indices(len(tri))), 0)
    things = [(out, col),
              (tri[INNER], col * rng.uniform(.3, .9))]  # 3. 어두운 안쪽
    stone = paint()
    for _ in range(rng.integers(0, 13)):         # 4. 비슷한 돌 여러 개
        u, v = rng.uniform(-.8, .8, 2)
        if np.hypot(u - x, v - y) < .25:
            continue
        turn = rng.uniform(0, 3)
        if rng.random() < .7:
            t = fe.lump(u, v, rng.uniform(.04, .13), turn, 6, 9)
            things.append((t, stone * rng.uniform(.8, 1.2)))
        else:
            t = fe.crate(u, v, rng.uniform(.12, .3), turn)
            things.append((t, paint()))
    img = fe.draw(things, floor, sun, rng.uniform(.3, .9),
                  rng.uniform(.25, .8), 1 + fe.spots(rng, .08))
    img = (img - .5) * rng.uniform(.3, 1.1) + rng.uniform(.3, .7)
    return img + rng.normal(0, rng.uniform(0, .03), img.shape), (x, y)


def album(n, seed):
    """그림 n장과 정답. 한 장씩 작은 숫자로 줄여서 담아요"""
    rng = np.random.default_rng(seed)
    X, Y = np.zeros((n, 64, 64, 3), 'u1'), np.zeros((n, 2), 'f4')
    for i in range(n):
        img, Y[i] = photo(rng)
        X[i] = 255 * img.clip(0, 1)
    return X, Y


if __name__ == '__main__':
    z = np.load('data/soil_photos.npz')
    real = z['image'].reshape(
        -1, 64, 2, 64, 2, 3).mean((2, 4)).astype('u1')
    place = z['place']
    print('진짜 쪽 숫자 ', np.round(numbers(real), 1))
    print('고친 그림 숫자', np.round(numbers(album(300, 7)[0]), 1), flush=True)
    if 'look' in sys.argv:
        np.savez('results/tuned_look.npz', X=album(20, 7)[0])
        raise SystemExit
    X, Y = album(20000, 1)
    w = fe.teach(X, Y)
    x, y = album(300, 2)
    cm = lambda a, b: 100 * np.linalg.norm(
        np.array(fe.look(w, a)) - b, axis=1)
    own, far = cm(x, y), cm(real, place)
    print(f'고친 그림으로 배움: 연습 그림 {own.mean():.1f} cm, '
          f'처음 보는 흙바닥 {far.mean():.1f} cm 빗나감', flush=True)
    np.savez('results/tuned_eyes.npz', real=real, place=place,
             show=X[:16], guess=np.array(fe.look(w, real)), cm=far,
             own=own, numbers=numbers(X[:300]))
    np.savez('results/tuned_net.npz', **{
        f'w{i}': np.array(v) for i, v in enumerate(w)})
