"""절벽을 반씩 좁혀서 찾아요. 전부 돌려보지 않아도 돼요.
실행: python src/halve.py"""
from score import exam, passed

low, high = 0.05, 1.0          # 여기는 0점, 저기는 100점
used = 0

while high - low > 0.02:
    mid = (low + high) / 2     # 딱 가운데를 시험
    ok = sum(passed(r) for r in exam(mid, n=40))
    used += 40
    print(f'마찰 {mid:.3f}: {ok}/40', flush=True)
    if ok >= 20:
        high = mid             # 절벽은 왼쪽에 있다
    else:
        low = mid              # 절벽은 오른쪽에 있다

print(f'절벽은 {low:.2f}와 {high:.2f} 사이, '
      f'{used}번 만에 찾음')
