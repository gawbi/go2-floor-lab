# Go2 바닥 실험장: 공부 순서표

영상 한 편 = 20분. 이렇게 하면 돼요.

1. `videos/`에서 영상을 열어요 (VS Code에서 그냥 클릭하면 재생돼요).
2. 영상에 나온 파일을 `src/`에서 열고, 터미널에서 직접 돌려요.
3. 숫자 하나를 바꿔서 다시 돌려요. 결과가 어떻게 변했는지 아래 메모 칸에 적어요.
4. 다 했으면 `[ ]`를 `[x]`로 바꿔요.

처음 한 번만: README.md의 1번, 2번을 따라 설치해요.
복습은 `한_장_정리_모음.pdf`로.


## [ ] 0편. Go2 바닥 실험장 전체 그림

- 영상: `videos/20분_00_전체그림.mp4`
- 핵심 3개: 세상은 세 줄, 수식은 문장, 한 번에 하나만
- 돌려볼 것:
  - `python src/first_world.py`  세 줄로 만든 첫 번째 세상: 1 m에서 공 떨어뜨리기
  - `python src/one_at_a_time.py`  네 가지를 한꺼번에 바꿨더니 넘어졌다. 범인은 누구?
  - `python src/walk.py`  Go2를 20초 걷게 하고 영상으로 저장해요.
- 내 메모: 


## [ ] 1편. 공식 Go2 걷게 하기

- 영상: `videos/20분_01_공식_Go2_걷게하기.mp4`
- 핵심 3개를 수식, 숫자, 코드로. 값은 전부 직접 돌린 결과
- 돌려볼 것:
  - `python src/brain_by_hand.py`  정책을 곱하기와 더하기만으로 따라 해봐요.
  - `python src/preflight.py`  걷기 전에 하는 다섯 가지 검사.
  - `python src/stand.py`  서 있기만 해도 드는 힘과, 스프링이 처지는 각도.
  - `python src/straight.py`  휘는 로봇을 한 줄로 똑바로 걷게 해요.
  - `python src/walk.py`  Go2를 20초 걷게 하고 영상으로 저장해요.
- 내 메모: 


## [ ] 2편. 채점기 만들기

- 영상: `videos/20분_02_채점기_만들기.mp4`
- 핵심 3개: 성공을 식으로, 운을 숫자로, 자부터 의심
- 돌려볼 것:
  - `python src/check_score.py`  채점기 검사: 정답을 아는 문제 4개.
  - `python src/peek.py`  중간에 점수판을 훔쳐보면 얼마나 속을까?
  - `python src/score.py`  Go2를 100번 걷게 하고 성공 횟수를 세요.
  - `python src/luck.py`  운이 점수를 얼마나 흔드나. 진짜 실력을 아는 로봇으로 실험해요.
- 내 메모: 


## [ ] 3편. 마찰만 바꿔보기

- 영상: `videos/20분_03_마찰만_바꿔보기.mp4`
- 핵심 3개: 마찰은 한계, 하나만 바꾸기, 왜까지 가기
- 돌려볼 것:
  - `python src/sweep_friction.py`  마찰만 바꿔가며 12칸 x 100번.
  - `python src/cliff.py`  절벽의 위치와 가파름을 식으로 찾아요.
  - `python src/halve.py`  절벽을 반씩 좁혀서 찾아요. 전부 돌려보지 않아도 돼요.
  - `python src/two_at_once.py`  두 개를 한꺼번에 바꾸면 범인을 못 찾아요.
  - `python src/slip.py`  1 m 가는 동안 발이 얼마나 헛도나.
  - `python src/stop.py`  미끄러지다 멈추는 거리. 식과 시뮬레이터를 비교해요.
  - `python src/again.py`  절벽 위치 0.256은 얼마나 믿을 만할까? 다시 뽑기로 확인해요.
  - `python src/slope_box.py`  마찰이 진짜 먹혔는지, 답을 아는 문제로 확인해요.
  - `python src/slope_walk.py`  오르막에서는 절벽이 어디로 옮겨갈까?
- 내 메모: 


## [ ] 4편. 진짜 흙 재보기

- 영상: `videos/20분_04_진짜_흙_재보기.mp4`
- 핵심 3개: 나눗셈으로 재기, 로그로 펴기, 폭까지 결정하기
- 돌려볼 것:
  - `python src/soil_sheet.py`  기록표를 읽어서 흙마다 마찰과 단단함을 정리해요.
  - `python src/fit_soil.py`  잰 값으로 흙의 단단함 k와 n을 구해요.
  - `python src/line_by_hand.py`  제일 잘 맞는 선을 손으로 구해요. fit_soil.py와 같은 답이 나와야 해요.
  - `python src/pull_angle.py`  줄을 비스듬히 당기면 마찰이 얼마나 틀리게 나올까?
  - `python src/mix.py`  잰 값에는 폭이 있어요. 그 폭을 그대로 시뮬에 넣어요.
- 내 메모: 


## [ ] 5편. 꺼지는 바닥 만들기

- 영상: `videos/20분_05_꺼지는_바닥_만들기.mp4`
- 핵심 3개: 흙은 네 줄, 힘은 제때, 못 하는 것 적기
- 돌려볼 것:
  - `python src/soil.py`  꺼지는 바닥. 발이 들어간 깊이로 힘을 계산해요.
  - `python src/check_soil.py`  바닥 검사 5개: 로봇 없이, 발 하나(무게 7.5 kg)로 먼저 확인해요.
  - `python src/walk_soil.py`  꺼지는 바닥 위에서 채점해요.
  - `python src/late_force.py`  힘을 한 박자 늦게 계산하면 왜 터질까?
  - `python src/loop.py`  한 번 밟았다 떼면 흙이 에너지를 얼마나 돌려줄까?
  - `python src/creep.py`  비탈에 세워두면 이 흙은 조금씩 흘러내려요.
  - `python src/my_soils.py`  4편에서 잰 세 흙 위를 걷게 해봐요.
  - `python src/thud.py`  콘크리트와 흙, 발이 받는 충격을 비교해요.
- 내 메모: 


## [ ] 6편. 로봇 다시 학습시키기

- 영상: `videos/20분_06_로봇_다시_학습시키기.mp4`
- 핵심 3개: 조금씩 고치기, 점수표가 전부, 섞고 숨기기
- 돌려볼 것:
  - `python src/tiny_ppo.py`  GPU 없이 하는 강화학습. 막대를 세운 채로 가운데까지 가기.
  - `python src/bad_reward.py`  점수표를 잘못 쓰면: 칭찬 없이 벌점만 주는 세상.
  - `python src/policies.py`  걷기 정책 세 개를 같은 모양의 플러그로 만들기
  - `python src/score.py`  Go2를 100번 걷게 하고 성공 횟수를 세요.
- 내 메모: 


## [ ] 7편. 실물과 비교하기

- 영상: `videos/20분_07_실물과_비교하기.mp4`
- 핵심 3개: 등수로 비교, 어디가 아픈지 찾기, 안전 먼저
- 돌려볼 것:
  - `python src/guard.py`  넘어지기 전에 알아채고 눕히는 안전장치.
  - `python src/motor_curve.py`  진짜 모터는 빨리 돌수록 힘이 약해져요. 그걸 넣으면?
  - `python src/motor_id.py`  진짜 로봇의 모터는 얼마나 무거울까?
  - `python src/ranks.py`  등수가 얼마나 같은지, 그리고 우연히 맞을 확률.
  - `python src/soft_start.py`  켜는 순간이 제일 위험해요. 확 세우기 vs 천천히 세우기.
  - `python src/abba.py`  배터리가 닳는 동안 두 정책을 공평하게 비교하기.
  - `python src/late_angle.py`  늦음을 각도로 바꿔 보기. 걸음 한 바퀴를 360도라고 할 때.
  - `python src/rank_check.py`  두 시험장의 등수가 얼마나 같은지 숫자로 재기
  - `python src/tornado.py`  무엇이 틀렸을 때 제일 많이 달라질까? 하나씩 조금씩 틀어봐요.
- 내 메모: 


## [ ] 8편. OpenUSD

- 영상: `videos/20분_08_OpenUSD.mp4`
- 핵심 3개: 덮어쓰기, 자리와 단위, 도장으로 깔기
- 돌려볼 것:
  - `python src/usd_first.py`  첫 USD 파일: 흙판 하나에 마찰까지 넣기
  - `python src/usd_layers.py`  레이어로 덮어쓰기: 원본은 그대로, 비 온 날만 바꾸기
  - `python src/usd_who.py`  같은 마찰을 여섯 군데에 적으면 누가 이길까?
  - `python src/usd_why.py`  이 값, 어디서 왔지? 값이 이상할 때 제일 먼저 돌려요.
  - `python src/usd_matrix.py`  USD의 자리 계산을 손으로 해보고 맞는지 확인하기.
  - `python src/usd_many.py`  돌멩이 깔기: 하나씩 놓기 vs 목록 하나로 놓기.
  - `python src/usd_zone.py`  큰 농장: 문만 열어두고, 필요한 구역만 들어가기.
  - `python src/check_asset.py`  에셋 검사기: 시뮬레이션에 넣기 전에 확인
  - `python src/asset_pipeline.py`  3D 모델을 시뮬레이션용 에셋으로 바꾸기
  - `python src/usd_scale.py`  로봇을 10% 키우면 무게와 돌리기 힘은 얼마나 늘까?
  - `python src/usd_variant.py`  한 파일에 마른 흙, 젖은 흙, 진흙을 담기
- 내 메모: 


## [ ] 9편. ROS 2와 통신 지연

- 영상: `videos/20분_09_ROS2와_통신지연.mp4`
- 핵심 3개: 네 단어, 늦음 예산, 새것만 듣기
- 돌려볼 것:
  - `python src/dds_ping.py`  ROS 2 밑에서 일하는 통신(DDS)의 왕복 시간 재기
  - `python src/shm_ping.py`  같은 컴퓨터 안이라면: 메모리를 같이 쓰기
  - `python src/wait_line.py`  컴퓨터가 바빠질수록 줄은 얼마나 길어질까?
  - `python src/on_time.py`  5 ms마다 일어나기로 했는데, 정말 제때 일어날까?
  - `python src/clock_sync.py`  두 컴퓨터의 시계가 얼마나 어긋났는지, 편지만으로 알아내기.
  - `python src/late_shake.py`  일정하게 늦는 것과 들쭉날쭉 늦는 것, 뭐가 더 나쁠까?
  - `ros/old_news.py`  줄이 길면 얼마나 옛날 소식을 볼까? 진짜 ROS 2로 재기.
  - `ros/two_jobs.py`  카메라를 켜니 로봇이 비틀거려요. 왜? 진짜 ROS 2로 재기.
- 내 메모: 


## [ ] 10편. Isaac Sim

- 영상: `videos/20분_10_Isaac_Sim과_확장기능.mp4`
- 핵심 3개: 시계 세 개, 그림을 물건으로, 데이터 공장
- 돌려볼 것:
  - `python src/clocks.py`  시뮬 속 시간은 진짜보다 몇 배 빨리 갈까?
  - `python src/cup.py`  컵에 공을 떨어뜨려요. 부딪히는 모양에 따라 결과가 달라져요.
  - `python src/shape_cost.py`  부딪히는 모양이 복잡하면 얼마나 느려질까?
  - `python src/dirty_sensor.py`  가상 센서를 일부러 더럽히고, 두 센서를 섞어서 되살리기.
  - `python src/camera_math.py`  이 카메라로 달걀이 몇 m까지 보일까?
  - `python src/asset_pipeline.py`  3D 모델을 시뮬레이션용 에셋으로 바꾸기
  - `python src/check_asset.py`  에셋 검사기: 시뮬레이션에 넣기 전에 확인
- 내 메모: 


## [ ] 11편. 3D 수학

- 영상: `videos/20분_11_3D_수학.mp4`
- 핵심 3개: 누구 기준, 쿼터니언, 발 위치 구하기
- 돌려볼 것:
  - `python src/turn2d.py`  돌리기를 손으로: 세상 기준과 몸 기준 오가기.
  - `python src/wrap.py`  359도와 1도는 겨우 2도 차이. 이걸 모르면 로봇이 빙 돌아가요.
  - `python src/spin.py`  회전 속도를 더해서 방향 구하기: 세 가지 방법 겨루기.
  - `python src/slerp.py`  두 방향 사이를 부드럽게: 섞기 두 가지.
  - `python src/fk.py`  발은 지금 어디에 있을까? 변환 행렬을 이어서 구하고
  - `python src/ik.py`  발을 원하는 곳에 놓으려면 관절을 몇 도로? 그리고 힘은 얼마나?
  - `python src/score.py`  Go2를 100번 걷게 하고 성공 횟수를 세요.
- 내 메모: 


## [ ] 12편. 물리 엔진 속

- 영상: `videos/20분_12_물리엔진_속.mp4`
- 핵심 3개: 100줄짜리 엔진을 직접 만든다
- 돌려볼 것:
  - `python src/my_engine.py`  직접 만든 물리 엔진. 공만 다뤄요. 속은 진짜 엔진과 같아요.
  - `python src/blow_up.py`  얼마나 잘게 쪼개야 안 터질까? 스프링 하나로 알아보기.
  - `python src/pairs.py`  다 비교하기 vs 줄 세워서 가까운 것만 보기.
  - `python src/news.py`  맨 위의 무게가 바닥까지 전해지는 데 몇 번 걸릴까?
  - `python src/engine_lab.py`  물리 엔진 속을 들여다보는 작은 실험 세 개
  - `python src/robot_eq.py`  로봇 전체의 운동 방정식이 정말 맞는지 확인하기.
  - `python src/soft_floor.py`  MuJoCo의 바닥은 사실 아주 센 스프링이에요. 얼마나 들어갈까?
  - `python src/where_time.py`  물리 한 걸음에서 어디가 제일 오래 걸릴까?
- 내 메모: 


## [ ] 13편. 변형체: FEM과 MPM

- 영상: `videos/20분_13_변형체_FEM과_MPM.mp4`
- 핵심 3개: 늘어난 만큼, 한계까지만, 모눈 빌리기
- 돌려볼 것:
  - `python src/bar.py`  제일 작은 FEM: 고무줄 하나를 토막 내서 당겨보기.
  - `python src/fem.py`  작은 FEM: 고무 발을 삼각형으로 나눠 눌러보기
  - `src/mpm.c`  아주 작은 MPM: 알갱이와 모눈으로 흙과 눈 만들기
  - `python src/mpm.py`  작은 MPM을 파이썬에서 부르기
  - `python src/pile.py`  모래 산의 기울기는 마찰이 정할까?
  - `python src/mud.py`  진흙 추가하기: 진흙 벽은 몇 cm까지 서 있을까?
  - `python src/share.py`  알갱이 하나를 모눈점 셋에 나눠 주고, 다시 돌려받기.
  - `python src/mpm_cost.py`  모눈을 두 배 촘촘하게 하면 몇 배 느려질까?
  - `python src/avalanche.py`  제일 싼 모래: 높이표 하나와 규칙 하나.
- 내 메모: 


## [ ] 14편. 렌더링과 셰이더

- 영상: `videos/20분_14_렌더링과_셰이더.mp4`
- 핵심 3개: 거리로 나누기, 화살표 곱하기, 광선 모으기
- 돌려볼 것:
  - `python src/my_raster.py`  직접 만든 그림 그리는 기계: 점 -> 삼각형 -> 화소 -> 빛.
  - `src/raster.c`  아주 작은 래스터라이저: 삼각형을 화소로 칠하기
  - `src/trace.c`  작은 레이트레이서: 광선을 쏘아서 그리는 그림
  - `python src/trace.py`  광선을 쏘아서 Go2 그리기
  - `python src/rays_noise.py`  광선을 늘리면 얼룩은 얼마나 줄까?
  - `python src/rays_tree.py`  삼각형이 열 배 늘면 광선은 몇 배 느려질까?
  - `python src/camera_limits.py`  카메라의 한계 세 가지를 숫자로: 깊이, 흔들림, 대충 그리기.
- 내 메모: 


## [ ] 15편. GPU 프로그래밍

- 영상: `videos/20분_15_GPU_프로그래밍.mp4`
- 핵심 3개: 언제 나눠 줄까, 짐은 적게, 같이 쓰면 줄 서기
- 돌려볼 것:
  - `python src/gpu_soil.py`  흙의 힘을 네 가지 방법으로: 발이 아주 많을 때
  - `python src/break_even.py`  몇 개부터 커널이 이길까? 뒤집히는 지점 찾기.
  - `python src/layout.py`  데이터를 어떻게 놓느냐로 갈리는 속도.
  - `python src/short_number.py`  숫자 칸이 모자라면: 멀리 있는 로봇이 떠는 이유.
  - `python src/race.py`  여럿이 한 칸에 동시에 더하면 생기는 일.
  - `python src/many_balls.py`  공 10만 개를 한꺼번에: GPU 시뮬레이션의 기본 모양.
  - `python src/aim.py`  시뮬레이션을 거꾸로: 3 m 앞에 떨어뜨리려면 얼마로 던질까?
  - `python src/where_slow.py`  어디가 느린지 파이썬에게 물어보기.
  - `python src/small_cross.py`  작은 계산 하나 바꾸기: 범인을 찾은 다음에 할 일.
  - `python src/add_order.py`  더하는 순서만 바꿔도 답이 달라진다.
  - `python src/wait_group.py`  서른두 명이 한 조: 한 명만 오래 걸려도 다 같이 기다린다.
- 내 메모: 


## [ ] 16편. C++와 파이썬

- 영상: `videos/20분_16_CPP와_파이썬.mp4`
- 핵심 3개: 한 곳만 옮기기, 주소 읽기, 범인 찾는 도구
- 돌려볼 것:
  - `src/soil_cpp.cpp`  5편의 흙을 C++로 옮긴 것. 하는 일은 soil.py와 똑같다
  - `python src/check_cpp.py`  C++로 옮긴 흙이 파이썬 흙과 똑같은지, 얼마나 빠른지
  - `cpp/address.cpp`  주소가 뭔지 눈으로 보기
  - `cpp/copy.cpp`  통째로 복사해서 넘기기 vs 주소만 넘기기
  - `cpp/oops.cpp`  한 칸 넘어가서 쓰는 버그, 그리고 그걸 잡아주는 도구
  - `cpp/warn.cpp`  번역기의 잔소리 듣기
  - `cpp/leak.cpp`  빌린 메모리를 안 돌려주면
  - `cpp/find_bad_day.sh`  !/bin/bash
  - `cpp/loop.cpp`  1부터 천만까지 더하기: 통역 vs 번역
  - `cpp/tiny/soil.cpp`  주방: 어떻게 하는지는 여기에
  - `cpp/tiny/test.cpp`  시험: 정답을 아는 문제 세 개
  - `src/build_cpp.sh`  C++ 흙을 파이썬이 부를 수 있게 만들기
  - `src/trace.c`  작은 레이트레이서: 광선을 쏘아서 그리는 그림
- 내 메모: 


## [ ] 17편. RL과 VLA 평가 환경

- 영상: `videos/20분_17_RL과_VLA_평가환경.mp4`
- 핵심 3개: 플러그, 외웠나 이해했나, 1등 의심하기
- 돌려볼 것:
  - `python src/toy_vla.py`  말 알아듣는 작은 로봇: 그림 + 말 -> 어디로 갈까.
  - `python src/ask_together.py`  한 장씩 묻기 vs 묶어서 묻기.
  - `python src/winner.py`  1등의 저주: 똑같은 정책 20개 중에 '1등'을 뽑으면?
  - `python src/arena.py`  시험장: 정책 여러 개 x 시험 여러 개
  - `python src/policies.py`  걷기 정책 세 개를 같은 모양의 플러그로 만들기
  - `python src/rank_check.py`  두 시험장의 등수가 얼마나 같은지 숫자로 재기
  - `python src/plug_check.py`  플러그 검사: 시험장에 꽂기 전에 다섯 가지 확인하기
  - `python src/drift.py`  따라 하기의 함정: 전문가만 보고 배우면 왜 길을 벗어날까?
  - `python src/dumb_first.py`  시험장부터 시험하기: 바보 로봇과 정답 로봇을 먼저 세워요.
- 내 메모: 


## [ ] 18편. 블렌더에서 USD까지

- 영상: `videos/20분_18_블렌더에서_USD까지.mp4`
- 핵심 3개: 점과 면으로 재기, 겉모습은 숫자표, 부딪히는 모양은 따로
- 돌려볼 것:
  - `python src/mesh_math.py`  점과 면만 가지고 부피, 무게, 구멍, 뒤집힌 면 찾기
  - `python src/make_bucket.py`  블렌더에서 양동이를 만들고 USD로 내보내기
  - `python src/add_physics.py`  블렌더에서 온 양동이에 물리 붙이기
  - `python src/pieces.py`  벽을 몇 조각으로 나눠야 할까? 달걀을 부어서 재보기
  - `python src/texel.py`  사진은 몇 점짜리면 될까? 그리고 메모리는 얼마나 먹을까?
  - `python src/color_trap.py`  색과 숫자를 헷갈리면: 거칠기 0.5를 '색'으로 읽어버린 공
  - `python src/push_limit.py`  로봇은 몇 kg까지 밀 수 있을까? 먼저 계산하고, 그다음 돌려보기
  - `python src/auto_pieces.py`  조각내기를 도구에 맡기기: CoACD (pip install coacd)
  - `python src/many_buckets.py`  양동이 100개, 전부 다르게. 씨앗 번호만 있으면 똑같이 다시
  - `python src/center.py`  무게중심: 진짜 모양, 통째로 감싼 모양, 조각마다 똑같이 나눈 모양
  - `python src/tip.py`  양동이를 밀면 미끄러질까, 넘어질까? 미는 높이만 바꿔보기
- 내 메모: 


## [ ] 19편. MuJoCo 엔진 고치기

- 영상: `videos/20분_19_MuJoCo_엔진_고치기.mp4`
- 핵심 3개: 섞는 규칙, 두 가지 시험, 되도록 플러그인
- 돌려볼 것:
  - `python src/fricmix.py`  마찰 두 개를 어떻게 섞을까? 규칙만 바꿔보기
  - `python src/no_patch.py`  엔진을 안 고치고 '평균' 만들기: 우선순위로 섞은 값을 직접 적기
  - `python src/rule_test.py`  고친 엔진을 아무 숫자로나 두드려보기 (고친 엔진에서만 돌아가요)
  - `python src/same_engine.py`  고친 엔진이 원래 되던 걸 망가뜨렸는지 보기
  - `src/soil_plugin.cc`  흙을 MuJoCo 플러그인으로. 엔진 코드는 한 줄도 안 바꾼다
  - `python src/plugin_rules.py`  흙 플러그인이 지켜야 할 세 가지 약속
  - `python src/check_plugin.py`  플러그인 흙과 5편의 파이썬 흙 견주기
  - `python src/slope_check.py`  섞은 마찰이 진짜로 힘이 됐을까? 미끄러진 거리를 식과 비교
  - `python src/tiny_push.py`  1조분의 1만 다르게 시작하면? 걷는 로봇과 쏟아지는 달걀
- 내 메모: 


## [ ] 20편. CUDA와 Vulkan

- 영상: `videos/20분_20_CUDA와_Vulkan.mp4`
- 핵심 3개: 한 사람 몫, 같은 칸 조심, 옮기기가 비싸다
- 돌려볼 것:
  - `src/push.cu`  바닥이 발을 미는 힘을, 로봇 수천 대분 한꺼번에
  - `python src/cuda_lab.py`  push.cu를 진짜 CUDA 번역기로 번역하고,
  - `python src/sum_order.py`  0.1을 천만 번 더하면 정말 백만일까? 더하는 순서의 이야기
  - `python src/two_sheets.py`  물이 오른쪽으로 한 칸씩 흐른다. 종이 한 장이냐, 두 장이냐
  - `python src/roofline.py`  계산이 느릴까, 가져오기가 느릴까? 지붕 그래프 재보기
  - `python src/vk_push.py`  같은 계산을 Vulkan으로
  - `python src/gpu_soil.py`  흙의 힘을 네 가지 방법으로: 발이 아주 많을 때
  - `python src/small_habits.py`  작은 습관 세 가지: 걷는 방향, 줄 서는 횟수, 빈자리 없이 채우기
  - `python src/swap_sheets.py`  종이 두 장을 바꿔 들며 물 흘려보내기 (워프)
- 내 메모: 


## [ ] 21편. ROS 2 실전

- 영상: `videos/20분_21_ROS2_실전.mp4`
- 핵심 3개: 나누고 약속하기, 느린 1% 재기, 끊겨도 안전하게
- 돌려볼 것:
  - `ros/go2_steer.py`  방향 노드: 삐뚤어진 만큼 되돌려서 똑바로 가게 해요
  - `ros/safe_stop.py`  끊겼을 때 멈추는 법: 먼저 네 발로 서고, 그다음 앉기
  - `ros/ping.py`  ROS 2로 관절 명령 하나가 갔다 오는 시간
  - `python src/how_to_stop.py`  정책이 걷는 도중에 죽었다. 어떻게 멈춰야 덜 다칠까?
  - `python src/watchdog.py`  몇 초 동안 조용하면 죽었다고 볼까? 기다리는 시간만 바꿔보기
  - `python src/states.py`  로봇의 상태 기계: 아무 데서나 아무 데로 못 간다
  - `python src/leg_order.py`  다리 순서가 다르면? 이름으로 짝을 맞추고, 틀렸을 때도 보기
  - `ros/compare_bags.py`  녹화를 새 정책에게 다시 들려주고, 대답을 옛날과 비교하기
  - `ros/go2.launch.py`  세 노드를 한 번에 켜기
  - `ros/go2_sim.py`  시뮬레이터 노드: 진짜 Go2 자리에 앉아 있어요
  - `python src/how_many.py`  느린 1%를 알려면 몇 번 재야 할까?
  - `python src/steer_math.py`  똑바로 가는 식: 얼마나 세게 되돌려야 안 출렁일까?
- 내 메모: 


## [ ] 22편. Isaac Sim 확장 기능

- 영상: `videos/20분_22_Isaac_Sim_확장기능_만들기.mp4`
- 핵심 3개: 머리와 얼굴, 마음 놓고 누르기, 원숭이 시험
- 돌려볼 것:
  - `python src/stone_overlap.py`  돌을 아무렇게나 뿌리면 몇 쌍이나 겹칠까? 겹치면 무슨 일이?
  - `python src/no_freeze.py`  돌 3,000개 뿌리기. 한 번에 하면 창이 얼고, 나눠 하면 안 언다
  - `python src/ghosts.py`  껐다 켰다 열 번: 꺼도 안 사라진 유령이 몇 개 남을까?
- 내 메모: 


## [ ] 논문 1편. 걷기와 Sim2Real

- 영상: `videos/20분_논문1_걷기와_Sim2Real.mp4`
- 핵심 3개: 많이 짧게 자주, 안 알려줘도 느낀다, 흔들지 말고 재자
- 돌려볼 것:
  - `python src/many_short.py`  연습량은 똑같이. 몇 대가, 얼마나 길게 걷게 할까?
  - `python src/tiny_rma.py`  정답지를 줬다가 빼앗기: RMA 논문의 생각을 수레로 작게 따라 하기
  - `python src/feel_ground.py`  최근 0.5초의 관절만 보고 바닥과 짐 맞히기
  - `python src/motor_id.py`  진짜 로봇의 모터는 얼마나 무거울까?
  - `python src/which_shake.py`  어떻게 흔들어야 모터의 숫자가 보일까? 천천히, 빠르게, 둘 다
- 내 메모: 


## [ ] 논문 2편. 흙과 눈

- 영상: `videos/20분_논문2_흙과_눈.mp4`
- 핵심 3개: 조각내서 더하기, 빨리 밟으면 단단하다, 정답을 외우게 하기
- 돌려볼 것:
  - `python src/rft.py`  조각을 더하면 발이 받는 힘이 맞을까? (2013년 논문 따라 하기)
  - `python src/how_many_plates.py`  발을 몇 조각으로 나눠야 할까? 표에서 찾아 더하기
  - `python src/power_law.py`  깊이가 두 배면 힘은 몇 배? 지수를 재는 법
  - `python src/fast_press.py`  같은 모래를 천천히, 그리고 빠르게 눌러보기
  - `python src/foot_speed.py`  발은 땅을 얼마나 빨리 밟을까? 닿기 직전의 속도 재기
  - `python src/fast_soil.py`  빨리 밟을 때의 힘을 속도의 제곱으로 바꿔보기 (2023년 논문처럼)
  - `python src/snow_twice.py`  밟은 눈을 또 밟으면? 같은 자리를 두 번 누르기
  - `python src/learned_sand.py`  알갱이로 눌러본 답을 작은 신경망이 외우게 하기 (2026년 논문 따라 하기)
  - `python src/sand_net.py`  눌러본 기록을 작은 신경망이 외우면, 처음 보는 발도 맞힐까?
  - `python src/how_many_answers.py`  정답지는 몇 장이면 될까? 배울 발의 수를 늘려가며
  - `python src/ask_eight.py`  외운 답을 믿어도 될까? 신경망 여덟에게 물어보고 갈리는지 보기
  - `python src/faster_sink.py`  모래에서 빨리 걸으면 덜 빠질까, 더 빠질까?
- 내 메모: 


## [ ] 논문 3편. 물리 엔진과 GPU

- 영상: `videos/20분_논문3_물리엔진과_GPU.mp4`
- 핵심 3개: 작게 여러 번, 마찰의 모양, 묶고 두 번 확인
- 돌려볼 것:
  - `python src/rope.py`  큰 걸음 한 번에 여러 번 고치기 vs 작은 걸음 여러 번
  - `python src/rope_sweep.py`  걸음을 몇 번으로 나눌까, 공은 얼마나 무거워도 될까
  - `python src/cone.py`  마찰은 정말 모든 방향으로 똑같이 버틸까?
  - `python src/pyramid.py`  동그라미를 몇 각형으로 바꿀까? 제일 많이 잃는 방향
  - `python src/slide_way.py`  상자를 똑바로 밀었는데 옆으로 휜다? 마찰의 모양 시험
  - `python src/turn_world.py`  세상을 통째로 돌려보는 시험: 북쪽으로 걷나, 북동쪽으로 걷나
  - `python src/chain_by_angle.py`  밧줄을 자리 말고 각도로 적으면? 늘어날 자리가 없어요
  - `python src/step_check.py`  걸음 크기를 반으로 줄여도 같은 답일까? (수렴 시험)
  - `python src/no_room.py`  닿은 곳을 적을 자리가 모자라면 무슨 일이 생길까?
  - `python src/batch_speed.py`  로봇을 몇 대씩 묶으면 좋을까? 걸음 하나의 시간을 재보기
  - `python src/two_engines.py`  같은 로봇, 같은 정책, 엔진만 둘: MuJoCo와 그래픽카드용 MuJoCo Warp
  - `python src/same_verdict.py`  엔진 둘이 같은 결론을 낼까? 미끄러운 정도를 바꿔가며
- 내 메모: 


## [ ] 논문 4편. 렌더링과 가상 데이터

- 영상: `videos/20분_논문4_렌더링과_가상데이터.mp4`
- 핵심 3개: 골라 던지기, 가짜로 시작하고 진짜로 끝내기, 물방울로 세상 옮기기
- 돌려볼 것:
  - `python src/aim_light.py`  주사위를 아무 데나 던지기 vs 해 쪽으로 골라 던지기
  - `python src/fake_eyes.py`  가짜 그림만 보고 배운 눈이 진짜 같은 그림을 볼까?
  - `python src/what_is_missing.py`  내 가짜 그림에 뭐가 빠졌을까? 진짜 쪽 그림과 숫자로 비교
  - `python src/tuned_eyes.py`  숫자로 찾은 '다른 점'을 고쳐서 다시 가르치기
  - `python src/few_photos.py`  가짜 그림 2만 장 + 진짜 쪽 그림 몇 장이면?
  - `python src/rare_fall.py`  천 번에 한 번 넘어지는 로봇을 200번 만에 재기
  - `python src/see_through.py`  비치는 물방울을 겹치면 무슨 색? 앞에서부터 더하기
  - `python src/splat2d.py`  흐릿한 물방울 여러 개로 사진 흉내 내기
  - `python src/splat_floor.py`  물방울 세상에 발 디딜 바닥 만들기: 점구름 -> 높이표 -> 물리
- 내 메모: 


## [ ] 논문 5편. ROS 2와 늦음

- 영상: `videos/20분_논문5_ROS2와_지연.mp4`
- 핵심 3개: 늦음은 쪼개서 재기, 미리 내다보기, 이어 그리기
- 돌려볼 것:
  - `python src/shower.py`  샤워기 물 맞추기: 늦게 오는 온도를 보고 손잡이를 돌리면
  - `python src/step_time.py`  다리가 한 바퀴 도는 데 몇 초? 무릎 각도의 되풀이 찾기
  - `python src/predict_delay.py`  명령이 늦으면, 늦는 만큼 미리 내다보면 되지 않을까?
  - `python src/wrong_dream.py`  머릿속 시뮬레이터가 틀리면 얼마나 버틸까? 늦음은 0.1초
  - `python src/steady_late.py`  들쭉날쭉 늦는 것과 한결같이 늦는 것, 뭐가 나을까?
  - `python src/late_lesson.py`  늦음을 넣고 가르치면? 막대 세운 수레로 해보기
  - `python src/chunks.py`  생각이 0.3초 걸리는 로봇 손이 기둥을 피해 지나가기
  - `python src/think_longer.py`  생각이 길어지면 어떻게 될까? 그리고 두 계획을 평균 내면?
  - `python src/chunk_length.py`  한 번에 몇 동작을 하고 다시 생각할까? 움직이는 공 따라가기
  - `python src/find_late.py`  숨은 늦음 찾기: 명령과 다리의 움직임을 밀어서 겹쳐보기
  - `ros/how_late.py`  도착한 소식이 몇 ms 늦었는지 계속 재기. 제일 늦은 때를 기억해요
  - `ros/careful_node.py`  준비가 끝나야만 켜지는 노드 (ROS 2의 생명주기)
- 내 메모: 


## [ ] 논문 6편. VLA와 평가

- 영상: `videos/20분_논문6_VLA와_평가.mp4`
- 핵심 3개: 점수 말고 등수, 안 변하면 의심하기, 시험은 빨라야 한다
- 돌려볼 것:
  - `python src/rank_check.py`  두 시험장의 등수가 얼마나 같은지 숫자로 재기
  - `python src/how_sure.py`  몇 번 시험해야 등수를 믿을 수 있을까?
  - `python src/deaf.py`  귀 막은 로봇: 말을 안 듣는데 시험은 100점?
  - `python src/pitfalls.py`  남의 정책을 내 시험장에 꽂을 때 빠지는 함정들
  - `python src/threshold.py`  합격선을 옮기면 등수가 바뀔까? 다시 안 돌리고 기록만 다시 채점
  - `python src/report.py`  시험 기록을 읽어서 보고서 한 장을 자동으로 쓰기
- 내 메모: 

