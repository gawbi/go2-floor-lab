#!/bin/bash
# 100번 고친 코드에서, 몇 번째에 망가졌는지 찾기
# 실행: bash cpp/find_bad_day.sh
set -e
D=$(mktemp -d) && cd $D && git init -q .
git config user.email me@lab && git config user.name me
echo 'def soil(depth): return 7500 * depth' > soil.py
echo 'import soil; assert abs(soil.soil(.01) - 75) < 1e-6' > test.py
for i in $(seq 1 100); do
  echo "# $i번째 수정" >> soil.py
  if [ $i = 63 ]; then              # 63번째에 몰래 실수
    sed -i 's/7500/7050/' soil.py
  fi
  git add -A && git commit -qm "$i번째 수정"
done
git bisect start > /dev/null
git bisect bad HEAD > /dev/null     # 지금은 나쁨
git bisect good HEAD~99 > /dev/null # 처음은 좋음
git bisect run python3 test.py > log.txt 2>&1
echo "시험해본 횟수: $(grep -c '^running' log.txt)번"
git show -s --format='범인: %s' refs/bisect/bad
rm -rf $D
