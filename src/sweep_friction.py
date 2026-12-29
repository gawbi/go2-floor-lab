"""마찰만 바꿔가며 12칸 x 100번.   실행: python src/sweep_friction.py"""
import csv, os
from score import exam, passed

MUS = [.05, .10, .15, .20, .25, .30,
       .35, .40, .50, .60, .80, 1.0]


def main():
    f = open('results/friction.csv', 'w',
             newline='')
    out = csv.writer(f)
    out.writerow(['mu', 'seed', 'fell',
                  'dist', 'height', 'ok'])
    for mu in MUS:       # 바꾸는 건 이것 하나
        rs = exam(mu)    # 나머지는 그대로
        for r in rs:
            out.writerow([mu, *r.values(),
                          passed(r)])
        ok = sum(passed(r) for r in rs)
        far = sum(r['dist'] for r in rs)
        print(f'마찰 {mu:.2f}  성공 {ok}'
              f'  거리 {far:.0f}%')


if __name__ == '__main__':
    os.makedirs('results', exist_ok=True)
    main()
