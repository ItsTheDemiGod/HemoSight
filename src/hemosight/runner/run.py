"""Session runner: run a job's pending units inside a time budget, resumably.

    python -m hemosight.runner.run --job task1 --time-budget-min 10 --cooldown-sec 30

A unit with a valid output is skipped. A new unit is not started unless the measured
mean unit time fits in the remaining budget; a running unit that overruns stops cleanly
at the next epoch boundary, after its checkpoint. Ctrl+C finishes the current epoch,
checkpoints, and exits. Re-running the same command continues where it stopped.
"""
from __future__ import annotations

import hemosight.runner  # noqa: F401  (sets CUBLAS_WORKSPACE_CONFIG before CUDA init)

import argparse
import json
import signal
import sys
import time

import torch

from hemosight.runner import core, jobs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--time-budget-min", type=float, required=True)
    ap.add_argument("--max-units", type=int, default=None)
    ap.add_argument("--cooldown-sec", type=float, default=0.0)
    ap.add_argument("--max-epochs-this-session", type=int, default=None,
                    help="test hook: pause a unit after this many epochs (Gate B)")
    a = ap.parse_args(argv)

    t_start = time.time()
    budget = a.time_budget_min * 60
    job = jobs.get_job(a.job)
    code = core.code_identity(jobs.TRAINING_CODE)
    if job.require_clean_code and code["code_dirty"]:
        print(f"refusing: training code has uncommitted changes {code['code_files']}",
              file=sys.stderr)
        return 2
    core.open_manifest(job.root / f"manifest_{job.name}.json", job.name, job.units,
                       job.config(), code)
    core.set_determinism(0)
    dev = "cuda" if torch.cuda.is_available() else "cpu"

    stop = {"sigint": False}
    signal.signal(signal.SIGINT, lambda *_: (stop.update(sigint=True),
                                             print("\nCtrl+C: stopping after this epoch")))
    elapsed = lambda: time.time() - t_start
    should_stop = lambda: stop["sigint"] or elapsed() > budget

    def unit_times():
        out = []
        for u in job.units:
            if core.is_done(job.root, u):
                d = json.loads(core.unit_output_path(job.root, u).read_text(encoding="utf-8"))
                out.append(d["train_seconds"])
        return out

    started = 0
    while True:
        todo = core.pending(job.root, job.units)
        times = unit_times()
        mean_s = sum(times) / len(times) if times else None
        n_done = len(job.units) - len(todo)
        eta = f", ETA {len(todo) * mean_s / 60:.1f} min of training" if mean_s else ""
        print(f"[{a.job}] {n_done}/{len(job.units)} units done{eta}", flush=True)
        if not todo:
            return 0
        if stop["sigint"] or (a.max_units is not None and started >= a.max_units):
            return 0
        unit = todo[0]
        ck = core.unit_ckpt_path(job.root, unit)
        if mean_s is not None:
            frac = 1.0
            if ck.exists():
                frac = 1 - torch.load(ck, map_location="cpu", weights_only=False)["epoch"] / jobs.icnn.EPOCHS
            if budget - elapsed() < frac * mean_s:
                print(f"[{a.job}] budget left {budget - elapsed():.0f}s < est. "
                      f"{frac * mean_s:.0f}s for {unit}: stopping before it")
                return 0
        elif elapsed() > budget:
            return 0
        print(f"[{a.job}] {'resuming' if ck.exists() else 'starting'} {unit}", flush=True)
        out = jobs.run_unit(job, unit, dev, should_stop, a.max_epochs_this_session)
        started += 1
        if out is None:
            print(f"[{a.job}] paused {unit} at an epoch boundary (checkpointed)")
            return 0
        core.atomic_write_json(core.unit_output_path(job.root, unit), out)
        ck.unlink(missing_ok=True)   # only after the output is safely written
        print(f"[{a.job}] done {unit} ({out['train_seconds']:.1f}s training)", flush=True)
        if a.cooldown_sec and core.pending(job.root, job.units) and not should_stop():
            time.sleep(a.cooldown_sec)


if __name__ == "__main__":
    raise SystemExit(main())
