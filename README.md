# Go2 바닥 실험장: 영상에 나온 코드 (20분판)

Unitree Go2를 MuJoCo에서 걷게 하고, 바닥의 마찰과 흙을 바꿔 가며 실험하는 20분짜리 영상 묶음의 코드예요. 0편부터 22편까지와 논문 6편에 나온 코드이고, `src/`에 파일 227개가 들어 있어요.
영상 화면에 보이는 코드가 그대로 들어 있어요. 그래픽카드 없이, CPU만으로 돌아가요.
우분투(Linux), 윈도우의 WSL, 맥에서 하면 편해요.

어느 편에 어떤 파일이 나왔는지는 [FILES.md](FILES.md)에, 공부 순서는 [STUDY.md](STUDY.md)에 있어요. 영상 파일(`videos/`)은 이 저장소에 없어요.

## 직접 만든 것과 받아 온 것

커밋이 하나뿐이라 만든 과정은 기록에 없어요. 저장소에서 확인되는 것만 적어요.

- `src/`의 예제와 `ros/`의 ROS 2 노드, `cpp/`의 C++ 예제, `usd/`의 장면 파일은 이 저장소에서 쓴 거예요.
- MuJoCo 4.2.0 엔진의 마찰 규칙을 고치는 패치(`patches/friction_rules.patch`)와 옴니버스 확장 기능 `exts/farm.soil.tools`(0.2.0)도 들어 있어요.
- Go2 모델과 걷기 정책은 받아 와요. `mujoco_menagerie`, `newton-assets`, `rl_sar`를 아래 2번에서 따로 내려받아요.

## 솔직하게 적어두는 것

- 걸린 시간은 컴퓨터마다 달라요. 점수는 거의 같게 나와야 해요.
- 예전 짧은 영상과 다른 곳이 있어요. 5편과 16편의 흙은 한 박자 전의 발 위치로 힘을 계산하고 있었어요.
  지금 코드는 고친 거예요. 예전 21편의 “브레이크만 잡고 멈추기”는 넘어질 때가 있어서,
  서고 나서 앉기(`ros/safe_stop.py`)로 바꿨어요.
  22편의 확장 기능 0.1.0에는 버그가 넷 있었고, 여기 든 건 고친 0.2.0이에요.
- 5편 흙의 “속도에 비례하는 힘”은 재보니 네 배쯤 셌어요. 논문 2편의 `src/fast_soil.py`가 고친 버전이에요.
- 22편의 창(`exts/farm.soil.tools/farm/soil/tools/extension.py`)은 가짜 화면으로만 시험했어요. 진짜 Isaac Sim에서 처음 켤 때는 눈으로 확인하세요.
- `src/push.cu`는 CUDA 코드인데, 저는 그래픽카드가 없어서 CPU로 흉내 내서만 확인했어요.
- 논문 4의 시험 그림은 진짜 사진이 아니라 블렌더로 그린 그림이에요. 그 파일(`data/soil_photos.npz`)은 이 저장소에 들어 있지 않아요.
- 6편의 Isaac Lab 학습은 공식 저장소에서, 7편은 프롬프트 파일로 진행해요.

## 1. 1분 만에 시작하기 (0편)

이 폴더 안에서 차례대로 쳐요.

```
pip install numpy mujoco onnxruntime
python src/first_world.py
```

공이 떨어지는 숫자가 나오면 성공이에요.

## 2. Go2 데려오기 (1편부터)

```
git clone --depth 1 https://github.com/google-deepmind/mujoco_menagerie.git
git clone --depth 1 https://github.com/newton-physics/newton-assets.git
pip install imageio imageio-ffmpeg     # 영상으로 저장할 때 써요
python src/walk.py
```

마지막 줄은 걷는 영상까지 만들어요. 그래픽카드가 없으면 3분쯤 걸려요.
화면이 없는 서버라면 앞에 `MUJOCO_GL=egl`을 붙여보세요.

`uv`를 쓴다면 먼저 `uv venv`, `source .venv/bin/activate`를 하고
`pip` 대신 `uv pip`를 쓰면 돼요.

17편의 다른 정책 두 개는 이것도 받아야 해요.

```
git clone --depth 1 https://github.com/fan-ziqi/rl_sar.git
```

## 3. 더 깔 것

필요할 때 하나씩 까세요. 어느 파일에 뭐가 필요한지는 FILES.md의 오른쪽 칸에 있어요.

| 이름 | 어디서 |
|---|---|
| `jax optax` | 6편, 17편, 논문 1, 4, 5, 6 |
| `warp-lang` | 15편, 20편 |
| `mujoco-warp` | 논문 3 (4.2.0으로 맞추기) |
| `usd-core` | 8편, 10편, 22편 |
| `trimesh scipy coacd fast-simplification` | 10편, 18편 |
| `scikit-learn` | 논문 1, 논문 2 |
| `numba` | 논문 3 |
| `cyclonedds` | 9편 |
| `pybind11` 그리고 g++ | 16편 |
| `vulkan wgpu` 그리고 `glslangValidator` | 20편 |
| `imageio imageio-ffmpeg` | 영상으로 저장할 때 |

## 4. C 파일 번역하기 (13편, 14편, 논문 2, 논문 4)

```
sh src/build_c.sh
```

`gcc`가 없다고 나오면 우분투는 `sudo apt install build-essential`.

## 5. 블렌더 방 (18편의 make_bucket.py, many_buckets.py)

블렌더 파이썬 패키지는 파이썬 3.13이 필요해서 방을 따로 만들어요.

```
uv venv --python 3.13 blend
source blend/bin/activate
uv pip install bpy
python src/make_bucket.py
deactivate
```

그다음 원래 방으로 돌아와서 `python src/add_physics.py`.

## 6. MuJoCo 엔진 고치기 (19편)

FILES.md에 “고친 엔진”이라고 적힌 파일들에 필요해요.

```
git clone --depth 1 -b 4.2.0 https://github.com/google-deepmind/mujoco.git engine
cd engine
git apply ../patches/friction_rules.patch
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DMUJOCO_BUILD_TESTS=OFF -DMUJOCO_BUILD_EXAMPLES=OFF \
      -DMUJOCO_BUILD_SIMULATE=OFF -DMUJOCO_BUILD_STUDIO=OFF
cmake --build build --target mujoco
```

만들어진 `build/lib/libmujoco.so.4.2.0`을, 설치된 `mujoco` 파이썬 폴더의
**복사본**에 넣고 `PYTHONPATH`로 그 복사본을 가리키세요. 쓰던 것을 덮어쓰지 마세요.
설치된 mujoco도 4.2.0이어야 해요.

## 7. ROS 2 (9편의 두 파일, 21편, 논문 5의 두 파일)

우분투 24.04라면 공식 설치 방법을 써도 돼요. 저는 이렇게 깔았어요.

```
micromamba create -n ros -c conda-forge \
    -c https://conda.anaconda.org/robostack-jazzy \
    python=3.12 ros-jazzy-ros-base ros-jazzy-rmw-cyclonedds-cpp
micromamba activate ros
python -m pip install mujoco onnxruntime
```

```
python ros/go2_sim.py       # 창 1: 로봇
python ros/go2_policy.py    # 창 2: 정책
python ros/go2_steer.py     # 창 3: 똑바로 가게 방향 잡기
```

이 폴더(`src`의 위)에서 실행해야 로봇 파일을 찾아요.
한 번에 켜기: `ros2 launch ros/go2.launch.py speed:=0.6`

## 8. 오래 걸리는 것

| 파일 | 걸린 시간 (CPU 두 칸) |
|---|---|
| `src/fake_eyes.py`, `src/tuned_eyes.py` | 한 시간쯤, 30분쯤. 배운 눈이 `results/eyes_net.npz`에 들어 있어서 `few_photos.py`부터 해봐도 돼요 |
| `src/learned_sand.py` | 15분쯤 (바쁘면 한 시간). 결과가 `results`에 들어 있어서 안 돌려도 돼요 |
| `src/tiny_ppo.py`, `src/tiny_rma.py`, `src/late_lesson.py` | 5~10분 |
| `src/rft.py`, `src/fast_press.py` | 5분쯤 |
