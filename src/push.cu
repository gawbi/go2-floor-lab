// 바닥이 발을 미는 힘을, 로봇 수천 대분 한꺼번에

// 1. 저마다 자기 칸만 채운다
extern "C" __global__
void push(const float* z, float k,
          float* force, int n) {
  // 나는 몇 번째 일꾼인가?
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= n) return;

  float depth = 0.022f - z[i];
  force[i] = depth > 0 ? k * depth : 0;
}

// 2. 다 같이 한 칸에 더한다 (틀린 방법)
extern "C" __global__
void total_bad(const int* step, int* sum, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= n) return;
  sum[0] += step[i];
}

// 3. 한 명씩 차례로 더한다 (맞는 방법)
extern "C" __global__
void total_ok(const int* step, int* sum, int n) {
  int i = blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= n) return;
  atomicAdd(&sum[0], step[i]);
}
