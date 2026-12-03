"""Atomic I/O, determinism, job manifests, and the exact-resume training loop.

The training loop is `fit_one` from `hemosight.baseline.image_cnn` (AdamW 1e-4, weight
decay 1e-2, OneCycle to 3e-4, SmoothL1, AMP on CUDA, a CPU generator driving data order
and augmentation), with one addition: a checkpoint after every epoch that holds every
piece of state the next epoch reads. Resuming from it continues bit for bit
(`tests/test_runner.py`, Gate B).
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Callable

import numpy as np
import torch
import torch.nn as nn

from hemosight.io import paths


# ---------------------------------------------------------------- atomic I/O
def _atomic_write(path: Path, write: Callable[[object], None]) -> None:
    """Write to a temp file in the same directory, fsync, then rename over the target.
    A crash leaves either the old file or the new one, never a partial one."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            write(f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def atomic_write_json(path: Path, obj) -> None:
    data = json.dumps(obj, indent=1, sort_keys=True).encode("utf-8")
    _atomic_write(path, lambda f: f.write(data))


def atomic_torch_save(path: Path, obj) -> None:
    _atomic_write(path, lambda f: torch.save(obj, f))


# ---------------------------------------------------------------- determinism
def set_determinism(seed: int) -> None:
    """Seeds and deterministic kernels. CUBLAS_WORKSPACE_CONFIG must already be set
    (this package sets it at import, before CUDA initialises)."""
    assert os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8", \
        "import hemosight.runner before torch initialises CUDA"
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def hardware() -> dict:
    out = {"torch": torch.__version__, "cuda": torch.version.cuda,
           "cudnn": torch.backends.cudnn.version(),
           "deterministic": torch.are_deterministic_algorithms_enabled()}
    if torch.cuda.is_available():
        out["gpu"] = torch.cuda.get_device_name(0)
        try:
            out["driver"] = subprocess.run(
                ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
                capture_output=True, text=True, check=True).stdout.strip()
        except Exception as e:  # informational only
            out["driver"] = f"unavailable ({e.__class__.__name__})"
    return out


# ---------------------------------------------------------------- manifests
def config_hash(config: dict) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()


def code_identity(files: list[Path]) -> dict:
    """The last commit touching the training code, whether it has uncommitted edits, and
    a content hash (which catches edits even when the commit does not move)."""
    rel = [str(Path(f).resolve().relative_to(paths.ROOT)) for f in files]
    git = lambda *a: subprocess.run(["git", *a], cwd=paths.ROOT, capture_output=True,
                                     text=True, check=True).stdout.strip()
    sha = hashlib.sha256()
    for f in sorted(rel):
        sha.update(f.encode() + b"\0" + (paths.ROOT / f).read_bytes().replace(b"\r\n", b"\n"))
    return {"code_commit": git("log", "-1", "--format=%H", "--", *rel),
            "code_dirty": bool(git("status", "--porcelain", "--", *rel)),
            "code_sha256": sha.hexdigest(), "code_files": sorted(rel)}


class ManifestMismatch(RuntimeError):
    pass


def open_manifest(path: Path, job: str, units: list[str], config: dict,
                  code: dict) -> dict:
    """Write the manifest at job start; on resume, refuse if anything that defines the
    results changed, so outputs from two code or config versions are never mixed."""
    want = {"job": job, "units": list(units), "config": config,
            "config_hash": config_hash(config), "code_commit": code["code_commit"],
            "code_sha256": code["code_sha256"], "code_files": code["code_files"]}
    if Path(path).exists():
        have = json.loads(Path(path).read_text(encoding="utf-8"))
        for k in ("job", "units", "config_hash", "code_commit", "code_sha256"):
            if have.get(k) != want[k]:
                raise ManifestMismatch(
                    f"{path}: '{k}' changed since this job started "
                    f"({have.get(k)!r} -> {want[k]!r}). Refusing to resume; start a new "
                    f"job directory instead of mixing versions.")
        return have
    want["created"] = time.strftime("%Y-%m-%d %H:%M:%S")
    atomic_write_json(path, want)
    return want


def unit_output_path(root: Path, unit_id: str) -> Path:
    return Path(root) / "units" / f"{unit_id}.json"


def unit_ckpt_path(root: Path, unit_id: str) -> Path:
    return Path(root) / "ckpt" / f"{unit_id}.pt"


def is_done(root: Path, unit_id: str) -> bool:
    p = unit_output_path(root, unit_id)
    if not p.exists():
        return False
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return False
    return d.get("status") == "done" and d.get("unit_id") == unit_id


def pending(root: Path, units: list[str]) -> list[str]:
    return [u for u in units if not is_done(root, u)]


# ---------------------------------------------------------------- training
def _rng_state(gen: torch.Generator) -> dict:
    return {"python": random.getstate(), "numpy": np.random.get_state(),
            "torch_cpu": torch.get_rng_state(),
            "torch_cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else None,
            "gen": gen.get_state()}


def _set_rng_state(s: dict, gen: torch.Generator) -> None:
    random.setstate(s["python"])
    np.random.set_state(s["numpy"])
    torch.set_rng_state(s["torch_cpu"])
    if s["torch_cuda"] is not None:
        torch.cuda.set_rng_state_all(s["torch_cuda"])
    gen.set_state(s["gen"])


def train_resumable(*, build: Callable[[], nn.Module], X: torch.Tensor, y: torch.Tensor,
                    seed: int, epochs: int, batch: int, device: str,
                    ckpt: Path | None = None,
                    augment: Callable[[torch.Tensor, torch.Generator], torch.Tensor] | None = None,
                    should_stop: Callable[[], bool] = lambda: False,
                    max_epochs_this_session: int | None = None,
                    lr: float = 1e-4, max_lr: float = 3e-4, weight_decay: float = 1e-2):
    """`fit_one`, resumable. X and y (standardised) already live on `device`.

    Returns (model, "done", train_seconds) or (None, "paused", train_seconds). A pause
    only ever happens at an epoch boundary, right after a checkpoint is written.
    """
    cuda = device.startswith("cuda")
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    model = build().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    steps = epochs * max(1, (len(X) + batch - 1) // batch)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=max_lr, total_steps=steps)
    scaler = torch.amp.GradScaler("cuda", enabled=cuda)
    lossf = nn.SmoothL1Loss()
    start, spent = 0, 0.0
    if ckpt is not None and Path(ckpt).exists():
        # CPU: RNG states must stay CPU ByteTensors; load_state_dict moves the rest
        c = torch.load(ckpt, map_location="cpu", weights_only=False)
        model.load_state_dict(c["model"])
        opt.load_state_dict(c["opt"])
        sched.load_state_dict(c["sched"])
        scaler.load_state_dict(c["scaler"])
        _set_rng_state(c["rng"], gen)
        start, spent = int(c["epoch"]), float(c["train_seconds"])
    this_session = 0
    for ep in range(start, epochs):
        t0 = time.perf_counter()
        model.train()
        perm = torch.randperm(len(X), generator=gen)
        for s in range(0, len(perm), batch):
            idx = perm[s:s + batch].to(X.device)
            xb = augment(X[idx], gen) if augment is not None else X[idx]
            opt.zero_grad(set_to_none=True)
            with torch.autocast("cuda", enabled=cuda):
                loss = lossf(model(xb).squeeze(1).float(), y[idx])
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            sched.step()
        if cuda:
            torch.cuda.synchronize()
        spent += time.perf_counter() - t0
        this_session += 1
        if ckpt is not None:
            atomic_torch_save(ckpt, {"epoch": ep + 1, "train_seconds": spent,
                                     "model": model.state_dict(), "opt": opt.state_dict(),
                                     "sched": sched.state_dict(), "scaler": scaler.state_dict(),
                                     "rng": _rng_state(gen), "last_epoch_order": perm})
        last = ep + 1 == epochs
        capped = max_epochs_this_session is not None and this_session >= max_epochs_this_session
        if not last and ckpt is not None and (capped or should_stop()):
            del model, opt, sched, scaler
            return None, "paused", spent
    return model, "done", spent
