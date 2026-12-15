# RB-Y1 실험 재현

아래 명령은 Linux Bash에서 실행한다. 강의 12주차 51~53쪽 및 VLA 실습 매뉴얼의 환경을 사용한다. 원본 저장소를 직접 수정하지 않고 두 소스 트리의 별도 복사본에 패치를 적용한다.

## 1. 환경과 Git 다운로드

Python 3.11, Isaac Sim 5.1, Isaac Lab 2.3, LeRobot 0.4.3, FFmpeg 7.1.1, Pinocchio 4.1.0이 설치된 강의용 lerobot-arena 환경과 Lightwheel 캐시를 사용한다. 빈 PC에서는 강의 매뉴얼에 따라 NVIDIA 드라이버, Miniforge, Isaac Sim 라이선스 및 아래 두 에셋 저장소를 먼저 준비한다. 이미 있는 저장소의 체크아웃은 변경하지 않는다.

| 구성 요소 | 사용 버전 |
|---|---|
| [IsaacLab_RS](https://github.com/cailab-hy/IsaacLab_RS) | e83a5d2f11ca1b5f03b690e1978479e620c500e2 |
| [rby1-sim-isaac](https://github.com/cailab-hy/rby1-sim-isaac) | 146bec3b6530df919bcda1b0e8a646fcbe6766bf |
| [lightwheel_rby1_transfer](https://github.com/cailab-hy/lightwheel_rby1_transfer) | 6e869d5c95341c740e38fa8bebcc658bfaa6c64f |
| [LeRobot](https://github.com/huggingface/lerobot) | 0b067df57d21d3a02d6c511f1609172fa39ac29b |

이미 강의 환경과 캐시가 준비됐다면 [평가 명령 파일](../evaluate.txt)을 내려받아 `bash evaluate.txt`를 실행한다. 아래는 준비와 평가를 나누어 실행하는 방법이다.

기본 에셋 경로는 `~/IsaacLab_RS`와 `~/rby1-sim-isaac`이다. 다른 위치를 쓰면 `RBY1_ISAACLAB_ROOT`와 `RBY1_SIM_ROOT`를 지정한다.

```bash
conda activate lerobot-arena
cd ~
git clone https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3.git
cd ~/Robotics-Simulation-Assignment-3
./scripts/setup.sh
./scripts/model.sh
```

[setup.sh](../scripts/setup.sh)는 표의 마지막 두 저장소를 `.work/`에 받고 실험 버전으로 고정한 뒤 변경분을 적용한다. 이미 강의용 Git 저장소가 있으면 `./scripts/setup.sh` 한 줄을 아래 명령으로 대체할 수 있다.

```bash
LIGHTWHEEL_SOURCE="$HOME/lightwheel_rby1_transfer" LEROBOT_SOURCE="$HOME/lerobot" ./scripts/setup.sh
```

[model.sh](../scripts/model.sh)는 [Release v1.0](https://github.com/Kim-KiSuk/Robotics-Simulation-Assignment-3/releases/tag/v1.0)의 최종 모델 한 개를 검증하고 압축을 푼다. 이미 받은 `rby1-smolvla-025000.tar`를 `models/`에 두면 다운로드를 생략한다. 직접 학습할 때는 이 단계가 필요 없다.

강의 환경에 캐시가 없으면 패키지 버전은 `.work/lightwheel_rby1_transfer/vla_lab/requirements-lock.txt`와 맞추고 다음을 한 번 실행한다.

```bash
conda activate lerobot-arena
hf download lerobot/smolvla_base
hf download HuggingFaceTB/SmolVLM2-500M-Video-Instruct
python .work/lightwheel_rby1_transfer/vla_lab/scripts/fetch_assets.py
```

<a id="evaluation"></a>

## 2. 제출 모델 평가

실습 매뉴얼 §5에 따라 저장소 루트에서 실행한다. [평가 명령](../vla_lab/eval_smolvla.sh)은 패치된 LeRobot을 불러오고 강의 평가기에 인자를 전달한다. 아래 명령은 목적에 맞게 하나씩 선택한다.

### 공개 시드로 전체 평가

```bash
conda activate lerobot-arena
cd ~/Robotics-Simulation-Assignment-3
./vla_lab/eval_smolvla.sh \
    --policy-path "$PWD/models/pretrained_model" \
    --output "$HOME/vla_lab_runs/eval_assignment3" \
    --n-action-steps 50
```

기본값은 T1~T10 각 50회다. 공개 시드는 과업별 `100000~100049`이고, 최대 스텝은 강의 `eval_horizons.json`을 따른다. 장면, 카메라 3대, 15fps 제어, 성공 판정을 유지한다.

### T3 한 회만 확인

```bash
conda activate lerobot-arena
cd ~/Robotics-Simulation-Assignment-3
./vla_lab/eval_smolvla.sh \
    --policy-path "$PWD/models/pretrained_model" \
    --output "$HOME/vla_lab_runs/eval_assignment3_quick" \
    --n-action-steps 50 --tasks "T3" --episodes 1
```

### 조교용 미공개 시드 평가

`/absolute/path/to/eval_seeds`를 강의 형식의 `T1.json`부터 `T10.json`까지 들어 있는 폴더로 바꾼다. 공개 평가와 다른 출력 경로를 사용한다.

```bash
conda activate lerobot-arena
cd ~/Robotics-Simulation-Assignment-3
./vla_lab/eval_smolvla.sh \
    --policy-path "$PWD/models/pretrained_model" \
    --output "$HOME/vla_lab_runs/eval_assignment3_private" \
    --n-action-steps 50 \
    --seeds-dir /absolute/path/to/eval_seeds
```

### 중단 후 재개 및 결과 확인

동일한 모델·시드·출력 폴더·평가 설정을 유지하고 기존 명령 끝에 `--resume`을 붙인다. 새 평가에는 빈 출력 폴더를 사용한다. 결과 폴더에 전체 성공률(`results.json`), 실패 단계(`failure_analysis.json`), 과업별 `episodes.json`, 시드별 궤적, 대표 영상과 `vram-*.csv`가 저장된다.

<a id="training"></a>

## 3. 시범 수집부터 네 조건 학습까지

README의 수집·학습 명령을 Python으로 직접 실행할 때 사용하는 세부 절차다. 1번에서 준비한 저장소 루트에서 다음 환경을 설정한다. 이후 명령은 같은 터미널에서 실행한다.

```bash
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
```

### 시범 수집과 변환

기존 시범 500개가 있으면 아래 수집 블록은 건너뛴다. 기본 병합본은 `~/datasets/vla_lab/merged/RBY1-T1-T10-Oracle`이다. 새로 수집하면 과업별로 시드 0부터 순서대로 시도해 성공한 50개를 저장한다. 성공 시드는 시뮬레이션에 따라 달라질 수 있으므로 [실험 기록](../configs/demo_seeds.json)과 대조한다.

```bash
export VLA_DATASET_ROOT="$PWD/runs/datasets/vla_lab/merged/RBY1-T1-T10-Oracle"
(
  set -e
  root="$PWD/runs/datasets/vla_lab"
  for task in T{1..10}; do
    dest="$root/$task/oracle"
    [[ ! -e "$dest" && ! -e "${dest}_raw" ]] || { echo "이미 데이터가 있음 $dest"; exit 1; }
    python "$scripts/collect_oracle.py" --task "$task" --num-demos 50 \
      --seed-start 0 --max-attempts 10000 --output "$dest"
    python "$lab/scripts/export_dataset.py" --output "$dest" --format rby1 --validate
  done
  python "$scripts/merge_datasets.py" --inputs "$root"/T{1..10}/oracle --output "$VLA_DATASET_ROOT"
)
```

### 학습과 평가

기존 병합본이 다른 경로에 있으면 `VLA_DATASET_ROOT`를 그 경로로 설정한다. 아래 명령은 최종 조건 하나를 학습하고 평가한다. 네 조건을 한 번씩 재현하려면 실행 전에 `for name in final; do`를 `for name in baseline vision tcp final; do`로 바꾼다. 각 조건은 같은 병합본과 기본 모델에서 시작한다.

```bash
(
  set -e
  data="${VLA_DATASET_ROOT:-$HOME/datasets/vla_lab/merged/RBY1-T1-T10-Oracle}"
  python -c 'import json,sys; a=json.load(open(sys.argv[1])); assert [a[k] for k in ("total_episodes","total_tasks","fps")]==[500,10,15]' "$data/meta/info.json"
  seeds="$lab/vla_lab/eval_seeds"
  for name in final; do
    case "$name" in
      baseline|tcp) tune=false; freeze=true; cap=7 ;;
      vision|final) tune=true; freeze=false; cap=12 ;;
      *) exit 2 ;;
    esac
    args=(--policy.freeze_vision_encoder="$freeze" --policy.train_expert_only=true --policy.tune_full_vision_encoder="$tune")
    if [[ "$name" == tcp || "$name" == final ]]; then
      geom="$(python "$scripts/tcp_policy_config.py" --action-loss "$data")"
      args+=(--policy.action_tcp_loss="$geom")
    fi
    python "$scripts/vram_monitor.py" --out "$PWD/runs/logs/train-$name.csv" -- \
      python "$scripts/train_smolvla.py" --max-vram-gb "$cap" -- \
        --policy.path=lerobot/smolvla_base \
        --policy.device=cuda \
        --policy.push_to_hub=false \
        --policy.scheduler_decay_steps=25000 \
        --dataset.repo_id=local/RBY1-T1-T10-Oracle \
        --dataset.root="$data" \
        --rename_map='{"observation.images.front": "observation.images.camera1", "observation.images.left": "observation.images.camera2", "observation.images.right": "observation.images.camera3"}' \
        --batch_size=16 \
        --steps=25000 \
        --save_freq=5000 \
        --log_freq=100 \
        --num_workers=4 \
        --seed=1000 \
        --wandb.enable=false \
        --output_dir="$PWD/runs/$name" "${args[@]}"

    model="$PWD/runs/$name/checkpoints/025000/pretrained_model"
    out="$PWD/runs/eval-$name"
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
  done
)
```

네 조건의 평가를 모두 마친 경우 다음 명령으로 비교표를 다시 만든다.

```bash
python scripts/summarize.py --from-eval runs/eval-{baseline,vision,tcp,final} --output runs/recomputed
```

## 4. 구현과 분석

- [Lightwheel 패치](../patches/lightwheel.patch)는 학습 메모리 한도 지정, RGB 버퍼 준비 확인, 중단 평가 복구, TCP 형상 추출 및 진단 코드를 포함한다. 시범은 기본 오라클과 변환기로 수집했다. 렌더링 재시도 중 물리 시간을 진행하지 않는다.
- [LeRobot 패치](../patches/lerobot.patch)는 SmolVLA 설정과 모델 변경분이다. 인코더 전체 학습은 expert 전용 동결 처리 뒤 vision_model을 학습 가능하게 만든다. TCP 손실은 흐름 예측으로 복원한 행동과 시범의 양팔 관절을 순기구학으로 변환한다. 양손의 XYZ 여섯 성분을 0.10m 단위로 정규화해 평균제곱오차를 더한다. 평가에는 기본 select_action을 사용한다.
- [학습 설정](../configs/)은 저장된 train_config.json에서 개인 경로만 치환했다. 위 네 가지 설정의 원본은 [학습 스크립트](../scripts/train.sh)에서 확인할 수 있다. 소스에 남은 다른 연구용 옵션은 네 조건에서 비활성화했다. 동결 조건은 7GiB, 전체 학습은 12GiB의 PyTorch 할당 상한을 사용했다. 이는 실제 사용량과 다르다. 실제 nvidia-smi 로그는 results/의 CSV에 있다. 원본 베이스라인의 별도 VRAM 시계열은 확보하지 못했다.
- [에피소드 표](../results/episodes.csv)의 한 행은 조건·과업·시드 하나다. 각 조건의 공개 시드 중복 및 누락을 검사하고 총 성공, 단계별 실패, 같은 시드의 전환, T3 거리 중앙값을 계산한다. 빈 거리 값은 T3 이외의 과업이다. 학습 시드 간 변동과 공개 시드 이외의 일반화는 측정하지 않았다.

## 5. 원본과 변경 이력

LeRobot 패치의 원본은 Hugging Face LeRobot v0.4.3이다. [원본 라이선스](LeRobot-LICENSE)와 원본 파일의 저작권 표시를 유지한다. SmolVLA의 모델 및 설정 파일을 이 실험에 맞게 변경했다. 실습 코드의 변경 내역은 patches/lightwheel.patch로 제공한다. 시뮬레이터와 외부 로봇 및 장면 에셋은 포함하지 않는다.
