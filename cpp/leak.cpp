// 빌린 메모리를 안 돌려주면
// g++ -O2 cpp/leak.cpp -o /tmp/leak && /tmp/leak
#include <cstdio>
#include <cstring>
#include <vector>

double used_mb() {                 // 지금 쓰는 메모리
  FILE* f = fopen("/proc/self/statm", "r");
  long all, now;
  int ok = fscanf(f, "%ld %ld", &all, &now);
  fclose(f);
  return ok == 2 ? now * 4096 / 1e6 : 0;
}

float borrow_and_forget(int i) {
  float* photo = new float[225000];     // 빌리고
  memset(photo, 1, 225000 * 4);         // 쓰고
  return photo[i];
}                                       // 안 돌려줌!

float borrow_and_return(int i) {
  std::vector<float> photo(225000, 1.f);
  return photo[i];
}                                       // 끝나면 저절로 돌려줌

int main() {
  float sum = 0;
  double start = used_mb();
  for (int i = 0; i < 1000; i++) sum += borrow_and_return(i);
  printf("vector로 천 장: %4.0f MB 늘어남\n", used_mb() - start);
  start = used_mb();
  for (int i = 0; i < 1000; i++) sum += borrow_and_forget(i);
  printf("new로 천 장:    %4.0f MB 늘어남\n", used_mb() - start);
  return sum > 0 ? 0 : 1;
}
