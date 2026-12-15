# RB-Y1의 파지 실패를 줄이기 위한 SmolVLA 학습 실험

**물체 앞까지 손을 뻗은 로봇이 왜 빈손으로 돌아올까?** 오라클 시범으로 미세조정한 SmolVLA를 RB-Y1의 10개 과업에서 평가했다. 실패 219건 중 115건은 물체를 잡는 단계에서 발생했다. 케첩 병을 놓친 장면을 살펴보니, 손이 병 중심에서 벗어난 채 닫히는 모습이 반복됐다.

| 연구 질문 | 이번 실험에서 확인한 내용 |
|---|---|
| **무엇을 개선했나?** | 물체를 잡으려고 그리퍼를 닫을 때 손끝이 잡아야 할 위치에서 벗어나는 문제에 집중했다. |
| **왜 손끝 위치에 주목했나?** | 케첩 병을 옮기는 T3에서 손끝과 병 중심 사이의 수평 거리 중앙값은 과업 성공 시 **1.46cm**, 파지 실패 시 **4.34cm**였다. |
| **어떻게 바꿨나?** | 영상에서 위치 단서를 읽는 **비전 인코더**를 학습하고, 예측 동작이 손끝을 시범과 같은 곳에 보내도록 **손끝 위치 손실**을 추가했다. |
| **무엇이 달라졌나?** | 같은 500건에서 파지 실패는 **115 → 21건**, 전체 성공률은 **56.2% → 82.4%**로 **26.2%p** 올랐다. |

[평가 명령어 TXT](evaluate.txt) · [T1~T10 평가 영상](docs/VIDEOS.md) · [최종 모델 다운로드](https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/tag/v1.0) · [설치와 평가 명령](docs/REPRODUCE.md) · [학습 코드](scripts/train.sh) · [시드별 평가 기록](results/episodes.csv)

## 1. 베이스라인에서 어떤 문제가 보였나?

T3의 목표는 케첩 병을 들어 바구니에 넣는 것이다. 아래 두 영상은 **같은 위치에 병을 놓고** 시작했다. 왼쪽에서는 그리퍼가 병을 밀고 빈손으로 올라온다. 오른쪽에서는 손가락 사이에 병이 들어와 함께 올라간다.

| 베이스라인 · 파지 실패 | 비전 인코더 전체 학습 + TCP 위치 손실 · 성공 |
|---|---|
| [![빈손으로 올라가는 그리퍼](artifacts/media/baseline.gif)](artifacts/media/baseline.mp4) | [![케첩 병을 들어 올리는 그리퍼](artifacts/media/final.gif)](artifacts/media/final.mp4) |
| 첫 닫힘 시 수평 거리 **4.60cm** | 첫 닫힘 시 수평 거리 **1.06cm** |

두 영상은 공개 시드 `100000`의 첫 9초다. 영상을 누르면 전체 동작을 볼 수 있다. [과업별로 네 모델의 성공·실패 영상 비교하기](docs/VIDEOS.md)

### 이 장면이 다른 시드에서도 반복됐을까?

베이스라인은 T1~T10에서 **281/500회** 성공했다. 실패 219건을 단계별로 나누면 접근 1건, **파지 115건(52.5%)**, 운반 34건, 배치·조작 66건, 시간 초과 3건이었다. 파지 실패가 가장 많았던 T3에서는 50번 중 31번 병을 제대로 들어 올리지 못했다.

병을 잡으려는 순간을 비교하기 위해 왼손에 닫힘 명령이 세 번 연속 들어온 첫 스텝을 찾았다. 그때 그리퍼의 두 손가락 사이에 있는 손끝 기준점(TCP)과 병 중심 사이의 수평 거리를 쟀다.

| T3 베이스라인 | 횟수 | 손을 닫기 시작할 때의 수평 거리 중앙값 |
|---|---:|---:|
| 과업 성공 | 12 | 1.46cm |
| 파지 실패 | 31 | 4.34cm |

T3에서는 접근 실패를 먼저 제외한 뒤 **병을 3cm 이상 들어 올리지 못한 경우**를 파지 실패로 분류했다. 수평 거리는 실패 원인을 조사하기 위해 별도로 측정했다.

## 2. 왜 학습 방법을 바꿨나?

> **가설** · 로봇이 물체 근처까지 접근해도 손과 물체의 상대 위치를 손끝 움직임에 충분히 반영하지 못하면 파지에 실패한다. 이 오차를 줄이면 파지 실패가 감소하고 10개 과업의 평균 성공률이 높아질 것이다.

손이 빗나간 영상만으로는 모델이 위치를 잘못 읽었는지, 위치를 읽고도 부정확한 동작을 만들었는지 알 수 없다. 그래서 **연구 축 C · 적응 전략**에서 영상이 행동으로 이어지는 두 과정을 나눠 시험했다.

### A. 손과 물체의 위치를 영상에서 어떻게 읽을까?

베이스라인도 정면과 양쪽 손목 카메라를 모두 쓴다. 다만 영상을 특징으로 바꾸는 **비전 인코더**의 가중치는 고정돼 있다. 시범을 반복해도 RB-Y1의 손가락과 물체가 화면에서 어떻게 겹치는지에 맞춰 인코더가 달라지지 않는다.

**변경한 점** · 카메라와 입력 영상은 유지하고 비전 인코더 전체의 동결을 풀었다. 시범 동작을 예측할 때 생기는 오차를 인코더에도 전달해 파지에 필요한 영상 특징을 학습할 수 있도록 했다.

### B. 예측한 관절 움직임이 손끝을 어디로 보낼까?

어깨와 팔꿈치의 각도가 조금씩 어긋나도 손끝에서는 오차가 커질 수 있다. 기존 행동 손실은 예측한 동작을 학습하는 데 쓰이지만, **그 동작으로 손끝이 시범 위치에서 얼마나 벗어나는지**를 직접 계산하지 않는다.

**변경한 점** · 예측한 관절값과 오라클 시범의 관절값을 각각 로봇의 팔 구조에 대입해 양손의 3차원 위치를 구했다. 두 위치가 멀수록 더 큰 오차를 부여하는 **TCP 위치 손실**을 기존 행동 손실에 더했다. 특정 과업이나 파지 순간에만 적용하는 규칙 없이 10개 과업을 함께 학습했다.


## 3. 각각의 변경이 얼마나 도움이 됐나?

네 조건 모두 사전학습 모델 `lerobot/smolvla_base`에서 시작해 같은 오라클 시범 500개로 각각 미세조정했다. **한 설정을 고정하고 다른 설정만 바꾼 두 모델끼리** 비교했다. 네 조건 모두 같은 공개 시드에서 과업당 50회씩 평가했다.

| 조건 | 비전 인코더 | TCP 손실 | 성공 횟수 | 성공률 평균 ± 표준편차 | 파지 실패 |
|---|---|---|---:|---:|---:|---:|
| ① 베이스라인| 동결 | 없음 | 281/500 | 56.2% ± 29.0%p | 115건 |
| ② 인코더 동결 해제 | 전체 학습 | 없음 | 339/500 | 67.8% ± 33.1%p | 41건 |
| ③ TCP만 추가 | 동결 | 추가 | 321/500 | 64.2% ± 30.1%p | 92건 | 
| **④ 두 설정 적용** | **전체 학습** | **추가** | **412/500** | **82.4% ± 24.1%p** | **21건** | 

- **비전 인코더 학습 효과**는 TCP 손실이 없을 때 **+11.6%p**(① → ②), 있을 때 **+18.2%p**(③ → ④)였다.
- **TCP 손실 추가 효과**는 인코더를 동결했을 때 **+8.0%p**(① → ③), 학습했을 때 **+14.6%p**(② → ④)였다.

두 설정을 함께 적용한 모델은 베이스라인보다 **26.2%p** 높았다. 인코더를 학습한 경우 TCP 손실의 효과가 **6.6%p** 더 컸다. 각 조건을 학습 시드 하나로 한 번씩 실행했으므로, 다른 시드에서도 두 설정이 같은 정도로 서로 도움이 될지는 확인이 필요하다.

## 4. 파지에 실패했던 로봇이 과업까지 끝냈나?

**전체 10개 과업에서** 베이스라인의 파지 실패 115건 중 **89건은 과업 성공**으로 바뀌었다. 12건은 다시 파지에 실패했고 14건은 다른 단계에서 실패했다. 전체 500건을 비교하면 실패가 성공으로 바뀐 경우는 152건, 반대는 21건으로 총 **131건 더 성공**했다. 

| 조건 | 접근 | 파지 | 운반 | 배치·조작 | 시간 초과 | 전체 실패 |
|---|---:|---:|---:|---:|---:|---:|
| ① 베이스라인 | 1 | 115 | 34 | 66 | 3 | 219 |
| ② 비전 엔코더 | 5 | 41 | 29 | 77 | 9 | 161 |
| ③ TCP 손실 | 1 | 92 | 39 | 44 | 3 | 179 |
| ④ 제출 모델(비전엔코더 + TCP 손실) | 14 | 21 | 14 | 32 | 7 | 88 |

### 어디까지 설명할 수 있나?

- **8개 과업에서 성공이 늘었다.** 특히 두 물체를 옮기는 T10은 12회에서 42회로, T3는 12회에서 35회로 늘었다. T5는 1회 줄었고 T6는 50회를 유지했다.
- **병 중심까지의 거리로 모든 파지를 설명하기는 어렵다.** T1·T2에서는 그릇 중심까지의 거리가 늘어도 파지 실패가 사라졌다. 그릇처럼 가장자리를 잡는 물체는 적절한 기준점이 다를 수 있다. 비전 인코더가 위치를 읽는 정확도 자체도 따로 측정하지 않았다.
- **서랍을 열고 그릇을 넣는 [T7](artifacts/media/T7_failure.mp4)에서는 여전히 40회 실패했다.** 이 중 23건이 배치·조작, 11건이 접근 실패였다. 전체 과업에서도 접근 실패가 1건에서 14건으로 늘었다.

### 최종 모델의 과업별 성공·실패 영상

미리보기를 누르면 해당 과업의 성공 영상이 열린다. 실패 영상에는 평가 기록의 실패 단계를 표시했다. 시드별 배치를 맞춰 비교하려면 [네 조건의 전체 영상 76개](docs/VIDEOS.md)에서 같은 시드를 선택하면 된다.

| 성공 장면 | 과업 | 성공 횟수 | 성공 영상 | 실패 영상 |
|---|---|---:|---|---|
| [![T1 성공](artifacts/media/previews/T1.jpg)](artifacts/media/final/T1_success_seed100000.mp4) | [T1 · 검은 그릇을 접시로 옮기기](docs/VIDEOS.md#t1) | 49/50 | [100000 · 성공](artifacts/media/final/T1_success_seed100000.mp4) | [100023 · 운반](artifacts/media/final/T1_failure_seed100023.mp4) |
| [![T2 성공](artifacts/media/previews/T2.jpg)](artifacts/media/final/T2_success_seed100000.mp4) | [T2 · 상자 위 그릇을 접시로 옮기기](docs/VIDEOS.md#t2) | 48/50 | [100000 · 성공](artifacts/media/final/T2_success_seed100000.mp4) | [100014 · 시간 초과](artifacts/media/final/T2_failure_seed100014.mp4) |
| [![T3 성공](artifacts/media/previews/T3.jpg)](artifacts/media/final.mp4) | [T3 · 케첩 병을 바구니에 넣기](docs/VIDEOS.md#t3) | 35/50 | [100000 · 성공](artifacts/media/final.mp4) | [100002 · 파지](artifacts/media/final/T3_failure_seed100002.mp4) |
| [![T4 성공](artifacts/media/previews/T4.jpg)](artifacts/media/final/T4_success_seed100000.mp4) | [T4 · 맨 위 서랍 열기](docs/VIDEOS.md#t4) | 47/50 | [100000 · 성공](artifacts/media/final/T4_success_seed100000.mp4) | [100009 · 시간 초과](artifacts/media/final/T4_failure_seed100009.mp4) |
| [![T5 성공](artifacts/media/previews/T5.jpg)](artifacts/media/final/T5_success_seed100000.mp4) | [T5 · 전자레인지 문 열기](docs/VIDEOS.md#t5) | 45/50 | [100000 · 성공](artifacts/media/final/T5_success_seed100000.mp4) | [100001 · 배치·조작](artifacts/media/final/T5_failure_seed100001.mp4) |
| [![T6 성공](artifacts/media/previews/T6.jpg)](artifacts/media/final/T6_success_seed100000.mp4) | [T6 · 가스레인지 켜기](docs/VIDEOS.md#t6) | 50/50 | [100000 · 성공](artifacts/media/final/T6_success_seed100000.mp4) | 실패 없음 |
| [![T7 성공](artifacts/media/previews/T7.jpg)](artifacts/media/final/T7_success_seed100001.mp4) | [T7 · 서랍을 열고 그릇 넣기](docs/VIDEOS.md#t7) | 10/50 | [100001 · 성공](artifacts/media/final/T7_success_seed100001.mp4) | [100000 · 배치·조작](artifacts/media/T7_failure.mp4) |
| [![T8 성공](artifacts/media/previews/T8.jpg)](artifacts/media/final/T8_success_seed100000.mp4) | [T8 · 그릇 쌓기](docs/VIDEOS.md#t8) | 48/50 | [100000 · 성공](artifacts/media/final/T8_success_seed100000.mp4) | [100011 · 시간 초과](artifacts/media/final/T8_failure_seed100011.mp4) |
| [![T9 성공](artifacts/media/previews/T9.jpg)](artifacts/media/final/T9_success_seed100000.mp4) | [T9 · 그릇을 넣고 아래 서랍 닫기](docs/VIDEOS.md#t9) | 38/50 | [100000 · 성공](artifacts/media/final/T9_success_seed100000.mp4) | [100004 · 배치·조작](artifacts/media/final/T9_failure_seed100004.mp4) |
| [![T10 성공](artifacts/media/previews/T10.jpg)](artifacts/media/final/T10_success_seed100001.mp4) | [T10 · 두 물체를 바구니에 넣기](docs/VIDEOS.md#t10) | 42/50 | [100001 · 성공](artifacts/media/final/T10_success_seed100001.mp4) | [100000 · 파지](artifacts/media/final/T10_failure_seed100000.mp4) |

<details>
<summary>과업별 성공 횟수와 추가 실험 결과 보기</summary>

| 과업당 50회 | ① 원본 | ② 비전 | ③ TCP | ④ 비전 + TCP | ④ − ① |
|---|---:|---:|---:|---:|---:|
| T1 그릇 옮기기 | 30 | 35 | 39 | 49 | +19 |
| T2 상자 위 그릇 옮기기 | 29 | 41 | 29 | 48 | +19 |
| T3 케첩 병 옮기기 | 12 | 14 | 19 | 35 | +23 |
| T4 위 서랍 열기 | 30 | 49 | 43 | 47 | +17 |
| T5 전자레인지 열기 | 46 | 45 | 46 | 45 | −1 |
| T6 가스레인지 켜기 | 50 | 50 | 50 | 50 | 0 |
| T7 서랍 열고 그릇 넣기 | 8 | 2 | 6 | 10 | +2 |
| T8 그릇 쌓기 | 40 | 48 | 46 | 48 | +8 |
| T9 그릇 넣고 서랍 닫기 | 24 | 20 | 28 | 38 | +14 |
| T10 두 물체 옮기기 | 12 | 35 | 15 | 42 | +30 |

손과 물체의 상대 XY 좌표 예측을 ④에 추가한 후속 실험은 400/500회(80.0%)로 2.4%p 하락했다. 회전 오차를 추가한 두 실험은 평가를 중단해 위 네 조건의 비교에서 제외했다.

</details>

## 5. 실험 조건과 재현 방법

| 항목 | 설정 |
|---|---|
| 데이터 | 과업별 오라클 시범 50개씩 총 500개, 188,466프레임. 네 조건 모두 같은 데이터 사용 |
| 학습 | 각 조건을 lerobot/smolvla_base에서 시작, 배치 16, 시드 1000, 25,000스텝 마지막 체크포인트 |
| 환경 | 기존 장면·로봇·자기충돌 설정·카메라 3대·15fps·성공 판정·과업별 최대 스텝 유지 |
| 평가 | 과업마다 공개 시드 100000~100049, 행동 묶음과 실행 길이 모두 50스텝. 추가 앙상블 없음 |
| 제출 모델 | 학습 6시간 3분 · 평가 8시간 9분. nvidia-smi 기준 최대 [학습 7,042MiB](results/final_train_vram.csv), [평가 5,323MiB](results/final_eval_vram.csv) |

**시범 수집** 과업마다 시드 0부터 시작해 실패하면 다음 시드로 넘어갔다. 총 508회 중 실패 8회를 제외하고 성공 시범 500개를 저장했다. [실제 수집 시드](configs/demo_seeds.json)는 0~54로 허용 범위(0~9999) 안에 있으며, 공개 평가 시드(100000~100049)와 겹치지 않는다.

### GitHub에서 받아 최종 모델 평가하기

[강의 실습 환경과 에셋](docs/REPRODUCE.md)이 준비된 Linux PC에서 **새 폴더를 열고 아래 블록 전체를 Bash에 붙여넣는다.** [평가 명령 파일](evaluate.txt)을 따로 내려받았다면 그 파일이 있는 새 폴더에서 `bash evaluate.txt`로 같은 절차를 실행할 수 있다.

프로젝트와 두 원본 저장소를 내려받고 패치를 적용한 뒤 [최종 모델 한 개](https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/tag/v1.0)를 검증한다. 시범 수집과 재학습은 생략한다. 공개 평가는 T1~T10 각 50회이며, 50스텝마다 다음 행동을 예측한다.

```bash
(
set -e
# 1. 프로젝트 다운로드
git clone --depth 1 https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3.git Robotics-Simulation-Assignment-3
cd Robotics-Simulation-Assignment-3

# 2. 강의 코드와 LeRobot의 실험 버전을 별도 폴더에 받아 변경분 적용
git clone --no-checkout https://github.com/cailab-hy/lightwheel_rby1_transfer.git .work/lightwheel_rby1_transfer
git -C .work/lightwheel_rby1_transfer checkout --detach 6e869d5c95341c740e38fa8bebcc658bfaa6c64f
git -C .work/lightwheel_rby1_transfer apply "$PWD/patches/lightwheel.patch"

git clone --no-checkout https://github.com/huggingface/lerobot.git .work/lerobot
git -C .work/lerobot checkout --detach 0b067df57d21d3a02d6c511f1609172fa39ac29b
git -C .work/lerobot apply "$PWD/patches/lerobot.patch"

# 3. 최종 모델 한 개 다운로드 및 SHA-256 검증
(
  set -e
  mkdir -p models
  cd models
  file=rby1-smolvla-025000.tar
  if [ ! -f "$file" ]; then
    curl -fL --retry 3 "https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/download/v1.0/$file" -o "$file.part"
    mv "$file.part" "$file"
  fi
  echo "097c70df5c35c1062c397efc62d7d382b4572f54d0992f2b5090f095ed019a6c  $file" | sha256sum -c -
  tar -xf "$file"
)

# 4. 공개 시드 평가 및 결과 집계
(
  set -e
  eval "$(conda shell.bash hook)"
  conda activate lerobot-arena
  lab="$PWD/.work/lightwheel_rby1_transfer"
  scripts="$lab/vla_lab/scripts"
  export RBY1_REPOS_ROOT="${RBY1_REPOS_ROOT:-$HOME}"
  export RBY1_LEROBOT_ROOT="$PWD/.work/lerobot"
  export PYTHONPATH="$lab/scripts:$RBY1_LEROBOT_ROOT/src:$scripts${PYTHONPATH:+:$PYTHONPATH}"
  export LD_LIBRARY_PATH="$CONDA_PREFIX/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  if [ -f "$CONDA_PREFIX/lib/libstdc++.so.6" ]; then
    export LD_PRELOAD="$CONDA_PREFIX/lib/libstdc++.so.6${LD_PRELOAD:+:$LD_PRELOAD}"
  fi
  export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}" OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"

  model="$PWD/models/pretrained_model"
  test -s "$model/model.safetensors"
  seeds="$lab/vla_lab/eval_seeds"
  out="$HOME/vla_lab_runs/eval_assignment3"
  # 미공개 평가 시 아래 두 줄의 경로를 지정하고 주석을 해제한다.
  # seeds="/absolute/path/to/eval_seeds"
  # out="$HOME/vla_lab_runs/eval_assignment3_private"

  mkdir -p "$out"
  for task in T{1..10}; do
    python "$scripts/vram_monitor.py" --out "$out/vram-$task-$(date +%Y%m%d-%H%M%S).csv" -- \
      python "$scripts/eval_smolvla.py" --task "$task" \
        --policy-path "$model" --output "$out" \
        --seeds-dir "$seeds" --episodes 50 --n-action-steps 50
    test -s "$out/$task/summary.json"
  done
  python "$scripts/eval_summary.py" --output "$out"
  python "$scripts/failure_analysis.py" --eval "$out"
)
# 4번 끝
)
```

결과 폴더에 과업별 성공률(`results.json`), 실패 단계(`failure_analysis.json`), 과업별 VRAM 기록(`vram-*.csv`)이 남는다. 이미 모델을 준비했다면 `Robotics-Simulation-Assignment-3` 폴더에서 4번만 실행한다. 미공개 평가에는 4번의 `seeds`와 `out`을 각각 제공받은 시드 폴더와 새 출력 폴더로 바꾼다.

### 시범 수집부터 재현하는 경우

[단계별 실행 명령과 네 조건의 설정](docs/REPRODUCE.md)을 따른다. 기존 시범 500개가 있으면 수집을 건너뛴다.

| 순서 | 실행 내용 | 확인할 결과 |
|---|---|---|
| 1. 수집·변환 | 기본 오라클로 과업마다 시드 0부터 성공 시범 50개를 수집하고 검증 후 병합 | 10개 과업 · 시범 500개 · 15fps |
| 2. 학습 | [최종 설정](configs/final.json)으로 비전 인코더 전체를 학습하고 양손 TCP 위치 손실 적용 | `runs/final/checkpoints/025000/pretrained_model` |
| 3. 평가 | 4번의 `model`을 학습한 체크포인트로, `out`을 새 출력 폴더로 변경 | 같은 시드 500회에서 성공률과 실패 단계 비교 |

### 평가 기록만 검증

GPU 없이 [2,000개 평가 기록](results/episodes.csv)에서 [집계](results/summary.json)를 검증할 수 있다.

```bash
python3 scripts/summarize.py | diff -u results/summary.json -
```

## 참고

[강의 실습 코드](https://github.com/cailab-hy/lightwheel_rby1_transfer) · [LeRobot v0.4.3](https://github.com/huggingface/lerobot/tree/v0.4.3) · [SmolVLA 기본 모델](https://huggingface.co/lerobot/smolvla_base)
