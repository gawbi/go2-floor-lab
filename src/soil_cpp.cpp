// 5편의 흙을 C++로 옮긴 것. 하는 일은 soil.py와 똑같다
#include <mujoco/mujoco.h>
#include <pybind11/pybind11.h>
#include <algorithm>
#include <cmath>

namespace py = pybind11;

class Soil {
 public:
  Soil(double k, double mu, double c, double slow, bool memory, bool fresh)
      : k_(k), mu_(mu), c_(c), slow_(slow), memory_(memory), fresh_(fresh) {}

  // 물리 계산 직전마다 불린다
  void apply(size_t model, size_t data) {
    auto* m = reinterpret_cast<
        const mjModel*>(model);
    auto* d = reinterpret_cast<
        mjData*>(data);
    if (foot_[0] < 0) find_feet(m);
    if (fresh_) mj_forward(m, d);  // 지금 자세로 새로 계산
    mju_zero(d->xfrc_applied, 6 * m->nbody);

    for (int i = 0; i < 4; i++) {
      const int g = foot_[i], body = m->geom_bodyid[g];
      const double* p = d->geom_xpos + 3 * g;
      double v[6];
      mj_objectVelocity(m, d, mjOBJ_GEOM, g, v, 0);

      const double depth = kFootR - p[2];
      if (depth <= 0) {            // 발이 땅 위에
        deepest_[i] = 0;
        continue;
      }
      double top = std::max(deepest_[i], depth);
      deepest_[i] = top;

      double up = k_ * depth;  // 스프링이면 끝
      if (memory_) {           // 흙은 다르다
        double back = top - depth;
        up = k_ * top - 4 * k_ * back;
        up = std::max(up, 0.);
      }
      if (v[5] < 0)            // 들어갈 때만
        up += c_ * -v[5];

      const double side = std::max(std::hypot(v[3], v[4]), slow_);
      const double grip = mu_ * up / side;
      const double F[3] = {-grip * v[3], -grip * v[4], up};

      double arm[3], twist[3];
      mju_sub3(arm, p, d->xipos + 3 * body);
      mju_cross(twist, arm, F);
      mju_addTo3(d->xfrc_applied + 6 * body, F);
      mju_addTo3(d->xfrc_applied + 6 * body + 3, twist);
    }
  }

 private:
  void find_feet(const mjModel* m) {
    const char* name[4] = {"FL", "FR", "RL", "RR"};
    for (int i = 0; i < 4; i++)
      foot_[i] = mj_name2id(m, mjOBJ_GEOM, name[i]);
  }

  static constexpr double kFootR = 0.022;
  double k_, mu_, c_, slow_;
  bool memory_, fresh_;
  double deepest_[4] = {0, 0, 0, 0};
  int foot_[4] = {-1, -1, -1, -1};
};

PYBIND11_MODULE(soil_cpp, m) {
  py::class_<Soil>(m, "Soil")
      .def(py::init<double, double, double,
                    double, bool, bool>(),
           py::arg("k"),
           py::arg("mu") = .6,
           py::arg("c") = 60,
           py::arg("slow") = .1,
           py::arg("memory") = true,
           py::arg("fresh") = true)
      .def("apply", &Soil::apply);
}
