"""양동이 100개, 전부 다르게. 씨앗 번호만 있으면 똑같이 다시
실행: python src/many_buckets.py (bpy가 있는 파이썬으로)"""
import os
import random
import time
from farm_assets import clear, bucket
from make_bucket import export


def dice(seed):
    """씨앗 하나 -> 양동이의 숫자 네 개"""
    r = random.Random(seed)
    return dict(r=r.uniform(.09, .15), h=r.uniform(.18, .36),
                flare=r.uniform(1.05, 1.45),
                thick=r.uniform(.002, .006))


if __name__ == '__main__':
    os.makedirs('usd/many', exist_ok=True)
    t = time.time()
    for k in range(100):
        clear()
        bucket('Look', **dice(k))
        export(f'usd/many/b{k:03d}.usda')
    print(f'100개를 만드는 데 {time.time() - t:.1f}초')
    for k in (0, 1, 2):
        print(k, {a: round(v, 3) for a, v in dice(k).items()})
    print('7번을 두 번:', dice(7) == dice(7))
