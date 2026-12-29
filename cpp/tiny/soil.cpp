// 주방: 어떻게 하는지는 여기에
#include "soil.h"
#include <algorithm>
double soil_force(double depth, double k) {
  return std::max(k * depth, 0.0);
}
