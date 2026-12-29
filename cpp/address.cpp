// 주소가 뭔지 눈으로 보기
// g++ -O2 cpp/address.cpp -o /tmp/address && /tmp/address
#include <cstdio>

int main() {
  double foot[4] = {1.0, 2.0, 3.0, 4.0};  // 발 네 개의 힘
  double* p = foot;                       // 첫 칸의 주소
  for (int i = 0; i < 4; i++)
    printf("foot[%d]: 시작에서 %2ld바이트, 값 %.0f\n",
           i, (char*)(p + i) - (char*)foot, *(p + i));

  float img[3 * 4];                       // 3줄 x 4칸 그림
  for (int y = 0; y < 3; y++)
    for (int x = 0; x < 4; x++)
      img[y * 4 + x] = 10 * y + x;        // 줄 x 너비 + 칸
  printf("2번째 줄 3번째 칸: %.0f\n", img[2 * 4 + 3]);
}
