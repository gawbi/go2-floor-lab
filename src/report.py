"""시험 기록을 읽어서 보고서 한 장을 자동으로 쓰기
먼저: arena.py       실행: python src/report.py results/arena_0.1.csv"""
import csv
import hashlib
import sys
import mujoco
from score import wilson


def stamp(path):
    """파일의 지문. 한 글자만 달라도 완전히 달라져요"""
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:8]


def report(path):
    rows = list(csv.DictReader(open(path)))
    exams = sorted({r['exam'] for r in rows})
    seeds = len({r['seed'] for r in rows})
    out = ['# 시험 보고서', '',
           f'- 기록: {path} (지문 {stamp(path)})',
           f'- 엔진: MuJoCo {mujoco.__version__}',
           f'- 시험 {len(exams)}종류, 시드 {seeds}개씩', '',
           '| 정책 | 성공 | 95% 범위 | 제일 약한 시험 | 넘어짐 |',
           '|---|---|---|---|---|']
    for w in sorted({r['who'] for r in rows}):
        r = [q for q in rows if q['who'] == w]
        ok = sum(q['ok'] == 'True' for q in r)
        lo, hi = wilson(ok, len(r))
        by = {e: sum(q['ok'] == 'True' for q in r if q['exam'] == e)
              for e in exams}
        weak = min(by, key=by.get)
        weak = f'{weak} {by[weak]}/{seeds}' if by[weak] < seeds else '없음'
        fell = sum(q['fell'] == 'True' for q in r)
        out.append(f'| {w} | {ok}/{len(r)} | {lo:.0f}~{hi:.0f}% '
                   f'| {weak} | {fell} |')
    return '\n'.join(out)


if __name__ == '__main__':
    print(report(sys.argv[1] if len(sys.argv) > 1
                 else 'results/arena_0.1.csv'))
