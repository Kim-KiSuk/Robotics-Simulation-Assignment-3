# RB-Y1 실험 재현

## 1. 코드와 가중치 받기

실습 매뉴얼의 `lerobot-arena` 환경과 로봇·장면 에셋, Hugging Face 캐시가 준비된 Linux PC를 기준으로 한다. 최초 한 번만 아래 명령을 실행한다.

```bash
conda activate lerobot-arena
cd ~
git clone https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3.git
cd ~/Robotics-Simulation-Assignment-3
```

```bash
mkdir -p ~/vla_lab_runs/assignment3
curl -fL https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/download/v1.0/rby1-smolvla-025000.tar \
    -o ~/vla_lab_runs/rby1-smolvla-025000.tar
tar -xf ~/vla_lab_runs/rby1-smolvla-025000.tar -C ~/vla_lab_runs/assignment3
```

[최종 모델](https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/download/v1.0/rby1-smolvla-025000.tar)을 브라우저로 받았다면 압축을 풀고 `pretrained_model` 폴더를 그대로 사용한다. 아카이브의 SHA-256은 [Release의 SHA256SUMS](https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/download/v1.0/SHA256SUMS)와 비교할 수 있다.

| 경로 | 내용 |
|---|---|
| `~/Robotics-Simulation-Assignment-3/` | 실행 코드와 패치 |
| `~/vla_lab_runs/assignment3/pretrained_model/` | 모델 가중치, 설정 및 처리에 필요한 파일 6개 |
| `~/lightwheel_rby1_transfer/vla_lab/eval_seeds/` | 공개 평가 시드 목록 |
| `~/vla_lab_runs/eval_assignment3_날짜-시각/` | 실행별 결과와 실제 사용한 시드 |

[실행 코드](../vla_lab/runtime.py)는 처음 실행할 때 기존 강의 저장소의 고정 커밋을 `.work/`에 복제해 실험 패치를 적용한다. 로컬에 해당 커밋이 없으면 원본 GitHub에서 받는다. 현재 작업 중인 강의 코드와 가중치 폴더는 수정하지 않는다.

| 구성 요소 | 사용 버전 |
|---|---|
| [IsaacLab_RS](https://github.com/cailab-hy/IsaacLab_RS) | e83a5d2f11ca1b5f03b690e1978479e620c500e2 |
| [rby1-sim-isaac](https://github.com/cailab-hy/rby1-sim-isaac) | 146bec3b6530df919bcda1b0e8a646fcbe6766bf |
| [lightwheel_rby1_transfer](https://github.com/cailab-hy/lightwheel_rby1_transfer) | 6e869d5c95341c740e38fa8bebcc658bfaa6c64f |
| [LeRobot](https://github.com/huggingface/lerobot) | 0b067df57d21d3a02d6c511f1609172fa39ac29b |

<a id="evaluation"></a>

## 2. 제출 모델 평가

새 터미널에서는 아래 두 줄을 먼저 실행하고 필요한 평가 명령 하나를 선택한다.

```bash
conda activate lerobot-arena
cd ~/Robotics-Simulation-Assignment-3
```

### 전체 공개 시드

```bash
python vla_lab/eval_smolvla.py \
    --policy-path ~/vla_lab_runs/assignment3/pretrained_model \
    --seeds-dir ~/lightwheel_rby1_transfer/vla_lab/eval_seeds \
    --n-action-steps 50
```

실습 매뉴얼 §5에 따라 T1~T10에서 과업마다 공개 시드 `100000~100049`를 사용한다. 50스텝 분량의 행동을 모두 실행한 뒤 다시 추론한다. 카메라 3대, 15fps, 성공 판정 및 과업별 최대 스텝은 강의 평가기 설정을 따른다.

### 미공개 시드 또는 별도 시드 목록

```bash
python vla_lab/eval_smolvla.py \
    --policy-path ~/vla_lab_runs/assignment3/pretrained_model \
    --seeds-dir /absolute/path/to/eval_seeds \
    --n-action-steps 50
```

`--seeds-dir`에 실제 폴더 경로를 지정한다. 각 파일은 강의 형식의 JSON이며, 과업별로 앞에서부터 최대 50개를 순서대로 읽는다. 500회 평가하려면 각 파일에 시드 50개가 필요하다. 입력한 폴더에 파일이 없으면 평가가 중단된다. 공개 시드로 자동 대체하지 않는다.

### 특정 시드 한 개

```bash
python vla_lab/eval_smolvla.py \
    --policy-path ~/vla_lab_runs/assignment3/pretrained_model \
    --tasks T3 --seed 100000 \
    --n-action-steps 50
```

`--seed`는 선택한 과업별로 한 번만 실행한다. `--tasks`를 생략하면 같은 번호로 10개 과업을 한 번씩 평가한다. `--seed`와 `--seeds-dir` 중 하나만 사용한다.

### 결과 확인 및 중단 후 재개

기본 출력 경로는 실행 직후 터미널에 표시된다. `results.json`에 성공률, `failure_analysis.json`에 실패 단계, `seeds/`에 실제 시드 목록이 저장된다. 과업별 폴더에 궤적과 대표 영상이, `vram-*.csv`에 GPU 메모리 사용량이 남는다.

이전 결과를 이어서 평가하려면 기존과 같은 모델·과업·시드·실행 길이를 유지한다. 아래 `--output`에 기존 결과 폴더를 지정한다.

```bash
python vla_lab/eval_smolvla.py \
    --policy-path ~/vla_lab_runs/assignment3/pretrained_model \
    --seeds-dir ~/lightwheel_rby1_transfer/vla_lab/eval_seeds \
    --n-action-steps 50 \
    --output /absolute/path/to/previous_evaluation --resume
```

<a id="training"></a>

## 3. 시범 수집 → 학습 → 평가

이 절은 실험을 처음부터 재현할 때만 사용한다. 위에서 받은 제출 모델을 평가하는 데는 필요하지 않다. 저장소 루트에서 실행한다.

### 오라클 시범 수집과 병합

```bash
python vla_lab/reproduce.py collect --root runs/datasets/vla_lab
```

각 과업에서 시드 0부터 차례대로 시도하고 성공 시범 50개씩 저장한다. 과업별 변환·검증을 마친 뒤 병합한다. 실제 실험의 [수집 시드](../configs/demo_seeds.json)와 대조할 수 있다. 기존 병합본을 사용하면 수집은 생략하고 다음 단계의 `--dataset` 경로를 바꾼다.

### 25,000스텝 학습

```bash
python vla_lab/reproduce.py train \
    --condition final \
    --dataset runs/datasets/vla_lab/merged/RBY1-T1-T10-Oracle
```

| `--condition` | 비전 인코더 | TCP 위치 손실 |
|---|---|---|
| `baseline` | 동결 | 없음 |
| `vision` | 전체 학습 | 없음 |
| `tcp` | 동결 | 추가 |
| `final` | 전체 학습 | 추가 |

### 직접 학습한 체크포인트 평가

```bash
python vla_lab/eval_smolvla.py \
    --policy-path runs/final/checkpoints/025000/pretrained_model \
    --seeds-dir ~/lightwheel_rby1_transfer/vla_lab/eval_seeds \
    --n-action-steps 50 \
    --output runs/eval-final
```

다른 조건은 입력과 출력 경로의 `final`을 해당 조건 이름으로 바꾼다. 네 조건의 공개 평가가 모두 끝나면 다음 명령으로 비교표를 만든다.

```bash
python scripts/summarize.py --from-eval runs/eval-baseline runs/eval-vision runs/eval-tcp runs/eval-final --output runs/recomputed
```

## 4. 구현과 분석

- [Lightwheel 패치](../patches/lightwheel.patch)는 학습 메모리 한도 지정, RGB 버퍼 준비 확인, 중단 평가 복구, TCP 형상 추출 및 진단 코드를 포함한다. 시범은 기본 오라클과 변환기로 수집했다. 렌더링 재시도 중 물리 시간을 진행하지 않는다.
- [LeRobot 패치](../patches/lerobot.patch)는 SmolVLA 설정과 모델 변경분이다. 인코더 전체 학습은 expert 전용 동결 처리 뒤 vision_model을 학습 가능하게 만든다. TCP 손실은 흐름 예측으로 복원한 행동과 시범의 양팔 관절을 순기구학으로 변환한다. 양손의 XYZ 여섯 성분을 0.10m 단위로 정규화해 평균제곱오차를 더한다. 평가에는 기본 select_action을 사용한다.
- [학습 설정](../configs/)은 저장된 train_config.json에서 개인 경로만 치환했다. 위 네 가지 설정의 원본은 [학습 스크립트](../vla_lab/reproduce.py)에서 확인할 수 있다. 소스에 남은 다른 연구용 옵션은 네 조건에서 비활성화했다. 동결 조건은 7GiB, 전체 학습은 12GiB의 PyTorch 할당 상한을 사용했다. 이는 실제 사용량과 다르다. 실제 nvidia-smi 로그는 results/의 CSV에 있다. 원본 베이스라인의 별도 VRAM 시계열은 확보하지 못했다.
- [에피소드 표](../results/episodes.csv)의 한 행은 조건·과업·시드 하나다. 각 조건의 공개 시드 중복 및 누락을 검사하고 총 성공, 단계별 실패, 같은 시드의 전환, T3 거리 중앙값을 계산한다. 빈 거리 값은 T3 이외의 과업이다. 학습 시드 간 변동과 공개 시드 이외의 일반화는 측정하지 않았다.

## 5. 원본과 변경 이력

LeRobot 패치의 원본은 Hugging Face LeRobot v0.4.3이다. [원본 라이선스](LeRobot-LICENSE)와 원본 파일의 저작권 표시를 유지한다. SmolVLA의 모델 및 설정 파일을 이 실험에 맞게 변경했다. 실습 코드의 변경 내역은 patches/lightwheel.patch로 제공한다. 시뮬레이터와 외부 로봇 및 장면 에셋은 포함하지 않는다.
