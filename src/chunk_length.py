"""한 번에 몇 동작을 하고 다시 생각할까? 움직이는 공 따라가기
실행: python src/chunk_length.py"""
import numpy as np

HZ = 50


def follow(do, think, seconds=60, seed=0):
    """do개씩 움직이고 다시 계획. 생각에는 think개만큼 걸린다"""
    rng = np.random.default_rng(seed)
    ball, v, path = 0., 0., []
    for _ in range(seconds * HZ):            # 마음대로 움직이는 공
        v += -v / HZ + rng.normal(0, .08)    # 조금씩 마음이 바뀐다
        ball += v / HZ
        path.append((ball, v))
    path = np.array(path)
    hand, miss = np.zeros(len(path)), []
    t = think
    while t + do < len(path):
        x, v = path[t - think]               # 생각을 시작할 때 본 것
        for k in range(do):                  # 똑바로 갈 거라 믿고
            hand[t + k] = x + v * (think + k) / HZ
        t += do
    gap = np.abs(hand - path[:, 0])[think:t]
    return 100 * gap.mean()


if __name__ == '__main__':
    print('한 번에 하는 동작   생각 0초     생각 0.3초')
    rows = []
    for do in (1, 5, 10, 25, 50):
        r = [np.mean([follow(do, th, seed=s) for s in range(10)])
             for th in (0, 15)]
        rows.append((do, *r))
        print(f'{do:3d}개 ({do / HZ:4.2f}초)      {r[0]:6.2f} cm    {r[1]:6.2f} cm')
    np.savez('results/chunk_length.npz', rows=np.array(rows))
