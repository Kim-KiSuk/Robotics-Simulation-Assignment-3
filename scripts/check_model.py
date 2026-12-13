"""Load an offline copy on CPU and run one 16-dimensional action query."""
import os
from pathlib import Path
import sys
import torch
import lerobot
from lerobot.policies.smolvla.modeling_smolvla import SmolVLAPolicy
from lerobot.policies.factory import make_pre_post_processors

assert Path(lerobot.__file__).resolve().is_relative_to(Path(os.environ["RBY1_LEROBOT_ROOT"]).resolve())
model = sys.argv[1]
policy = SmolVLAPolicy.from_pretrained(model, cli_overrides=["--device=cpu"]).cpu().eval()
cfg = policy.config
assert cfg.tune_full_vision_encoder and cfg.action_tcp_loss
assert cfg.chunk_size == cfg.n_action_steps == 50
pre, post = make_pre_post_processors(cfg, pretrained_path=model,
                                     preprocessor_overrides={"device_processor":{"device":"cpu"}})
batch = {"observation.state":torch.zeros(1,16), "task":["Place the ketchup bottle in the basket."]}
for camera in ("front","left","right"):
    batch["observation.images."+camera] = torch.zeros(1,3,256,256)
with torch.inference_mode():
    action = post(policy.select_action(pre(batch)))
assert action.numel() == 16 and torch.isfinite(action).all()
print("Offline CPU inference OK", tuple(action.shape))
