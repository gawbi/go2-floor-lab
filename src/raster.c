// 아주 작은 래스터라이저: 삼각형을 화소로 칠하기
// 빌드: gcc -O3 -march=native -shared -fPIC raster.c -o libraster.so -lm
#include <math.h>

// 화소 (x, y)가 선분 a-b의 어느 쪽에 있나
static float side(const float *a, const float *b, float x, float y) {
  return (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]);
}

// p: 꼭짓점마다 화면 x, 화면 y, 거리
// depth: 화소마다 제일 가까운 거리, who: 그 삼각형 번호
void raster(const float *p, int count, int W, int H,
            float *depth, int *who, float *wa, float *wb) {
  for (int k = 0; k < count; k++) {
    const float *a = p + 9 * k, *b = a + 3, *c = a + 6;
    float area = side(a, b, c[0], c[1]);
    if (area == 0) continue;
    int x0 = fmaxf(0, fminf(a[0], fminf(b[0], c[0])));
    int x1 = fminf(W - 1, fmaxf(a[0], fmaxf(b[0], c[0])) + 1);
    int y0 = fmaxf(0, fminf(a[1], fminf(b[1], c[1])));
    int y1 = fminf(H - 1, fmaxf(a[1], fmaxf(b[1], c[1])) + 1);
    for (int y = y0; y <= y1; y++)
      for (int x = x0; x <= x1; x++) {
        float u = side(b, c, x + .5f, y + .5f) / area;
        float v = side(c, a, x + .5f, y + .5f) / area;
        float w = 1 - u - v;
        if (u < 0 || v < 0 || w < 0)
          continue;              // 삼각형 밖
        float z = u * a[2] + v * b[2] + w * c[2];
        int i = y * W + x;
        if (z >= depth[i])
          continue;              // 앞에 뭐가 있다
        depth[i] = z;
        who[i] = k;
        wa[i] = u;
        wb[i] = v;
      }
  }
}
