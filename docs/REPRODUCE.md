# RB-Y1 실험 재현

아래 명령은 Linux에서 이 저장소의 루트를 기준으로 실행한다. 강의 12주차 51~53쪽 및 VLA 실습 매뉴얼의 환경을 사용한다. 원본 저장소를 직접 수정하지 않고 두 소스 트리의 별도 복사본에 패치를 적용한다.

## 1. 준비

Python 3.11, Isaac Sim 5.1, Isaac Lab 2.3, LeRobot 0.4.3, FFmpeg 7.1.1, Pinocchio 4.1.0이 설치된 강의용 lerobot-arena 환경과 Lightwheel 캐시를 사용한다. 빈 PC에서는 강의 매뉴얼에 따라 NVIDIA 드라이버, Miniforge, Isaac Sim 라이선스 및 아래 두 에셋 저장소를 먼저 준비한다. 이미 있는 저장소의 체크아웃은 변경하지 않는다.

| 구성 요소 | 사용 버전 |
|---|---|
| [IsaacLab_RS](https://github.com/cailab-hy/IsaacLab_RS) | e83a5d2f11ca1b5f03b690e1978479e620c500e2 |
| [rby1-sim-isaac](https://github.com/cailab-hy/rby1-sim-isaac) | 146bec3b6530df919bcda1b0e8a646fcbe6766bf |
| [lightwheel_rby1_transfer](https://github.com/cailab-hy/lightwheel_rby1_transfer) | 6e869d5c95341c740e38fa8bebcc658bfaa6c64f |
| [LeRobot](https://github.com/huggingface/lerobot) | 0b067df57d21d3a02d6c511f1609172fa39ac29b |

```bash
conda activate lerobot-arena
./scripts/setup.sh
source scripts/env.sh
```

기본 위치는 ~/IsaacLab_RS와 ~/rby1-sim-isaac이다. 위치가 다르면 RBY1_ISAACLAB_ROOT와 RBY1_SIM_ROOT를 지정한다. setup.sh는 마지막 두 저장소를 .work/에 생성한다. 강의용 복사본이 있으면 다음 명령으로 네트워크 없이 준비할 수 있다.

```bash
LIGHTWHEEL_SOURCE="$HOME/lightwheel_rby1_transfer" LEROBOT_SOURCE="$HOME/lerobot" ./scripts/setup.sh
```

패키지 버전은 .work/lightwheel_rby1_transfer/vla_lab/requirements-lock.txt를 따른다. 첫 실행 때 캐시가 없다면 아래를 실행한다.

```bash
hf download lerobot/smolvla_base
hf download HuggingFaceTB/SmolVLM2-500M-Video-Instruct
./.work/lightwheel_rby1_transfer/vla_lab/fetch_assets.sh
```

## 2. 제출 모델 한 개만 평가하기

[평가 명령 파일](../evaluate.txt)의 실행 위치는 이 저장소 루트다. [실행 스크립트](../vla_lab/eval_smolvla.sh)가 패치한 LeRobot 경로를 활성화하고 `.work/lightwheel_rby1_transfer/vla_lab/eval_smolvla.sh`로 모든 인자를 전달한다.

[Release v1.0](https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/tag/v1.0)의 rby1-smolvla-025000.tar에는 최종 모델과 전처리·후처리 설정, 정규화 통계만 담았다. 직접 받은 경우 models/에 넣는다. 원격 다운로드와 로컬 파일 모두 동일한 SHA-256을 확인한다.

```bash
./scripts/model.sh
source scripts/env.sh
"$lab/run_python.sh" scripts/check_model.py models/pretrained_model
./vla_lab/eval_smolvla.sh --policy-path "$PWD/models/pretrained_model" --output "$PWD/runs/smoke" --n-action-steps 50 --tasks T3 --episodes 1
./vla_lab/eval_smolvla.sh \
    --policy-path "$PWD/models/pretrained_model" \
    --output "$HOME/vla_lab_runs/eval_assignment3" \
    --n-action-steps 50
```

첫 번째 검사는 합성 입력 한 번으로 파일과 출력 형태만 확인한다. 다음 명령은 실제 시뮬레이션 한 회, 마지막 명령은 전체 평가다. 입력·시드·과업 수가 달라지면 새 출력 폴더를 사용한다. 중단 후 같은 모델과 조건으로 같은 명령에 `--resume`을 추가하면 저장이 완료된 에피소드부터 확인한다. 조교 평가에는 별도 출력 경로와 시드 폴더를 쓴다.

```bash
./vla_lab/eval_smolvla.sh \
    --policy-path "$PWD/models/pretrained_model" \
    --output "$HOME/vla_lab_runs/eval_assignment3_private" \
    --n-action-steps 50 \
    --seeds-dir /absolute/path/to/eval_seeds
```

시드 파일 이름과 JSON 구조는 강의 eval_seeds 디렉터리를 따른다. 추가 옵션은 강의 평가기에 그대로 전달한다. 평가 출력에는 results.json, failure_analysis.json, 과업별 episodes.json, 시드별 궤적과 영상, 최대 VRAM 확인용 CSV가 포함된다.

## 3. 시범 수집부터 네 조건 학습까지

원래 시범 500개가 있으면 수집 단계를 건너뛴다. 기본 경로는 ~/datasets/vla_lab/merged/RBY1-T1-T10-Oracle이다. 새로 수집하면 아래처럼 새 경로를 사용한다. 각 과업의 시드 0부터 순서대로 시도하고 성공한 50개를 저장해 변환·검증 후 병합한다. 시뮬레이터 환경에 따라 성공한 시드가 달라질 수 있으므로 [실험 기록](../configs/demo_seeds.json)과 대조한다.

```bash
export RBY1_DATASETS_ROOT="$PWD/runs/datasets"
./scripts/data.sh
```

기존 병합본 경로를 직접 지정하려면 VLA_DATASET_ROOT를 설정한다. 실험마다 같은 입력을 사용한다. 네 조건을 순차 실행하려면 다음을 사용한다. 최종 모델 하나만 학습하려면 루프 목록에서 final만 남긴다.

```bash
set -e
for name in baseline vision tcp final; do
  ./scripts/train.sh "$name"
  ./vla_lab/eval_smolvla.sh --policy-path "$PWD/runs/$name/checkpoints/025000/pretrained_model" \
      --output "$PWD/runs/eval-$name" --n-action-steps 50
done
python scripts/summarize.py --from-eval runs/eval-{baseline,vision,tcp,final} --output runs/recomputed
```

## 4. 구현과 분석

- [Lightwheel 패치](../patches/lightwheel.patch)는 학습 메모리 한도 지정, RGB 버퍼 준비 확인, 중단 평가 복구, TCP 형상 추출 및 진단 코드를 포함한다. 시범은 기본 오라클과 변환기로 수집했다. 렌더링 재시도 중 물리 시간을 진행하지 않는다.
- [LeRobot 패치](../patches/lerobot.patch)는 SmolVLA 설정과 모델 변경분이다. 인코더 전체 학습은 expert 전용 동결 처리 뒤 vision_model을 학습 가능하게 만든다. TCP 손실은 흐름 예측으로 복원한 행동과 시범의 양팔 관절을 순기구학으로 변환한다. 양손의 XYZ 여섯 성분을 0.10m 단위로 정규화해 평균제곱오차를 더한다. 평가에는 기본 select_action을 사용한다.
- [학습 설정](../configs/)은 저장된 train_config.json에서 개인 경로만 치환했다. 재현 실행은 scripts/train.sh를 쓴다. 소스에 남은 다른 연구용 옵션은 네 조건에서 비활성화했다. 동결 조건은 7GiB, 전체 학습은 12GiB의 PyTorch 할당 상한을 사용했다. 이는 실제 사용량과 다르다. 실제 nvidia-smi 로그는 results/의 CSV에 있다. 원본 베이스라인의 별도 VRAM 시계열은 확보하지 못했다.
- [에피소드 표](../results/episodes.csv)의 한 행은 조건·과업·시드 하나다. 각 조건의 공개 시드 중복 및 누락을 검사하고 총 성공, 단계별 실패, 같은 시드의 전환, T3 거리 중앙값을 계산한다. 빈 거리 값은 T3 이외의 과업이다. 학습 시드 간 변동과 공개 시드 이외의 일반화는 측정하지 않았다.

## 5. 원본과 변경 이력

LeRobot 패치의 원본은 Hugging Face LeRobot v0.4.3이다. [원본 라이선스](LeRobot-LICENSE)와 원본 파일의 저작권 표시를 유지한다. SmolVLA의 모델 및 설정 파일을 이 실험에 맞게 변경했다. 실습 코드의 변경 내역은 patches/lightwheel.patch로 제공한다. 시뮬레이터와 외부 로봇 및 장면 에셋은 포함하지 않는다.
