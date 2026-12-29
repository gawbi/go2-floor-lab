// 통째로 복사해서 넘기기 vs 주소만 넘기기
// g++ -O2 cpp/copy.cpp -o /tmp/copy && /tmp/copy
#include <chrono>
#include <cstdio>
#include <vector>
using Clock = std::chrono::steady_clock;

__attribute__((noinline))
float last_copy(std::vector<float> v) { return v.back(); }

__attribute__((noinline))
float last_ref(const std::vector<float>& v) { return v.back(); }

int main() {
  std::vector<float> photo(900000, 1.f);   // 작은 사진 한 장
  float sum = 0;
  auto t0 = Clock::now();
  for (int i = 0; i < 1000; i++) sum += last_copy(photo);
  auto t1 = Clock::now();
  for (int i = 0; i < 1000; i++) sum += last_ref(photo);
  auto t2 = Clock::now();
  auto us = [](auto d) {
    return std::chrono::duration<double, std::micro>(d).count() / 1000;
  };
  printf("복사해서 넘기기: %.2f µs\n", us(t1 - t0));
  printf("주소만 넘기기:   %.4f µs   (합 %.0f)\n", us(t2 - t1), sum);
}
