"""Prepare the single published checkpoint for the unmodified LeRobot loader."""
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen

from runtime import ROOT, WORK

SUBMISSION = ROOT / "pretrained_model"
CONFIG = ROOT / "configs" / "inference"
SHA256 = "2d3fbce30d8520df1641545d7add80e86c9fc623241189b03b3dfbf3a17a79e5"
URL = ("https://media.githubusercontent.com/media/Kim-KiSuk/Robotics-Simulation-Assignment-3/"
       "aed44525e71fdf266877a3d864a82f7df46f060f/pretrained_model/model.safetensors")


def verify(path):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != SHA256:
        raise SystemExit(f"제출 모델의 SHA-256이 일치하지 않습니다. {path}")


def weights():
    source = SUBMISSION / "model.safetensors"
    if not source.is_file():
        raise SystemExit(f"최종 가중치가 없습니다. 저장소를 다시 확인하세요. {source}")
    # A plain Git clone or a source ZIP can contain only the small Git LFS pointer.
    with source.open("rb") as f:
        pointer = f.readline(128).strip() == b"version https://git-lfs.github.com/spec/v1"
    if not pointer:
        verify(source)
        return source
    if f"oid sha256:{SHA256}" not in source.read_text().splitlines():
        raise SystemExit(f"제출 모델의 Git LFS 포인터가 일치하지 않습니다. {source}")
    cache = WORK / SHA256
    if not cache.exists():
        print("GitHub에서 최종 가중치(약 865 MiB)를 받습니다.", flush=True)
        try:
            with tempfile.TemporaryDirectory(dir=WORK) as temp:
                partial = Path(temp) / "download"
                with urlopen(URL, timeout=90) as response, partial.open("wb") as f:
                    shutil.copyfileobj(response, f, length=1024 * 1024)
                verify(partial)
                partial.replace(cache)
        except OSError as exc:
            raise SystemExit(f"가중치를 받지 못했습니다. 연결을 확인한 후 다시 실행하세요. {exc}") from exc
    else:
        verify(cache)
    return cache


def prepare_submission():
    import numpy as np
    from safetensors.numpy import save

    WORK.mkdir(exist_ok=True)
    model = WORK / "submission_model"
    source = weights()
    # Both processors in the original checkpoint use the same float32 statistics.
    values = json.loads((CONFIG / "normalization.json").read_text())
    stats = save({key: np.asarray(value, dtype=np.float32) for key, value in values.items()})
    model.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        staging = Path(temp)
        (staging / "model.safetensors").symlink_to(source)
        for name in ("config.json", "policy_preprocessor.json", "policy_postprocessor.json"):
            config = CONFIG / name
            shutil.copyfile(config, staging / name)
            for step in json.loads(config.read_text()).get("steps", []):
                if step.get("state_file"):
                    (staging / step["state_file"]).write_bytes(stats)
        for file in staging.iterdir():
            file.replace(model / file.name)
    return model
