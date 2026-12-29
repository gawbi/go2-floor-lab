// 발 모양을 꺾은선으로 바꾼 MPM (나머지는 mpm.c 그대로)
// 빌드: gcc -O3 -march=native -ffast-math -shared -fPIC \
//        src/rft.c -o src/librft.so -lm
static float line_xy[64][2];
static int line_n = 0;

// 점 (x, y)에서 제일 가까운 발 위의 점 찾기
static void nearest(float fx, float fy, float x, float y,
                    float *cx, float *cy) {
  float best = 1e9f;
  for (int i = 0; i + 1 < line_n; i++) {
    float ax = fx + line_xy[i][0], ay = fy + line_xy[i][1];
    float bx = fx + line_xy[i + 1][0] - ax;
    float by = fy + line_xy[i + 1][1] - ay;
    float t = ((x - ax) * bx + (y - ay) * by)
              / (bx * bx + by * by);
    t = t < 0 ? 0 : (t > 1 ? 1 : t);
    float px = ax + t * bx, py = ay + t * by;
    float d = (x - px) * (x - px) + (y - py) * (y - py);
    if (d < best) { best = d; *cx = px; *cy = py; }
  }
}
#define NEAREST(w, x, y, cx, cy) \
  nearest(w->fx, w->fy, x, y, &cx, &cy)
#include "mpm.c"

void shape(const float *xy, int n) {
  line_n = n;
  for (int i = 0; i < n; i++) {
    line_xy[i][0] = xy[2 * i];
    line_xy[i][1] = xy[2 * i + 1];
  }
}
