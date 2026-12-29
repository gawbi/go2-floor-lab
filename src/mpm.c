// 아주 작은 MPM: 알갱이와 모눈으로 흙과 눈 만들기
// 빌드: gcc -O3 -march=native -ffast-math -shared -fPIC mpm.c -o libmpm.so -lm
#include <math.h>
#include <string.h>
#include <stdlib.h>

enum { JELLY, SAND, SNOW, MUD };

typedef struct {
  float x, y;       // 위치
  float u, v;       // 속도
  float C[4];       // 주변에서 속도가 어떻게 변하나
  float F[4];       // 얼마나 늘어나고 돌아갔나
  float J;          // 굳은 정도(눈), 부피 보정(모래), 한계(진흙)
  int kind;
} Particle;

typedef struct {
  int n;            // 모눈 한 줄의 칸 수
  float size, dt;   // 세상의 크기(m), 계산 간격(초)
  float mass, vol;  // 알갱이 하나의 무게와 부피
  float E, nu;      // 단단한 정도, 옆으로 퍼지는 정도
  float mu;         // 모래의 마찰 (3편의 그 마찰)
  float floor_mu;   // 바닥의 마찰
  float fx, fy, fr; // 발의 위치와 반지름
  float fu, fv;     // 발의 속도
  float edge;       // 바닥과 벽의 두께
  float push;       // 발이 받은 힘 (결과)
} World;

// 2 x 2 행렬을 돌리기, 늘리기, 돌리기로 나누기
static inline void svd(const float *A, float *U, float *s, float *V) {
  float E = (A[0] + A[3]) / 2, F = (A[0] - A[3]) / 2;
  float G = (A[2] + A[1]) / 2, H = (A[2] - A[1]) / 2;
  float Q = sqrtf(E * E + H * H), R = sqrtf(F * F + G * G);
  float a1 = atan2f(G, F), a2 = atan2f(H, E);
  float t = (a2 - a1) / 2, p = (a2 + a1) / 2;
  s[0] = Q + R;
  s[1] = Q - R;
  float cp = cosf(p), sp = sinf(p), ct = cosf(t), st = sinf(t);
  U[0] = cp; U[1] = -sp; U[2] = sp; U[3] = cp;
  V[0] = ct; V[1] = st; V[2] = -st; V[3] = ct;
}

// 재질마다 다른 건 이 함수 하나뿐
static void rule(Particle *p, float *s, const World *w) {
  if (p->kind == SNOW) {            // 많이 눌리면 굳는다
    float lo = 1 - 2.5e-2f, hi = 1 + 7.5e-3f;
    for (int i = 0; i < 2; i++) {
      float old = s[i];
      s[i] = fminf(fmaxf(s[i], lo), hi);
      p->J *= old / s[i];
    }
    p->J = fminf(fmaxf(p->J, .6f), 40);
  }
  if (p->kind == MUD) {             // 붙는 힘까지만 버틴다
    float e0 = logf(s[0]), e1 = logf(s[1]);
    float mid = (e0 + e1) / 2, d = (e0 - e1) / 2;
    d = fminf(fmaxf(d, -p->J), p->J);  // 넘으면 자르기
    s[0] = expf(mid + d);
    s[1] = expf(mid - d);
  }
  if (p->kind == SAND) {            // 누른 만큼만 버틴다
    float e0 = logf(fmaxf(s[0], 1e-4f)) + p->J / 2;
    float e1 = logf(fmaxf(s[1], 1e-4f)) + p->J / 2;
    float mid = (e0 + e1) / 2, d = (e0 - e1) / 2;
    float len = sqrtf(2 * d * d) + 1e-12f;
    if (mid >= 0) {                 // 벌어지면 못 버틴다
      p->J = 2 * mid;
      s[0] = s[1] = 1;
      return;
    }
    p->J = 0;
    float lam = w->E * w->nu / (1 + w->nu) / (1 - 2 * w->nu);
    float G = w->E / 2 / (1 + w->nu);
    float sn = sinf(atanf(w->mu));
    float al = sqrtf(2.f / 3) * 2 * sn / (3 - sn);
    float over = len + (2 * lam + 2 * G) / (2 * G) * 2 * mid * al;
    if (over > 0) d -= over * d / len;
    s[0] = expf(mid + d);
    s[1] = expf(mid - d);
  }
}

// 발의 모양. 기본은 동그라미 (rft.c가 다른 모양으로 바꿔 쓴다)
#ifndef NEAREST
#define NEAREST(w, x, y, cx, cy) (cx = w->fx, cy = w->fy)
#endif

static void step(Particle *P, int count, World *w, float *grid) {
  int n = w->n;
  float h = w->size / n, ih = 1 / h, dt = w->dt;
  float G0 = w->E / 2 / (1 + w->nu);
  float L0 = w->E * w->nu / (1 + w->nu) / (1 - 2 * w->nu);
  memset(grid, 0, sizeof(float) * n * n * 3);

  // 1. 알갱이의 무게와 속도를 모눈에 모으기
  for (int k = 0; k < count; k++) {
    Particle *p = P + k;
    float U[4], V[4], s[2];
    svd(p->F, U, s, V);
    float t0, t1;                   // 버티는 힘 (두 방향)
    if (p->kind == SAND || p->kind == MUD) {
      float e0 = logf(s[0]), e1 = logf(s[1]);
      t0 = 2 * G0 * e0 + L0 * (e0 + e1);
      t1 = 2 * G0 * e1 + L0 * (e0 + e1);
    } else {
      float hard = p->kind == SNOW
          ? fminf(expf(10 * (1 - p->J)), 12) : 1;
      float J = s[0] * s[1];
      t0 = hard * (2 * G0 * (s[0] - 1) * s[0] + L0 * (J - 1) * J);
      t1 = hard * (2 * G0 * (s[1] - 1) * s[1] + L0 * (J - 1) * J);
    }
    float S[4] = {
      U[0] * U[0] * t0 + U[1] * U[1] * t1,
      U[0] * U[2] * t0 + U[1] * U[3] * t1, 0,
      U[2] * U[2] * t0 + U[3] * U[3] * t1 };
    S[2] = S[1];
    float c = -dt * w->vol * 4 * ih * ih;
    float A[4];
    for (int i = 0; i < 4; i++) A[i] = c * S[i] + w->mass * p->C[i];
    int bx = (int)(p->x * ih - .5f), by = (int)(p->y * ih - .5f);
    float ax = p->x * ih - bx, ay = p->y * ih - by;
    float wx[3] = { .5f * (1.5f - ax) * (1.5f - ax),
      .75f - (ax - 1) * (ax - 1), .5f * (ax - .5f) * (ax - .5f) };
    float wy[3] = { .5f * (1.5f - ay) * (1.5f - ay),
      .75f - (ay - 1) * (ay - 1), .5f * (ay - .5f) * (ay - .5f) };
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
      float dx = (i - ax) * h, dy = (j - ay) * h, q = wx[i] * wy[j];
      float *g = grid + 3 * ((bx + i) * n + by + j);
      g[0] += q * (w->mass * p->u + A[0] * dx + A[1] * dy);
      g[1] += q * (w->mass * p->v + A[2] * dx + A[3] * dy);
      g[2] += q * w->mass;
    }
  }

  // 2. 모눈에서 중력, 바닥, 발을 처리하기
  float push = 0, edge = fmaxf(w->edge, 2.5f * h);
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
    float *g = grid + 3 * (i * n + j);
    if (g[2] <= 0) continue;
    float m = g[2], u = g[0] / m, v = g[1] / m - 9.81f * dt;
    if (w->fr > 0) {
      float cx, cy;
      NEAREST(w, i * h, j * h, cx, cy);
      float dx = i * h - cx, dy = j * h - cy;
      float r = sqrtf(dx * dx + dy * dy);
      if (r < w->fr && r > 1e-9f) {
        float nx = dx / r, ny = dy / r;
        float ru = u - w->fu, rv = v - w->fv, vn = ru * nx + rv * ny;
        if (vn < 0) {               // 발 속으로 들어오면 막기
          float tu = ru - vn * nx, tv = rv - vn * ny;
          float tl = sqrtf(tu * tu + tv * tv) + 1e-12f;
          float k = fmaxf(0, 1 + .5f * vn / tl);
          float nu = w->fu + k * tu, nv = w->fv + k * tv;
          push += m * (v - nv) / dt;
          u = nu; v = nv;
        }
      }
    }
    if (j * h < edge && v < 0) {    // 바닥
      float k = fmaxf(0, 1 + w->floor_mu * v / (fabsf(u) + 1e-12f));
      u *= k; v = 0;
    }
    if (i * h < edge && u < 0) u = 0;   // 옆 벽
    if (i * h > w->size - edge && u > 0) u = 0;
    if (j > n - 4 && v > 0) v = 0;
    g[0] = u; g[1] = v;
  }
  w->push = push;                   // 발을 위로 미는 힘

  // 3. 모눈의 속도를 알갱이로 돌려주고 움직이기
  for (int k = 0; k < count; k++) {
    Particle *p = P + k;
    int bx = (int)(p->x * ih - .5f), by = (int)(p->y * ih - .5f);
    float ax = p->x * ih - bx, ay = p->y * ih - by;
    float wx[3] = { .5f * (1.5f - ax) * (1.5f - ax),
      .75f - (ax - 1) * (ax - 1), .5f * (ax - .5f) * (ax - .5f) };
    float wy[3] = { .5f * (1.5f - ay) * (1.5f - ay),
      .75f - (ay - 1) * (ay - 1), .5f * (ay - .5f) * (ay - .5f) };
    float u = 0, v = 0, B[4] = {0};
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) {
      float dx = (i - ax) * h, dy = (j - ay) * h, q = wx[i] * wy[j];
      float *g = grid + 3 * ((bx + i) * n + by + j);
      u += q * g[0];
      v += q * g[1];
      B[0] += q * g[0] * dx; B[1] += q * g[0] * dy;
      B[2] += q * g[1] * dx; B[3] += q * g[1] * dy;
    }
    p->u = u;
    p->v = v;
    for (int i = 0; i < 4; i++) p->C[i] = B[i] * 4 * ih * ih;
    p->x += dt * u;
    p->y += dt * v;
    float a = 1 + dt * p->C[0], b = dt * p->C[1];
    float c = dt * p->C[2], d = 1 + dt * p->C[3];
    float F[4] = { a * p->F[0] + b * p->F[2], a * p->F[1] + b * p->F[3],
                   c * p->F[0] + d * p->F[2], c * p->F[1] + d * p->F[3] };
    if (p->kind != JELLY) {
      float U[4], V[4], s[2];
      svd(F, U, s, V);
      rule(p, s, w);
      F[0] = U[0] * s[0] * V[0] + U[1] * s[1] * V[1];
      F[1] = U[0] * s[0] * V[2] + U[1] * s[1] * V[3];
      F[2] = U[2] * s[0] * V[0] + U[3] * s[1] * V[1];
      F[3] = U[2] * s[0] * V[2] + U[3] * s[1] * V[3];
    }
    memcpy(p->F, F, sizeof F);
    float lo = 2.6f * h, hi = w->size - 2.6f * h;
    p->x = fminf(fmaxf(p->x, lo), hi);
    p->y = fminf(fmaxf(p->y, lo), hi);
  }
}

// 여러 걸음을 한 번에. 발은 정해진 속도로 움직인다
void run(Particle *P, int count, World *w, float *grid,
         int steps, float *force) {
  float m = 2.6f * w->size / w->n;
  for (int k = 0; k < count; k++) {   // 모눈 밖으로 못 나가게
    P[k].x = fminf(fmaxf(P[k].x, m), w->size - m);
    P[k].y = fminf(fmaxf(P[k].y, m), w->size - m);
  }
  for (int s = 0; s < steps; s++) {
    step(P, count, w, grid);
    w->fx += w->fu * w->dt;
    w->fy += w->fv * w->dt;
    if (force) force[s] = w->push;
  }
}
