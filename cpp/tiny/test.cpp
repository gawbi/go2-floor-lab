// 시험: 정답을 아는 문제 세 개
#include "soil.h"
#include <cassert>
#include <cstdio>
int main() {
  assert(soil_force(0.01) == 75.0);   // 1 cm면 75 N
  assert(soil_force(-0.01) == 0.0);   // 땅 위면 0
  assert(soil_force(0.02) > soil_force(0.01));
  printf("시험 3개 통과\n");
}
