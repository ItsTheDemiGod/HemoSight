"""Gates A and B before any Phase 10 training (deviations D3 and D10).

    python scripts/runner_gates_phase10.py gate-a
    python scripts/runner_gates_phase10.py gate-b-compare

Gate A: one deterministic-mode training step of the Phase 9A ResNet-18 (exactly
`icnn.build_model`, AdaptiveAvgPool2d intact), on real crops with labels replaced by a
fixed permutation (seed 12345). Reports only whether a nondeterministic-op error was
raised. No metric, prediction or loss value is printed or saved.

Gate B: compares the outputs of the three gateb_* runner jobs (shuffled labels). Prints
only maximum absolute prediction differences between runs, in g/dL; nothing is compared
with a true label.
"""
from __future__ import annotations

import hemosight.runner  # noqa: F401  (CUBLAS_WORKSPACE_CONFIG before CUDA init)

import json
import sys

import numpy as np
import torch
import torch.nn as nn

from hemosight.baseline import image_cnn as icnn
from hemosight.runner import core, jobs

TOL = 1e-5


def gate_a() -> int:
    core.set_determinism(icnn.SEED)
    z = np.load(jobs.CROPS, allow_pickle=False)
    tr = np.where(z["site"] == "eyes_defy:Italy")[0][: icnn.BATCH]
    y = np.random.default_rng(jobs.LABEL_SHUFFLE_SEED).permutation(z["y"])[tr]
    gen = torch.Generator().manual_seed(icnn.SEED)
    model = icnn.build_model(pretrained=True).cuda().train()
    opt = torch.optim.AdamW(model.parameters(), lr=1e-4, weight_decay=1e-2)
    xb = icnn._augment(icnn._to_tensor(z["X"][tr]).cuda(), gen)
    yb = torch.from_numpy((y - y.mean()) / (y.std() + 1e-8)).float().cuda()
    try:
        with torch.autocast("cuda"):
            loss = nn.SmoothL1Loss()(model(xb).squeeze(1).float(), yb)
        loss.backward()
        opt.step()
        torch.cuda.synchronize()
    except RuntimeError as e:
        print(f"GATE A: nondeterministic-op error RAISED -> D3 triggered: yes\n  {e}")
        return 0
    print("GATE A: no error in deterministic mode -> D3 triggered: no")
    return 0


def _preds(job: str) -> np.ndarray:
    j = jobs.get_job(job)
    d = json.loads(core.unit_output_path(j.root, j.units[0]).read_text(encoding="utf-8"))
    assert d["shuffled_labels"] is True
    return np.array(d["test"]["y_pred"] + d["train"]["y_pred"])


def gate_b_compare() -> int:
    a, b, r = _preds("gateb_straight_a"), _preds("gateb_straight_b"), _preds("gateb_resume")
    resume = float(np.max(np.abs(a - r)))
    determ = float(np.max(np.abs(a - b)))
    ok = resume <= TOL and determ <= TOL
    print(f"GATE B: resume (12 + 18 epochs) vs straight 30: max |diff| = {resume:.3e} g/dL")
    print(f"GATE B: straight run twice:                    max |diff| = {determ:.3e} g/dL")
    print(f"GATE B: {'PASS' if ok else 'FAIL'} (tolerance {TOL:g} g/dL)")
    core.atomic_write_json(jobs.ROOT / "gates" / "gate_b.json",
                           {"resume_max_abs_diff": resume, "determinism_max_abs_diff": determ,
                            "tolerance": TOL, "pass": ok})
    return 0 if ok else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit({"gate-a": gate_a, "gate-b-compare": gate_b_compare}[cmd]())
