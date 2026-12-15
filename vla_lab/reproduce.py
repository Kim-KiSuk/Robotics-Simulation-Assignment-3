"""Optional reproduction of the course demonstrations and the four training conditions."""
import argparse
import json
import subprocess
from pathlib import Path

from runtime import LAB, PYTHON, ROOT, SCRIPTS, prepare


def collect(root, env):
    demos = [root / f"T{i}" / "oracle" for i in range(1, 11)]
    if any(d.exists() or d.with_name("oracle_raw").exists() for d in demos):
        raise SystemExit(f"기존 시범이 있습니다. 빈 폴더를 지정하세요. {root}")
    for d in demos:
        subprocess.run([PYTHON, SCRIPTS / "collect_oracle.py", "--task", d.parent.name,
                        "--num-demos", "50", "--seed-start", "0", "--max-attempts", "10000",
                        "--output", d], cwd=LAB, env=env, check=True)
        subprocess.run([PYTHON, LAB / "scripts/export_dataset.py", "--output", d, "--format", "rby1",
                        "--validate"], cwd=LAB, env=env, check=True)
    subprocess.run([PYTHON, SCRIPTS / "merge_datasets.py", "--inputs", *demos, "--output",
                    root / "merged/RBY1-T1-T10-Oracle"], cwd=LAB, env=env, check=True)


def train(name, data, env):
    info = json.loads((data / "meta/info.json").read_text())
    if (info["total_episodes"], info["total_tasks"], info["fps"]) != (500, 10, 15):
        raise SystemExit("시범 500개, 과업 10개, 15fps의 병합 데이터를 지정하세요.")
    tune = name in ("vision", "final")
    rename = {f"observation.images.{cam}": f"observation.images.camera{i}"
              for i, cam in enumerate(("front", "left", "right"), 1)}
    args = [
        "--policy.path=lerobot/smolvla_base", "--policy.device=cuda", "--policy.push_to_hub=false",
        "--policy.scheduler_decay_steps=25000", "--dataset.repo_id=local/RBY1-T1-T10-Oracle",
        f"--dataset.root={data}", f"--rename_map={json.dumps(rename)}", "--batch_size=16",
        "--steps=25000", "--save_freq=5000", "--log_freq=100", "--num_workers=4", "--seed=1000",
        "--wandb.enable=false", f"--output_dir={ROOT / 'runs' / name}",
        f"--policy.freeze_vision_encoder={str(not tune).lower()}", "--policy.train_expert_only=true",
        f"--policy.tune_full_vision_encoder={str(tune).lower()}",
    ]
    if name in ("tcp", "final"):
        geometry = subprocess.check_output([PYTHON, SCRIPTS / "tcp_policy_config.py", "--action-loss", data],
                                           cwd=LAB, env=env, text=True).strip()
        args.append(f"--policy.action_tcp_loss={geometry}")
    log = ROOT / "runs/logs" / f"train-{name}.csv"
    subprocess.run([PYTHON, SCRIPTS / "vram_monitor.py", "--out", log, "--",
                    PYTHON, SCRIPTS / "train_smolvla.py", "--max-vram-gb", "12" if tune else "7",
                    "--", *args], cwd=LAB, env=env, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("collect").add_argument("--root", type=Path, required=True)
    training = commands.add_parser("train")
    training.add_argument("--condition", choices=("baseline", "vision", "tcp", "final"), required=True)
    training.add_argument("--dataset", type=Path, required=True)
    opts = parser.parse_args()
    if opts.command == "collect":
        collect(opts.root.expanduser().resolve(), prepare())
    else:
        train(opts.condition, opts.dataset.expanduser().resolve(), prepare())
