// 흙을 MuJoCo 플러그인으로. 엔진 코드는 한 줄도 안 바꾼다
#include <mujoco/mujoco.h>
#include <algorithm>
#include <cmath>
#include <cstdlib>

namespace {

constexpr double kFootR = 0.022;
const char* kFeet[4] = {"FL", "FR", "RL", "RR"};

// XML에 적힌 숫자를 읽는다
double Num(const mjModel* m, int id, const char* key) {
  return std::atof(mj_getPluginConfig(m, id, key));
}

// 발마다 "제일 깊이 들어간 곳"을 기억한다: 숫자 4개
int NState(const mjModel*, int) { return 4; }

void Reset(const mjModel*, mjtNum* state, void*, int) {
  mju_zero(state, 4);
}

// 힘 계산: 5편의 흙과 같은 식
void Compute(const mjModel* m, mjData* d, int id, int) {
  const double k = Num(m, id, "k");
  const double mu = Num(m, id, "mu");
  mjtNum* deepest =
      d->plugin_state + m->plugin_stateadr[id];

  for (int i = 0; i < 4; i++) {
    int g = mj_name2id(m, mjOBJ_GEOM, kFeet[i]);
    const mjtNum* p = d->geom_xpos + 3 * g;
    double depth = kFootR - p[2];
    if (depth <= 0) {
      deepest[i] = 0;
      continue;
    }
    double v[6];
    mj_objectVelocity(m, d, mjOBJ_GEOM, g, v, 0);

    double top = std::max<double>(deepest[i], depth);
    deepest[i] = top;
    double up = k * top - 4 * k * (top - depth);
    up = std::max(up, 0.);
    if (v[5] < 0) up += 60 * -v[5];

    double side = std::max(std::hypot(v[3], v[4]), .1);
    double grip = mu * up / side;
    mjtNum F[3] = {-grip * v[3], -grip * v[4], up};
    mjtNum zero[3] = {0, 0, 0};
    mj_applyFT(m, d, F, zero, p, m->geom_bodyid[g],
               d->qfrc_passive);
  }
}

}  // namespace

// 라이브러리를 부르는 순간 엔진에 등록된다
mjPLUGIN_LIB_INIT(farm_soil) {
  static const char* keys[] = {"k", "mu"};
  mjpPlugin plugin;
  mjp_defaultPlugin(&plugin);
  plugin.name = "farm.soil";
  plugin.capabilityflags = mjPLUGIN_PASSIVE;
  plugin.nattribute = 2;
  plugin.attributes = keys;
  plugin.nstate = NState;
  plugin.init = [](const mjModel*, mjData*, int) {
    return 0;
  };
  plugin.reset = Reset;
  plugin.compute = Compute;
  mjp_registerPlugin(&plugin);
}
