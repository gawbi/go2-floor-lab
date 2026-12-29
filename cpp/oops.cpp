// 한 칸 넘어가서 쓰는 버그, 그리고 그걸 잡아주는 도구
// g++ -g -fsanitize=address cpp/oops.cpp -o /tmp/oops && /tmp/oops
#include <cstdio>
#include <vector>

int main() {
  std::vector<double> force(4, 37.3);
  double total = 0;
  for (int i = 0; i <= 4; i++)
    total += force[i];
  printf("다리 네 개의 힘: %.1f N\n", total);
}
