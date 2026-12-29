"""샤워기 물 맞추기: 늦게 오는 온도를 보고 손잡이를 돌리면
실행: python src/shower.py"""
import numpy as np

DT, GOAL = .01, 40.


def shower(K, late, sec=40, smart=False):
    """온도가 late초 뒤에야 느껴져요. K는 손을 돌리는 세기"""
    n = round(late / DT)
    pipe = [20.] * (n + 1)               # 관 속을 오는 물
    knob, dream, log = 20., [20.] * (n + 1), []
    for _ in range(round(sec / DT)):
        feel = pipe[-1 - n]              # 지금 내 몸에 닿는 물
        if smart:                        # 이미 돌린 만큼은 빼고 생각
            feel += dream[-1] - dream[-1 - n]
        knob += K * (GOAL - feel) * DT
        pipe.append(knob)
        dream.append(knob)
        log.append(pipe[-1 - n])
    return np.array(log)


if __name__ == '__main__':
    LATE, keep = 3., {}
    for K in (.12, .33, .52, .6):
        a, b = shower(K, LATE), shower(K, LATE, smart=True)
        keep[f'a{K}'], keep[f'b{K}'] = a, b
        tail = lambda x: np.abs(x[-1000:] - GOAL).max()
        print(f'세기 {K:.2f} (세기 x 늦음 = {K * LATE:.2f}): 제일 뜨거울 때 '
              f'{a.max():.0f}도, 끝에도 {tail(a):.1f}도 흔들림 | '
              f'내다보면 {b.max():.0f}도, {tail(b):.1f}도')
    np.savez('results/shower.npz', **keep)
