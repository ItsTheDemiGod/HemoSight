"""GPU timing benchmark for Phase 10 compute planning. TIMING ONLY: produces no result.

Why it exists: docs/PREREG_PHASE10.md Amendment 2 carries a non-binding compute estimate
for 10A, which needs measured seconds per fit on this machine rather than guesses.

What it does, and what it deliberately does not do:
  - loads the cached Eyes-Defy palpebral crops read-only, the same cache
    `scripts/image_cnn_baseline_phase6_5.py` builds, and preprocesses them with
    `hemosight.baseline.image_cnn` (`_to_tensor`, `_augment`, `IMG`, `BATCH`, the AdamW +
    OneCycle settings of `fit_one`);
  - REPLACES THE LABELS with a fixed random permutation (seed 12345), so no real-label
    model is ever trained here;
  - times 3 fits each of ResNet-18 and EfficientNet-B0 (30 epochs, one outer training
    fold of the Phase 6.5 folds, the whole training set resident on the GPU, mixed
    precision), and one DINOv2 ViT-B/14 embedding pass over all images;
  - writes ONLY timings, peak VRAM and the software/hardware versions to
    logs/benchmark_gpu_timing_phase10.json. No prediction, loss value or metric is
    printed or saved: the loss exists only to drive backward().

Run:  .venv\\Scripts\\python.exe scripts\\benchmark_gpu_timing_phase10.py
"""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import KFold
from torchvision.models import EfficientNet_B0_Weights, efficientnet_b0

from hemosight.baseline import image_cnn as icnn

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "interim" / "phase6_5" / "eyes_defy_crops.npz"
OUT = ROOT / "logs" / "benchmark_gpu_timing_phase10.json"
LABEL_SHUFFLE_SEED = 12345
N_FITS, EPOCHS = 3, 30


def build(name: str) -> nn.Module:
    if name == "resnet18":
        return icnn.build_model(pretrained=True)
    m = efficientnet_b0(weights=EfficientNet_B0_Weights.IMAGENET1K_V1)
    m.classifier[1] = nn.Linear(m.classifier[1].in_features, 1)
    return m


def timed_fit(name: str, Xg: torch.Tensor, yg: torch.Tensor, seed: int) -> float:
    """fit_one's optimiser, schedule, loss and augmentation, with the data already on the
    GPU. Returns wall seconds only."""
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    model = build(name).cuda()
    opt = torch.optim.AdamW(model.parameters(), lr=1e-4, weight_decay=1e-2)
    steps = EPOCHS * ((len(Xg) + icnn.BATCH - 1) // icnn.BATCH)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=3e-4, total_steps=steps)
    lossf = nn.SmoothL1Loss()
    scaler = torch.amp.GradScaler("cuda")
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(EPOCHS):
        model.train()
        perm = torch.randperm(len(Xg), generator=gen)
        for s in range(0, len(perm), icnn.BATCH):
            idx = perm[s:s + icnn.BATCH].cuda()
            xb = icnn._augment(Xg[idx], gen)
            opt.zero_grad(set_to_none=True)
            with torch.autocast("cuda"):
                loss = lossf(model(xb).squeeze(1).float(), yg[idx])
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            sched.step()
    torch.cuda.synchronize()
    dt = time.perf_counter() - t0
    del model, opt, sched, scaler, loss
    icnn.free("cuda")
    return dt


def driver_version() -> str:
    try:
        return subprocess.run(["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception as e:  # informational only
        return f"unavailable ({e.__class__.__name__})"


def main() -> int:
    assert torch.cuda.is_available(), "run scripts/check_gpu.py first"
    z = np.load(CACHE, allow_pickle=True)
    X, y = z["X"], z["y"]
    # Labels replaced by a fixed permutation: nothing trained here is a real-label model.
    y_shuffled = np.random.default_rng(LABEL_SHUFFLE_SEED).permutation(y)
    tr, _ = next(KFold(icnn.N_SPLITS, shuffle=True, random_state=icnn.SEED).split(X))
    mu, sd = y_shuffled[tr].mean(), y_shuffled[tr].std() + 1e-8
    Xg = icnn._to_tensor(X[tr]).cuda()
    yg = torch.from_numpy((y_shuffled[tr] - mu) / sd).float().cuda()

    rec = {"purpose": "timing only; labels shuffled (seed 12345); no prediction, loss or metric recorded",
           "gpu": torch.cuda.get_device_name(0), "driver": driver_version(),
           "cuda": torch.version.cuda, "torch": torch.__version__,
           "cudnn": torch.backends.cudnn.version(),
           "n_train_images": int(len(tr)), "n_all_images": int(len(X)), "img_px": icnn.IMG,
           "batch": icnn.BATCH, "epochs": EPOCHS, "mixed_precision": True,
           "data_resident_on_gpu": True, "fits": {}}
    for name in ("resnet18", "efficientnet_b0"):
        torch.cuda.reset_peak_memory_stats()
        secs = [timed_fit(name, Xg, yg, seed=s) for s in range(N_FITS)]
        rec["fits"][name] = {"seconds_per_fit": [round(s, 2) for s in secs],
                             "seconds_per_epoch_mean": round(float(np.mean(secs)) / EPOCHS, 3),
                             "peak_vram_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1)}
        print(f"{name}: s/fit {rec['fits'][name]['seconds_per_fit']}, "
              f"peak VRAM {rec['fits'][name]['peak_vram_mib']} MiB")
    del Xg, yg
    icnn.free("cuda")

    # DINOv2 ViT-B/14 embedding pass over every image (label-free by construction).
    torch.cuda.reset_peak_memory_stats()
    t0 = time.perf_counter()
    dino = torch.hub.load("facebookresearch/dinov2", "dinov2_vitb14").cuda().eval()
    load_s = time.perf_counter() - t0
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    with torch.no_grad(), torch.autocast("cuda"):
        for s in range(0, len(X), 64):
            dino(icnn._to_tensor(X[s:s + 64]).cuda())
    torch.cuda.synchronize()
    rec["dinov2_vitb14"] = {"seconds_model_load_incl_download": round(load_s, 2),
                            "seconds_embedding_pass_all_images": round(time.perf_counter() - t0, 2),
                            "peak_vram_mib": round(torch.cuda.max_memory_allocated() / 2**20, 1)}
    print(f"dinov2_vitb14: pass {rec['dinov2_vitb14']['seconds_embedding_pass_all_images']} s, "
          f"peak VRAM {rec['dinov2_vitb14']['peak_vram_mib']} MiB")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print(f"timings written to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
