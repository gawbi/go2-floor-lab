// 네모난 모래판을 가로로 걷기, 세로로 걷기
float by_row(const float* u, int H, int W) {
  float s = 0;
  for (int y = 0; y < H; y++)
    for (int x = 0; x < W; x++) s += u[y * W + x];
  return s;
}
float by_col(const float* u, int H, int W) {
  float s = 0;
  for (int x = 0; x < W; x++)
    for (int y = 0; y < H; y++) s += u[y * W + x];
  return s;
}
