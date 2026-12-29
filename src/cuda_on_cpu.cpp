// 그래픽카드 없이 push.cu를 돌려보는 흉내 기계
// 같은 push.cu 파일을 그대로 불러다 쓴다
#include <atomic>
#include <thread>
#include <vector>

struct dim3 { int x; };
static thread_local dim3 blockIdx, threadIdx;
static dim3 blockDim{256};
// 일꾼이 매번 창고까지 다녀오게 한다 (GPU처럼)
#define __global__ __attribute__((noinline))

static int atomicAdd(int* p, int v) {
  return __atomic_fetch_add(p, v, __ATOMIC_RELAXED);
}
#include "push.cu"

// 블록을 일꾼 여럿이 나눠 갖고, 안에서는 차례로
template <class F>
void launch(int n, int workers, F kernel) {
  int blocks = (n + blockDim.x - 1) / blockDim.x;
  std::vector<std::thread> team;
  for (int w = 0; w < workers; w++)
    team.emplace_back([=] {
      for (int b = w; b < blocks; b += workers)
        for (int t = 0; t < blockDim.x; t++) {
          blockIdx.x = b;
          threadIdx.x = t;
          kernel();
        }
    });
  for (auto& t : team) t.join();
}

extern "C" {
void run_push(const float* z, float k, float* f, int n) {
  launch(n, 4, [=] { push(z, k, f, n); });
}
void run_bad(const int* s, int* out, int n) {
  launch(n, 4, [=] { total_bad(s, out, n); });
}
void run_ok(const int* s, int* out, int n) {
  launch(n, 4, [=] { total_ok(s, out, n); });
}
}
