// 작은 레이트레이서: 광선을 쏘아서 그리는 그림
// 빌드: gcc -O3 -march=native -ffast-math -shared -fPIC trace.c -o libtrace.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct { float x, y, z; } V3;
static inline V3 v3(float x, float y, float z) { return (V3){x, y, z}; }
static inline V3 add(V3 a, V3 b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V3 sub(V3 a, V3 b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V3 mul(V3 a, float s) { return v3(a.x * s, a.y * s, a.z * s); }
static inline V3 had(V3 a, V3 b) { return v3(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V3 cross(V3 a, V3 b) {
  return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
}
static inline V3 norm(V3 a) { return mul(a, 1 / sqrtf(dot(a, a) + 1e-20f)); }
static inline V3 mix(V3 a, V3 b, float t) { return add(mul(a, 1 - t), mul(b, t)); }

typedef struct { V3 base; float rough, metal; } Mat;
typedef struct { V3 lo, hi; int a, n; } Node;      // n > 0 이면 잎
typedef struct { uint32_t s; } Rng;
static inline float rnd(Rng *r) {
  r->s ^= r->s << 13; r->s ^= r->s >> 17; r->s ^= r->s << 5;
  return (r->s >> 8) * (1.f / 16777216);
}

// ---------- 삼각형을 상자로 묶어두기 (BVH) ----------
static V3 *P, *N; static int *M; static int nt = 0;
static int *ord = 0; static Node *nd = 0; static int nn;
static float *cen;
static int axis_;
static int cmp(const void *a, const void *b) {
  float x = cen[3 * *(int *)a + axis_], y = cen[3 * *(int *)b + axis_];
  return x < y ? -1 : x > y;
}
static int build(int a, int n) {
  int id = nn++;
  V3 lo = v3(1e9f, 1e9f, 1e9f), hi = v3(-1e9f, -1e9f, -1e9f);
  for (int i = a; i < a + n; i++) for (int k = 0; k < 3; k++) {
    V3 p = P[3 * ord[i] + k];
    lo = v3(fminf(lo.x, p.x), fminf(lo.y, p.y), fminf(lo.z, p.z));
    hi = v3(fmaxf(hi.x, p.x), fmaxf(hi.y, p.y), fmaxf(hi.z, p.z));
  }
  nd[id].lo = lo; nd[id].hi = hi;
  if (n <= 4) { nd[id].a = a; nd[id].n = n; return id; }
  V3 e = sub(hi, lo);
  axis_ = e.x > e.y && e.x > e.z ? 0 : (e.y > e.z ? 1 : 2);
  qsort(ord + a, n, sizeof(int), cmp);
  nd[id].n = 0;
  build(a, n / 2);
  nd[id].a = build(a + n / 2, n - n / 2);          // 오른쪽 아이의 번호
  return id;
}
void scene(const float *p, const float *n, const int *m, int count) {
  nt = count;
  P = realloc(P, sizeof(V3) * 3 * (nt + 1)); N = realloc(N, sizeof(V3) * 3 * (nt + 1));
  M = realloc(M, sizeof(int) * (nt + 1)); ord = realloc(ord, sizeof(int) * (nt + 1));
  nd = realloc(nd, sizeof(Node) * (2 * nt + 2)); cen = malloc(sizeof(float) * 3 * (nt + 1));
  for (int i = 0; i < nt; i++) {
    ord[i] = i; M[i] = m[i];
    for (int k = 0; k < 3; k++) {
      P[3 * i + k] = v3(p[9 * i + 3 * k], p[9 * i + 3 * k + 1], p[9 * i + 3 * k + 2]);
      N[3 * i + k] = v3(n[9 * i + 3 * k], n[9 * i + 3 * k + 1], n[9 * i + 3 * k + 2]);
    }
    for (int k = 0; k < 3; k++) cen[3 * i + k] = (p[9 * i + k] + p[9 * i + 3 + k] + p[9 * i + 6 + k]) / 3;
  }
  nn = 0;
  if (nt) build(0, nt);
  free(cen);
}

// ---------- 광선이 어디에 닿나 ----------
typedef struct { float t, u, v; int id; } Hit;     // id: 삼각형, -1 없음
static int first(V3 o, V3 d, float far, Hit *h, int any) {
  h->t = far; h->id = -1;
  if (!nt) return 0;
  V3 inv = v3(1 / d.x, 1 / d.y, 1 / d.z);
  int st[64], sp = 0;
  st[sp++] = 0;
  while (sp) {
    int id = st[--sp]; Node *q = nd + id;
    float x0 = (q->lo.x - o.x) * inv.x, x1 = (q->hi.x - o.x) * inv.x;
    float y0 = (q->lo.y - o.y) * inv.y, y1 = (q->hi.y - o.y) * inv.y;
    float z0 = (q->lo.z - o.z) * inv.z, z1 = (q->hi.z - o.z) * inv.z;
    float a = fmaxf(fmaxf(fminf(x0, x1), fminf(y0, y1)), fminf(z0, z1));
    float b = fminf(fminf(fmaxf(x0, x1), fmaxf(y0, y1)), fmaxf(z0, z1));
    if (b < 0 || a > b || a > h->t) continue;
    if (!q->n) { st[sp++] = q->a; st[sp++] = id + 1; continue; }
    for (int i = q->a; i < q->a + q->n; i++) {
      int k = ord[i];
      V3 e1 = sub(P[3 * k + 1], P[3 * k]), e2 = sub(P[3 * k + 2], P[3 * k]);
      V3 pv = cross(d, e2);
      float det = dot(e1, pv);
      if (fabsf(det) < 1e-12f) continue;
      float id_ = 1 / det;
      V3 tv = sub(o, P[3 * k]);
      float u = dot(tv, pv) * id_;
      if (u < 0 || u > 1) continue;
      V3 qv = cross(tv, e1);
      float v = dot(d, qv) * id_;
      if (v < 0 || u + v > 1) continue;
      float t = dot(e2, qv) * id_;
      if (t > 1e-4f && t < h->t) { h->t = t; h->id = k; h->u = u; h->v = v; if (any) return 1; }
    }
  }
  return h->id >= 0;
}

// ---------- 하늘, 땅 ----------
typedef struct {
  float cam[13];                  // 위치, 오른쪽, 위, 앞, 화각
  float sun[3], sun_col[3];       // 해의 방향과 색
  float sky_top[3], sky_low[3];
  float ground[3];                // 땅 색
  float wet;                      // 0 마름, 1 젖음
  float bump;                     // 울퉁불퉁한 정도
  float exposure;
} Scene;

static float hash2(int x, int y) {
  uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u;
  h = (h ^ (h >> 13)) * 1274126177u;
  return ((h ^ (h >> 16)) & 0xffffff) / 16777216.f;
}
static float noise(float x, float y) {
  int i = floorf(x), j = floorf(y);
  float a = x - i, b = y - j;
  a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b);
  return (1 - b) * ((1 - a) * hash2(i, j) + a * hash2(i + 1, j)) + b * ((1 - a) * hash2(i, j + 1) + a * hash2(i + 1, j + 1));
}
float height(float x, float y) {
  float h = 0, a = .5f, f = 3;
  for (int i = 0; i < 6; i++) { h += a * noise(x * f + 7 * i, y * f - 3 * i); a *= .5f; f *= 2.03f; }
  return h;
}
static V3 sky(const Scene *s, V3 d, int sun) {
  float t = powf(fmaxf(d.z, 0), .55f);
  V3 c = mix(v3(s->sky_low[0], s->sky_low[1], s->sky_low[2]), v3(s->sky_top[0], s->sky_top[1], s->sky_top[2]), t);
  if (sun) {
    float k = dot(d, v3(s->sun[0], s->sun[1], s->sun[2]));
    if (k > .9985f) c = add(c, mul(v3(s->sun_col[0], s->sun_col[1], s->sun_col[2]), 60));
  }
  return c;
}
static V3 cosine(V3 n, Rng *r) {
  float a = 6.2831853f * rnd(r), z = 2 * rnd(r) - 1, q = sqrtf(fmaxf(0, 1 - z * z));
  return norm(add(n, v3(q * cosf(a), q * sinf(a), z)));
}
static V3 halfway(V3 n, float rough, Rng *r) {      // 거칠수록 넓게 퍼지는 방향
  float a = rough * rough, e = rnd(r), p = 6.2831853f * rnd(r);
  float c = sqrtf((1 - e) / (1 + (a * a - 1) * e + 1e-9f)), s = sqrtf(fmaxf(0, 1 - c * c));
  V3 t = fabsf(n.z) < .9f ? norm(cross(n, v3(0, 0, 1))) : norm(cross(n, v3(1, 0, 0))), b = cross(n, t);
  return norm(add(add(mul(t, s * cosf(p)), mul(b, s * sinf(p))), mul(n, c)));
}
// 빛 하나가 눈으로 얼마나 오나 (퍼지는 빛 + 반짝이는 빛)
static V3 shade(Mat m, V3 n, V3 v, V3 l) {
  float nl = dot(n, l), nv = fmaxf(dot(n, v), 1e-3f);
  if (nl <= 0) return v3(0, 0, 0);
  V3 h = norm(add(v, l));
  float nh = fmaxf(dot(n, h), 0), vh = fmaxf(dot(v, h), 0);
  float a = fmaxf(m.rough * m.rough, .02f), a2 = a * a, q = nh * nh * (a2 - 1) + 1;
  float D = a2 / (3.14159f * q * q), k = (m.rough + 1) * (m.rough + 1) / 8;
  float G = nl / (nl * (1 - k) + k) * nv / (nv * (1 - k) + k);
  V3 f0 = mix(v3(.04f, .04f, .04f), m.base, m.metal);
  V3 F = add(f0, mul(sub(v3(1, 1, 1), f0), powf(1 - vh, 5)));
  V3 dif = mul(m.base, (1 - m.metal) / 3.14159f);
  return mul(add(dif, mul(F, D * G / (4 * nl * nv + 1e-4f))), nl);
}

// bounce 0: 바로 보이는 것만. 1 이상: 빛이 튀는 것까지
static V3 trace(const Scene *s, const Mat *mats, V3 o, V3 d, int bounce, int shadow, Rng *r) {
  V3 L = v3(0, 0, 0), T = v3(1, 1, 1), sun = v3(s->sun[0], s->sun[1], s->sun[2]);
  V3 sc = v3(s->sun_col[0], s->sun_col[1], s->sun_col[2]);
  for (int b = 0;; b++) {
    Hit h;
    float tg = d.z < -1e-5f ? -o.z / d.z : 1e9f;
    int hit = first(o, d, tg, &h, 0);
    if (!hit && tg > 60) return add(L, had(T, sky(s, d, 0)));
    V3 p, n; Mat m;
    if (hit) {
      p = add(o, mul(d, h.t));
      n = norm(add(add(mul(N[3 * h.id], 1 - h.u - h.v), mul(N[3 * h.id + 1], h.u)), mul(N[3 * h.id + 2], h.v)));
      m = mats[M[h.id]];
      if (dot(n, d) > 0) n = mul(n, -1);
    } else {                                       // 땅
      p = add(o, mul(d, tg));
      float e = .004f, z = height(p.x, p.y);
      float hx = height(p.x + e, p.y) - z, hy = height(p.x, p.y + e) - z;
      float pool = s->wet > .5f ? fminf(fmaxf((.40f + .10f * (s->wet - .5f) - z) * 40, 0), 1) : 0;
      float bump = s->bump * (1 - pool);
      n = norm(v3(-hx / e * bump, -hy / e * bump, 1));
      m.base = mul(v3(s->ground[0], s->ground[1], s->ground[2]), .55f + .9f * z);
      // 젖으면 어두워지고, 매끈해진다
      m.base = mul(m.base, 1 - .5f * s->wet);
      m.rough = .95f - .7f * s->wet;
      // 웅덩이는 거의 거울
      m.rough = m.rough * (1 - pool)
              + .03f * pool;
      m.metal = 0;
      if (dot(n, d) > 0) n = v3(0, 0, 1);
    }
    V3 v = mul(d, -1), q = add(p, mul(n, 2e-4f));
    // 해에서 오는 빛
    V3 l = norm(add(sun, mul(cosine(sun, r), shadow ? .03f : 0)));
    Hit z;
    if (!shadow || !first(q, l, 1e9f, &z, 1)) L = add(L, had(T, had(shade(m, n, v, l), mul(sc, 3.14159f))));
    if (b >= bounce) {                             // 나머지 빛은 대충 하늘색으로
      V3 amb = mul(mix(v3(s->sky_low[0], s->sky_low[1], s->sky_low[2]), v3(s->sky_top[0], s->sky_top[1], s->sky_top[2]), .5f), (.35f + .25f * n.z) * (bounce ? .5f : 1));
      return add(L, had(T, had(m.base, amb)));
    }
    // 다음 방향 고르기: 반짝 반사 또는 퍼지는 반사
    V3 f0 = mix(v3(.04f, .04f, .04f), m.base, m.metal);
    float fr = powf(1 - fmaxf(dot(n, v), 0), 5);
    V3 F = add(f0, mul(sub(v3(1, 1, 1), f0), fr * (1 - .7f * m.rough)));
    float ps = fminf(fmaxf((F.x + F.y + F.z) / 3, .05f), 1);
    if (m.metal > .5f) ps = 1;
    if (rnd(r) < ps) {
      V3 hh = halfway(n, m.rough, r);
      d = norm(sub(mul(hh, 2 * dot(v, hh)), v));
      if (dot(d, n) <= 0) return L;
      T = mul(had(T, F), 1 / ps);
    } else {
      d = cosine(n, r);
      T = mul(had(T, mul(m.base, 1 - m.metal)), 1 / (1 - ps));
    }
    o = q;
    float k = fmaxf(T.x, fmaxf(T.y, T.z));
    if (b > 2) { if (rnd(r) > k) return L; T = mul(T, 1 / k); }
  }
}

// 그림 한 장. acc에는 밝기의 합이 쌓인다 (이어서 그릴 수 있게)
void render(int W, int H, const Scene *s, const float *mat5, int nm, int spp, int start, int bounce, int shadow, float *acc) {
  const float *c = s->cam;
  Mat *mats = malloc(sizeof(Mat) * (nm + 1));
  for (int i = 0; i < nm; i++) mats[i] = (Mat){v3(mat5[5 * i], mat5[5 * i + 1], mat5[5 * i + 2]), mat5[5 * i + 3], mat5[5 * i + 4]};
  V3 o = v3(c[0], c[1], c[2]), R = v3(c[3], c[4], c[5]), U = v3(c[6], c[7], c[8]), F = v3(c[9], c[10], c[11]);
  float th = c[12], asp = (float)W / H;
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
    V3 sum = v3(0, 0, 0);
    Rng r = { (uint32_t)(y * 73856093) ^ (uint32_t)(x * 19349663) ^ (uint32_t)((start + 1) * 83492791u) | 1 };
    for (int i = 0; i < 6; i++) rnd(&r);
    for (int k = 0; k < spp; k++) {
      float a = (2 * (x + rnd(&r)) / W - 1) * th * asp, b = (1 - 2 * (y + rnd(&r)) / H) * th;
      V3 q = trace(s, mats, o, norm(add(F, add(mul(R, a), mul(U, b)))), bounce, shadow, &r);
      float m = fmaxf(q.x, fmaxf(q.y, q.z));
      if (m > 8) q = mul(q, 8 / m);                // 너무 밝은 점 누르기
      sum = add(sum, q);
    }
    float *w = acc + 3 * (y * W + x);
    w[0] += sum.x; w[1] += sum.y; w[2] += sum.z;
  }
  free(mats);
}
