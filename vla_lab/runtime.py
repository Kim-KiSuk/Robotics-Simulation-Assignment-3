"""Use the pinned course and LeRobot sources without editing the user's checkouts."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work"
LAB = WORK / "lightwheel_rby1_transfer"
SCRIPTS = LAB / "vla_lab" / "scripts"
PYTHON = sys.executable


def prepare_repo(name, source, revision, patch):
    directory = WORK / name
    if not (directory / ".git").is_dir():
        # A local clone reads committed files, even if the lab checkout has local edits.
        local = Path(os.environ.get("RBY1_REPOS_ROOT", Path.home())) / name
        if (local / ".git").exists() and subprocess.run(
            ["git", "-C", local, "cat-file", "-e", revision + "^{commit}"],
            stderr=subprocess.DEVNULL,
        ).returncode == 0:
            source = local
        subprocess.run(["git", "clone", "--quiet", "--no-checkout", source, directory], check=True)
        subprocess.run(["git", "-C", directory, "checkout", "--quiet", "--detach", revision], check=True)
    git = ["git", "-C", directory]
    if subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip() != revision:
        raise SystemExit(f"실험 버전과 다른 저장소입니다. {directory}")
    diff = ROOT / "patches" / patch
    already = subprocess.run(git + ["apply", "--reverse", "--check", diff], stderr=subprocess.DEVNULL)
    if already.returncode:
        subprocess.run(git + ["apply", diff], check=True)


def prepare():
    WORK.mkdir(exist_ok=True)
    prepare_repo("lightwheel_rby1_transfer", "https://github.com/cailab-hy/lightwheel_rby1_transfer.git",
                 "6e869d5c95341c740e38fa8bebcc658bfaa6c64f", "lightwheel.patch")
    prepare_repo("lerobot", "https://github.com/huggingface/lerobot.git",
                 "0b067df57d21d3a02d6c511f1609172fa39ac29b", "lerobot.patch")
    # Set the environment only for the child Python processes.
    env = os.environ.copy()
    env.setdefault("RBY1_REPOS_ROOT", str(Path.home()))
    env["RBY1_LEROBOT_ROOT"] = str(WORK / "lerobot")
    env.setdefault("OPENBLAS_NUM_THREADS", "1")
    env.setdefault("HF_HUB_OFFLINE", "1")
    lib = Path(sys.prefix) / "lib"

    def prepend(key, *paths):
        env[key] = os.pathsep.join([str(p) for p in paths] + ([env[key]] if env.get(key) else []))

    prepend("PYTHONPATH", LAB / "scripts", WORK / "lerobot/src", SCRIPTS)
    prepend("LD_LIBRARY_PATH", lib)
    if (lib / "libstdc++.so.6").exists():
        prepend("LD_PRELOAD", lib / "libstdc++.so.6")
    return env


def validate_checkpoint(model):
    """Require a complete LeRobot directory. Never substitute a different checkpoint."""
    import hashlib
    import json

    for name in ("model.safetensors", "config.json", "policy_preprocessor.json", "policy_postprocessor.json"):
        path = model / name
        if not path.is_file():
            raise SystemExit(f"체크포인트 파일이 없습니다. {path}")
        if name.startswith("policy_"):
            for step in json.loads(path.read_text())["steps"]:
                if step.get("state_file") and not (model / step["state_file"]).is_file():
                    raise SystemExit(f"정규화 통계 파일이 없습니다. {model / step['state_file']}")
    with (model / "model.safetensors").open("rb") as weights:
        if weights.readline(128).startswith(b"version https://git-lfs.github.com/spec/"):
            raise SystemExit(
                "Git LFS 포인터만 있습니다. 저장소 루트에서 다음 명령을 실행하세요.\n"
                "git lfs install --local && git lfs pull"
            )
        if model == ROOT / "pretrained_model":
            weights.seek(0)
            digest = hashlib.file_digest(weights, "sha256").hexdigest()
            if digest != "2d3fbce30d8520df1641545d7add80e86c9fc623241189b03b3dfbf3a17a79e5":
                raise SystemExit("제출 모델의 SHA-256이 원본과 다릅니다. 가중치를 확인하세요.")


if __name__ == "__main__":
    validate_checkpoint(Path(sys.argv[1]).expanduser().resolve())
    prepare()
