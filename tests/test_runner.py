"""The resumable batch runner (deviation D10): atomic writes, manifest refusal,
skip-done, and bit-exact resumption on a tiny CPU model."""
from __future__ import annotations

import hemosight.runner  # noqa: F401

import json
import os
import random

import numpy as np
import pytest
import torch
import torch.nn as nn

from hemosight.runner import core


def test_atomic_write_leaves_old_file_on_failure(tmp_path, monkeypatch):
    p = tmp_path / "a" / "out.json"
    core.atomic_write_json(p, {"v": 1})
    assert json.loads(p.read_text()) == {"v": 1}

    def boom(*_):
        raise OSError("simulated crash during rename")
    monkeypatch.setattr(os, "replace", boom)
    with pytest.raises(OSError):
        core.atomic_write_json(p, {"v": 2})
    assert json.loads(p.read_text()) == {"v": 1}          # old content intact
    assert [f.name for f in p.parent.iterdir()] == ["out.json"]   # no temp left behind


def test_manifest_refuses_changed_config_or_code(tmp_path):
    m = tmp_path / "manifest.json"
    code = {"code_commit": "abc", "code_sha256": "111", "code_files": ["x.py"]}
    core.open_manifest(m, "job", ["u1", "u2"], {"epochs": 30}, code)
    core.open_manifest(m, "job", ["u1", "u2"], {"epochs": 30}, code)   # same: resumes
    with pytest.raises(core.ManifestMismatch):
        core.open_manifest(m, "job", ["u1", "u2"], {"epochs": 15}, code)
    with pytest.raises(core.ManifestMismatch):
        core.open_manifest(m, "job", ["u1", "u2"], {"epochs": 30}, {**code, "code_commit": "def"})
    with pytest.raises(core.ManifestMismatch):
        core.open_manifest(m, "job", ["u1", "u2"], {"epochs": 30}, {**code, "code_sha256": "222"})


def test_done_units_are_skipped_and_broken_outputs_are_not_done(tmp_path):
    units = ["j/a/seed00", "j/a/seed01", "j/b/seed00"]
    core.atomic_write_json(core.unit_output_path(tmp_path, units[0]),
                           {"status": "done", "unit_id": units[0]})
    p = core.unit_output_path(tmp_path, units[1])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{truncated")                              # a corrupt output is not DONE
    assert core.pending(tmp_path, units) == units[1:]


def _tiny_fit(tmp_path, ckpt, max_epochs=None):
    torch.manual_seed(0)
    X = torch.randn(40, 6)
    y = torch.randn(40)
    build = lambda: nn.Sequential(nn.Linear(6, 16), nn.ReLU(), nn.Dropout(0.3), nn.Linear(16, 1))
    noisy = lambda x, gen: x + 0.1 * torch.randn(x.shape, generator=gen)   # uses the generator
    return core.train_resumable(build=build, X=X, y=y, seed=7, epochs=8, batch=6,
                                device="cpu", ckpt=ckpt, augment=noisy,
                                max_epochs_this_session=max_epochs)


def test_interrupted_and_resumed_run_equals_uninterrupted_bit_for_bit(tmp_path):
    prev = torch.are_deterministic_algorithms_enabled()
    core.set_determinism(0)
    try:
        ref, status, _ = _tiny_fit(tmp_path, tmp_path / "ref.pt")
        assert status == "done"
        ck = tmp_path / "res.pt"
        m, status, _ = _tiny_fit(tmp_path, ck, max_epochs=3)
        assert status == "paused" and m is None and ck.exists()
        # a "new process": every global RNG scrambled before resuming
        random.seed(999); np.random.seed(999); torch.manual_seed(999)
        m, status, _ = _tiny_fit(tmp_path, ck, max_epochs=2)       # epochs 4-5
        assert status == "paused"
        m, status, _ = _tiny_fit(tmp_path, ck)                     # epochs 6-8
        assert status == "done"
        for a, b in zip(ref.state_dict().values(), m.state_dict().values()):
            assert torch.equal(a, b)
        assert torch.load(ck, weights_only=False)["epoch"] == 8
    finally:
        torch.use_deterministic_algorithms(prev)
