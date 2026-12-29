"""끊겼을 때 멈추는 법: 먼저 네 발로 서고, 그다음 앉기
src/how_to_stop.py에서 40번씩 비교해서 고른 방법"""
import numpy as np

STAND = np.array([.1, .8, -1.5, -.1, .8, -1.5,
                  .1, 1., -1.5, -.1, 1., -1.5])
LIE = np.array([0, 1.3, -2.6] * 4)


def safe_stop(q, w, t):
    """q 관절 각도, w 관절 속도, t 끊긴 뒤 흐른 시간(초)"""
    s = np.clip((t - .3) / 1.0, 0, 1)    # 0.3초 서 있다가
    s = s * s * (3 - 2 * s)              # 1초 동안 부드럽게
    goal = (1 - s) * STAND + s * LIE
    return 50 * (goal - q) - 2 * w
