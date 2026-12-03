"""Job definitions for the batch runner.

task1          Phase 10 Task 1 (PREREG A2-15): the Phase 9A cross-site image CNN, seeds
               0-9 (seed value icnn.SEED + s, as Phase 9A used s = 0..2), both directions,
               deterministic. 20 units.
task1_detcheck A2-15 determinism check: seed 0, both directions, re-run into its own
               folder.
gateb_*        Gate B (exact resume), on labels replaced by a fixed permutation (seed
               12345): no real-label result exists, and the outputs are compared only
               with each other.

The design is `hemosight.baseline.image_cnn.cross_site` / `fit_one`: train on all of one
site's subjects, predict the other site and (in-sample) the training site; the
screening operating point is chosen later, on the training-site predictions only.
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

from hemosight.baseline import image_cnn as icnn
from hemosight.io import paths
from hemosight.runner import core

ROOT = paths.INTERIM / "phase10_task1"
CROPS = paths.INTERIM / "phase6_5" / "eyes_defy_crops.npz"
DIRECTIONS = {"italy_to_india": ("eyes_defy:Italy", "eyes_defy:India"),
              "india_to_italy": ("eyes_defy:India", "eyes_defy:Italy")}
LABEL_SHUFFLE_SEED = 12345

# Deviation D3: set from Gate A (docs/DEVIATIONS_PHASE10.md NOTES). True replaces the
# final AdaptiveAvgPool2d with an explicit spatial mean, identical for a 1x1 output.
SPATIAL_MEAN_POOL = False

TRAINING_CODE = [Path(core.__file__), Path(__file__), Path(icnn.__file__)]


class SpatialMean(nn.Module):
    def forward(self, x):
        return x.mean(dim=(2, 3), keepdim=True)


def build_model() -> nn.Module:
    m = icnn.build_model(pretrained=True)
    if SPATIAL_MEAN_POOL:
        m.avgpool = SpatialMean()
    return m


@dataclass
class Job:
    name: str
    root: Path
    units: list[str]
    shuffle_labels: bool = False
    require_clean_code: bool = True
    extra: dict = field(default_factory=dict)

    def config(self) -> dict:
        return {"design": "phase9a_cross_site_cnn", "arch": "resnet18_imagenet1k_v1",
                "spatial_mean_pool": SPATIAL_MEAN_POOL, "epochs": icnn.EPOCHS,
                "batch": icnn.BATCH, "img": icnn.IMG, "lr": 1e-4, "max_lr": 3e-4,
                "weight_decay": 1e-2, "loss": "smooth_l1", "amp": True,
                "augment": "icnn._augment: hflip p=0.5, crop-resize scale 0.8-1.0",
                "seed_base": icnn.SEED, "data_resident_on_gpu": True,
                "crops_sha256": _sha256(CROPS), "shuffle_labels": self.shuffle_labels,
                "label_shuffle_seed": LABEL_SHUFFLE_SEED if self.shuffle_labels else None,
                **self.extra}


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _units(prefix: str, seeds) -> list[str]:
    return [f"{prefix}/{d}/seed{s:02d}" for d in DIRECTIONS for s in seeds]


def get_job(name: str) -> Job:
    if name == "task1":
        return Job(name, ROOT, _units("task1", range(10)))
    if name == "task1_detcheck":
        return Job(name, ROOT / "detcheck", _units("task1_detcheck", [0]))
    if name in ("gateb_straight_a", "gateb_straight_b", "gateb_resume"):
        return Job(name, ROOT / "gates" / name, [f"{name}/italy_to_india/seed00"],
                   shuffle_labels=True, require_clean_code=False)
    raise KeyError(f"unknown job {name!r}")


def run_unit(job: Job, unit_id: str, dev: str, should_stop, max_epochs_this_session=None):
    """Train (or resume) one unit. Returns the output dict, or None if paused."""
    _, direction, seed_tag = unit_id.split("/")
    s = int(seed_tag.removeprefix("seed"))
    train_site, test_site = DIRECTIONS[direction]
    z = np.load(CROPS, allow_pickle=False)
    X, y, site, subject = z["X"], z["y"].astype(float), z["site"], z["subject"]
    if job.shuffle_labels:
        y = np.random.default_rng(LABEL_SHUFFLE_SEED).permutation(y)
    tr, te = np.where(site == train_site)[0], np.where(site == test_site)[0]
    mu, sd = float(y[tr].mean()), float(y[tr].std() + 1e-8)
    Xg = icnn._to_tensor(X[tr]).to(dev)
    yg = torch.from_numpy((y[tr] - mu) / sd).float().to(dev)
    t0 = time.time()
    model, status, train_s = core.train_resumable(
        build=build_model, X=Xg, y=yg, seed=icnn.SEED + s, epochs=icnn.EPOCHS,
        batch=icnn.BATCH, device=dev, ckpt=core.unit_ckpt_path(job.root, unit_id),
        augment=icnn._augment, should_stop=should_stop,
        max_epochs_this_session=max_epochs_this_session)
    del Xg, yg
    if status == "paused":
        icnn.free(dev)
        return None
    p_te = icnn._predict(model, X[te], dev) * sd + mu
    p_tr = icnn._predict(model, X[tr], dev) * sd + mu
    del model
    icnn.free(dev)
    return {"status": "done", "unit_id": unit_id, "job": job.name, "direction": direction,
            "train_site": train_site, "test_site": test_site, "seed": s,
            "seed_value": icnn.SEED + s, "train_mean_hb": mu, "train_sd_hb": sd,
            "shuffled_labels": job.shuffle_labels,
            "test": {"subject_id": subject[te].tolist(), "y_pred": p_te.tolist()},
            "train": {"subject_id": subject[tr].tolist(), "y_pred": p_tr.tolist()},
            "train_seconds": train_s, "finish_session_wall_s": time.time() - t0,
            "hardware": core.hardware(),
            "finished": time.strftime("%Y-%m-%d %H:%M:%S")}
