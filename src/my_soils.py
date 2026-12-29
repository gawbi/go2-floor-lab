"""4편에서 잰 세 흙 위를 걷게 해봐요.
실행: python src/my_soils.py"""
from score import wilson
from walk_soil import soil_exam

# 이름, 7.5 kg에 꺼지는 깊이(mm), 마찰. 내 값으로 바꾸세요
MINE = (('마른 흙', 2.8, 0.55),
        ('물 준 흙', 11.3, 0.31),
        ('톱밥', 24.5, 0.48))

if __name__ == '__main__':
    for name, mm, mu in MINE:
        ok = soil_exam(mm, mu, n=40)
        lo, hi = wilson(ok, 40)
        print(f'{name}: {ok}/40  ({lo:.0f}~{hi:.0f}점)',
              flush=True)
    ok = soil_exam(11.3, 0.25, n=40)
    lo, hi = wilson(ok, 40)
    print(f'물을 더 부으면(마찰 0.25): {ok}/40  '
          f'({lo:.0f}~{hi:.0f}점)')
