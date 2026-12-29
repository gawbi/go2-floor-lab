"""생각이 길어지면 어떻게 될까? 그리고 두 계획을 평균 내면?
실행: python src/think_longer.py"""
import numpy as np
import chunks
from chunks import plan, run, POSTS, POST


def crash(way, think):
    """100번 지나가면서 기둥에 몇 번 부딪히나"""
    chunks.THINK = think
    R = [run(way, s) for s in range(100)]
    far = np.mean([r[0][-1, 0] for r in R])
    return np.mean([r[1] for r in R]), far


def middle():
    """위로 피하기 + 아래로 피하기, 그 평균은?"""
    up = np.array(plan(.2, 0, 0, +1))[:, :2]
    down = np.array(plan(.2, 0, 0, -1))[:, :2]
    mean = (up + down) / 2
    gap = lambda p: np.hypot(p[:, None, 0] - POSTS,
                             p[:, None, 1]).min()
    return up, down, mean, [100 * gap(p) for p in (up, down, mean)]


if __name__ == '__main__':
    print('생각하는 시간   멈추기        갈아타기      이어 그리기')
    rows = []
    for think in (5, 10, 15, 20, 25, 30):
        r = [crash(w, think) for w in ('멈추기', '갈아타기', '이어 그리기')]
        rows.append([think / 50] + [v for q in r for v in q])
        print(f'{think / 50:.1f}초   ' + '   '.join(
            f'{hit:.2f}번 {far:.1f} m' for hit, far in r))
    up, down, mean, g = middle()
    print(f'기둥까지 거리: 위 {g[0]:.1f} cm, 아래 {g[1]:.1f} cm, '
          f'평균 낸 계획 {g[2]:.1f} cm (기둥 반지름 {100 * POST:.0f} cm)')
    np.savez('results/think_longer.npz', rows=np.array(rows),
             up=up, down=down, mean=mean, posts=POSTS)
