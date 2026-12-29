// 1부터 천만까지 더하기: 통역 vs 번역
// g++ -O1 cpp/loop.cpp -o /tmp/loop && /tmp/loop
#include <chrono>
#include <cstdio>
int main() {
  auto t = std::chrono::steady_clock::now();
  volatile double sum = 0;            // 요령 피우지 말라는 표시
  for (int i = 1; i <= 10000000; i++) sum = sum + i;
  double s = std::chrono::duration<double>(
      std::chrono::steady_clock::now() - t).count();
  printf("C++: %.3f초, 합 %.0f\n", s, sum);
}
