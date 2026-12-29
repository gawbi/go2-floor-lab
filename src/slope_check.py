"""섞은 마찰이 진짜로 힘이 됐을까? 미끄러진 거리를 식과 비교
실행: PYTHONPATH=고친엔진폴더 python src/slope_check.py"""
import math
from fricmix import slope, RULES


def by_hand(mu, deg=24, t=2):
    """x = a t² / 2,  a = g (sin - mu cos). 버티면 0"""
    s = math.radians(deg)
    a = 9.81 * (math.sin(s) - mu * math.cos(s))
    return max(a, 0) * t * t / 2


if __name__ == '__main__':
    from rule_test import need_new_engine
    need_new_engine()
    for rule in RULES:
        mu, x = slope(rule)
        print(f'{rule:9s} 섞은 값 {mu:.2f}   식 {by_hand(mu):5.3f} m'
              f'   엔진 {x:5.3f} m')
