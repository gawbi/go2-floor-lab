// 칸 하나마다 계산을 K번. K가 작으면 창고가, 크면 계산이 병목
#include <stddef.h>
#define W 128
#define RUN(K) void run_##K(const float* z, float* f, size_t n) { \
  for (size_t i = 0; i + W <= n; i += W) {                       \
    float x[W];                                                  \
    for (int j = 0; j < W; j++) x[j] = z[i + j];                 \
    for (int k = 0; k < K; k++)                                  \
      for (int j = 0; j < W; j++) x[j] = x[j] * 0.999f + 0.001f; \
    for (int j = 0; j < W; j++) f[i + j] = x[j]; } }
RUN(1) RUN(2) RUN(4) RUN(8) RUN(16) RUN(32) RUN(64) RUN(128)
