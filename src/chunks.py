"""생각이 0.3초 걸리는 로봇 손이 기둥을 피해 지나가기
Real-Time Chunking 논문의 생각을 장난감으로 줄여봤어요
실행: python src/chunks.py"""
import numpy as np

HZ, THINK, HORIZON = 50, 15, 50   # 0.3초, 1초
PICK = 12                          # 그림으로 남길 시드
SPEED, GAP, POST = .7, .15, .06   # m/s, m, m
POSTS = np.arange(.6, 6, .8)      # 기둥이 서 있는 곳


def plan(x, y, vy, side, n=HORIZON):
    """지금 자리에서 앞으로 1초의 움직임을 한 묶음으로"""
    out = []
    for _ in range(n):
        x = x + SPEED / HZ
        near = np.abs(POSTS - x).min()
        goal = side * GAP * np.exp(-(near / .2) ** 2)
        vy += (180 * (goal - y) - 24 * vy) / HZ
        y = y + vy / HZ
        out.append((x, y, vy))
    return out


def choose(rng, y):
    """위로 갈까 아래로 갈까. 가운데면 아무 쪽이나"""
    if abs(y) > .03:
        return np.sign(y)
    return rng.choice([-1, 1])


def run(way, seed, steps=560):
    """way: 멈추기 / 갈아타기 / 이어 그리기"""
    rng = np.random.default_rng(seed)
    x, y, vy = 0., 0., 0.
    chunk = plan(x, y, vy, choose(rng, y))
    k, log, hits, jump = 0, [], 0, 0.
    waiting, new, gy = 0, None, 0.
    for t in range(steps):
        if k >= 20 and new is None and waiting == 0:
            if way == '이어 그리기':  # 이미 나갈 동작은 얼리기
                sx, sy, sv = chunk[min(
                    k + THINK - 1, len(chunk) - 1)]
            else:                     # 지금 자리만 보고 생각
                sx, sy, sv = x, y, vy
            new = plan(sx, sy, sv, choose(rng, sy))
            waiting = THINK
        old = (x, y)
        if waiting and way == '멈추기':
            pass                      # 생각하는 동안 정지
        else:
            gx, gy, vy = chunk[min(k, len(chunk) - 1)]
            x = gx                    # 손은 1초에 1 m까지만
            y += np.clip(gy - y, -1 / HZ, 1 / HZ)
            k += 1
        if waiting:
            waiting -= 1
            if waiting == 0:          # 새 묶음으로 갈아타기
                chunk, new = new, None
                k = THINK if way == '갈아타기' else 0
        jump = max(jump, abs(gy - y))
        near = np.hypot(POSTS - x, y)
        hits += bool((near < POST).any()
                     and not (np.hypot(POSTS - old[0],
                              old[1]) < POST).any())
        log.append((x, y))
    return np.array(log), hits, 100 * jump


if __name__ == '__main__':
    keep = {}
    for way in ('멈추기', '갈아타기', '이어 그리기'):
        R = [run(way, s) for s in range(200)]
        far = np.mean([r[0][-1, 0] for r in R])
        posts = np.mean([(POSTS < r[0][-1, 0]).sum()
                         for r in R])
        hits = np.mean([r[1] for r in R])
        jump = np.mean([r[2] for r in R])
        print(f'{way:7s} 간 거리 {far:.1f} m, 기둥 '
              f'{posts:.1f}개 중 {hits:.1f}번 부딪힘, '
              f'제일 크게 어긋난 거리 {jump:.1f} cm')
        keep[way] = R[PICK][0]
    np.savez('results/chunks.npz',
             a=keep['멈추기'], b=keep['갈아타기'],
             c=keep['이어 그리기'], posts=POSTS)
