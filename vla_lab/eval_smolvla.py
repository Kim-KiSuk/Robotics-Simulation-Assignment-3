"""Run the course evaluator on T1–T10 using the submitted model or another checkpoint."""
import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path

from runtime import PYTHON, SCRIPTS, prepare
from submission_model import SUBMISSION, prepare_submission

TASKS = [f"T{i}" for i in range(1, 11)]


def read_seeds(folder, task, count):
    path = folder / f"{task}.json"
    try:
        info = json.loads(path.read_text())
        seeds = info["seeds"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"시드 파일을 읽을 수 없습니다. {path} ({exc})") from exc
    if info.get("task", task) != task or not isinstance(seeds, list):
        raise SystemExit(f"과업 또는 시드 목록 형식을 확인하세요. {path}")
    seeds = seeds[:count]
    if not seeds or not all(type(s) is int and s >= 0 for s in seeds) or len(set(seeds)) != len(seeds):
        raise SystemExit(f"서로 다른 0 이상의 정수 시드가 필요합니다. {path}")
    return seeds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy-path", type=Path, default=SUBMISSION, help="default: repository pretrained_model/")
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--seeds-dir", type=Path, help="folder containing T1.json through T10.json")
    select.add_argument("--seed", type=int, help="one layout seed per selected task")
    parser.add_argument("--tasks", nargs="+", default=TASKS, help="for example T1 T3")
    parser.add_argument("--episodes", type=int, help="first N seeds per task (default 50)")
    parser.add_argument("--n-action-steps", type=int, default=50)
    parser.add_argument("--output", type=Path, help="default: a fresh folder under ~/vla_lab_runs")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--no-video", action="store_true")
    args = parser.parse_args()
    tasks = " ".join(args.tasks).split()
    if not tasks or len(set(tasks)) != len(tasks) or not set(tasks).issubset(TASKS):
        parser.error("--tasks에는 T1부터 T10까지 중복 없이 지정하세요.")
    if args.resume and not args.output:
        parser.error("--resume에는 기존 --output 경로가 필요합니다.")
    if args.seed is not None and (args.seed < 0 or args.episodes not in (None, 1)):
        parser.error("--seed는 한 과업당 한 번 평가할 0 이상의 정수입니다.")
    if args.episodes is not None and args.episodes < 1:
        parser.error("--episodes는 1 이상이어야 합니다.")
    env = prepare()
    folder = (args.seeds_dir or SCRIPTS.parent / "eval_seeds").expanduser().resolve()
    requested = args.episodes or 50
    seeds = {task: [args.seed] if args.seed is not None else read_seeds(folder, task, requested)
             for task in tasks}
    model = args.policy_path.expanduser().resolve()
    if model in (SUBMISSION, SUBMISSION / "model.safetensors"):
        model = prepare_submission()
    for name in ("model.safetensors", "config.json", "policy_preprocessor.json", "policy_postprocessor.json"):
        if not (model / name).is_file():
            parser.error(f"체크포인트 파일이 없습니다. {model / name}")
    for stage in ("preprocessor", "postprocessor"):
        config = json.loads((model / f"policy_{stage}.json").read_text())
        for step in config["steps"]:
            if step.get("state_file") and not (model / step["state_file"]).is_file():
                parser.error(f"정규화 통계 파일이 없습니다. {model / step['state_file']}")
    if not 1 <= args.n_action_steps <= json.loads((model / "config.json").read_text())["chunk_size"]:
        parser.error("--n-action-steps가 모델의 행동 묶음 길이 범위를 벗어납니다.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    out = (args.output or Path.home() / "vla_lab_runs" / f"eval_assignment3_{stamp}").expanduser().resolve()
    if args.resume:
        if not out.is_dir():
            parser.error(f"재개할 폴더가 없습니다. {out}")
        if any((out / t).exists() for t in set(TASKS) - set(tasks)):
            parser.error("기존 출력 폴더에 선택하지 않은 과업이 있습니다. 기존 과업을 모두 지정하세요.")
    elif out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error(f"기존 결과가 있습니다. --resume을 사용하거나 --output을 생략하세요. {out}")
    out.mkdir(parents=True, exist_ok=True)
    print(f"평가 결과 폴더  {out}", flush=True)
    print("과업별 평가 횟수  " + "  ".join(f"{t} {len(s)}회" for t, s in seeds.items()), flush=True)
    # Snapshot exactly the selected layouts so changing the input files mid-run cannot mix trials.
    selected = out / "seeds"
    selected.mkdir(exist_ok=True)
    for task, values in seeds.items():
        path = selected / f"{task}.json"
        if path.exists() and json.loads(path.read_text())["seeds"] != values:
            parser.error(f"기존 평가와 시드가 다릅니다. {path}")
        if not path.exists():
            path.write_text(json.dumps({"task": task, "seeds": values}) + "\n")
    for task in tasks:
        cmd = [PYTHON, SCRIPTS / "eval_smolvla.py", "--task", task, "--policy-path", model,
               "--output", out, "--seeds-dir", selected, "--episodes", str(len(seeds[task])),
               "--n-action-steps", str(args.n_action_steps)]
        if args.no_video:
            cmd.append("--no-video")
        if args.resume:
            cmd.append("--resume")
        subprocess.run([PYTHON, SCRIPTS / "vram_monitor.py", "--out", out / f"vram-{task}-{stamp}.csv",
                        "--", *cmd], env=env, check=True)
        summary = out / task / "summary.json"
        if not summary.is_file() or json.loads(summary.read_text())["episodes"] != len(seeds[task]):
            raise SystemExit(f"{task} 평가가 완료되지 않았습니다. {summary}")
    subprocess.run([PYTHON, SCRIPTS / "eval_summary.py", "--output", out], env=env, check=True)
    subprocess.run([PYTHON, SCRIPTS / "failure_analysis.py", "--eval", out], env=env, check=True)
    print(f"평가 결과 폴더  {out}")


if __name__ == "__main__":
    main()
