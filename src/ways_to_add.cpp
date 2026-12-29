// 여럿이 더하는 세 가지 작전. 답은 전부 똑같다
#include <atomic>
#include <thread>
#include <vector>
constexpr int kBlock = 256, kWorkers = 2;

template <class F>
void team(int blocks, F work) {
  std::vector<std::thread> t;
  for (int w = 0; w < kWorkers; w++)
    t.emplace_back([=] {
      for (int b = w; b < blocks; b += kWorkers) work(b);
    });
  for (auto& x : t) x.join();
}

extern "C" long one_by_one(const int* a, int n) {
  std::atomic<long> sum{0};              // 매번 줄 서기
  team(n / kBlock, [a, &sum](int b) {
    for (int t = 0; t < kBlock; t++) sum += a[b * kBlock + t];
  });
  return sum;
}
extern "C" long by_class(const int* a, int n) {
  std::atomic<long> sum{0};              // 반 대표만 줄 서기
  team(n / kBlock, [a, &sum](int b) {
    long mine = 0;
    for (int t = 0; t < kBlock; t++) mine += a[b * kBlock + t];
    sum += mine;
  });
  return sum;
}
