"""귀 막은 로봇: 말을 안 듣는데 시험은 100점?
실행: python src/deaf.py (2분쯤)"""
import numpy as np
import jax
from toy_vla import scene, init, looker, memorizer, teach, S, RGB


def names(img, p):
    """그 자리에 있는 컵의 색 번호"""
    c = img[np.arange(len(img)), p[:, 0].astype(int),
            p[:, 1].astype(int)]
    return np.abs(c[:, None] - RGB[None]).sum(2).argmin(1)


def hit(model, p, img, word, goal):
    at = np.array(model(p, img, word))
    return 100 * (np.abs(at - goal).max(1) < 1.5).mean()


if __name__ == '__main__':
    key, rng = jax.random.PRNGKey(0), np.random.default_rng(0)
    few = scene(rng, 200)          # 사진 한 장에 말은 늘 하나
    A = teach(memorizer, dict(net=init(
        key, [S * S * 3 + 8, 256, 256, 2])), few)
    B = teach(looker, dict(eye=init(key, [3, 32, 32, 16]),
                           ear=jax.random.normal(key, (8, 16))),
              scene(rng, 20000))
    img, word, goal, others = few
    ask = names(img, others[:, 0])       # 다른 컵의 이름
    rows = []
    for name, m, p in (('외운 로봇', memorizer, A),
                       ('듣는 로봇', looker, B)):
        r = [hit(m, p, img, word, goal),
             hit(m, p, img, ask, goal),
             hit(m, p, img, ask, others[:, 0])]
        rows.append(r)
        print(f'{name}: 하던 말 {r[0]:.0f}점 | 다른 컵을 시켰는데 '
              f'하던 컵으로 감 {r[1]:.0f}%, 시킨 컵으로 감 {r[2]:.0f}%')
    np.savez('results/deaf.npz', rows=np.array(rows))
