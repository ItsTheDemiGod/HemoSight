"""Phase 10 Task 1 (PREREG A2-15): analyse the deterministic 10-seed cross-site CNN.

No training. Reads the runner outputs in data/interim/phase10_task1/units/ (and
detcheck/units/), scores them exactly as Phase 9A scored its 3 seeds
(`scripts/screening_reframe_metrics_phase9a.py::imaging_cross_site`: WHO adult
thresholds, operating point = highest specificity at sensitivity >= 0.90 chosen on the
TRAINING-site predictions, margin = CNN minus an age + sex ridge on sensitivity, paired
bootstrap), and applies the A2-15 verdict-change rule.

Writes data/interim/phase10_task1/analysis.json, then renders
reports/phase10_task1_reproducibility.md from that JSON.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hemosight.evaluation import screening as scr   # noqa: E402
from hemosight.io import paths                       # noqa: E402

ROOT = paths.INTERIM / "phase10_task1"
CROPS = paths.INTERIM / "phase6_5" / "eyes_defy_crops.npz"
P9A_JSON = paths.INTERIM / "phase9a" / "screening.json"
P9A_CSV = paths.INTERIM / "phase9a" / "cross_site_predictions.csv"
OUT_JSON = ROOT / "analysis.json"
REPORT = paths.ROOT / "reports" / "phase10_task1_reproducibility.md"
DIRS = {"italy_to_india": ("eyes_defy:Italy", "eyes_defy:India"),
        "india_to_italy": ("eyes_defy:India", "eyes_defy:Italy")}
SEEDS = range(10)
DET_TOL = 1e-5
OLD_SPREAD = 0.1674          # RESULTS LOG 2026-09-17, per-seed max |diff| vs Phase 6.5


def load_unit(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    assert d["status"] == "done" and not d["shuffled_labels"], path
    return d


def aligned(d: dict, part: str, order: np.ndarray) -> np.ndarray:
    s = pd.Series(d[part]["y_pred"], index=d[part]["subject_id"])
    return s.loc[order].to_numpy(float)


def score(truth_te, y_te, s_te, truth_tr, s_tr, bcall) -> dict:
    cut, reached = scr.choose_cut_for_sensitivity(s_tr, truth_tr)
    call = s_te < cut
    m = scr.screening_metrics(truth_te, call)
    return {"cut": float(cut), "train_reached_0.90": bool(reached), "call": call,
            "mae": float(np.mean(np.abs(s_te - y_te))), "bias": float(np.mean(s_te - y_te)),
            "auroc": scr.ranking_metrics(truth_te, s_te)["auroc"],
            "sensitivity": m["sensitivity"], "specificity": m["specificity"],
            "anaemic_flagged": m["tp"], "anaemic_total": m["tp"] + m["fn"],
            "nonanaemic_cleared": m["tn"], "nonanaemic_total": m["tn"] + m["fp"],
            "referral_rate": m["referral_rate"],
            "margin_sens_vs_demographics": m["sensitivity"]
            - scr.screening_metrics(truth_te, bcall)["sensitivity"]}


def summary(vals) -> dict:
    v = np.asarray(vals, float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "min": float(v.min()),
            "max": float(v.max())}


def analyse() -> dict:
    z = np.load(CROPS, allow_pickle=False)
    subj, site, y = z["subject"], z["site"], z["y"].astype(float)
    male, age = z["male"].astype(bool), z["age"].astype(float)
    p9a = json.loads(P9A_JSON.read_text(encoding="utf-8"))["imaging_cross_site"]["directions"]
    p9a_csv = pd.read_csv(P9A_CSV)
    res = {"pre_declaration": "docs/PREREG_PHASE10.md Amendment 2, A2-15",
           "seeds": list(SEEDS), "seed_values": [20260911 + s for s in SEEDS],
           "directions": {}}
    for tag, (train_site, test_site) in DIRS.items():
        tr, te = np.where(site == train_site)[0], np.where(site == test_site)[0]
        truth_tr = y[tr] < scr.who_threshold(male[tr], age[tr])
        truth_te = y[te] < scr.who_threshold(male[te], age[te])
        units = {s: load_unit(ROOT / "units" / "task1" / tag / f"seed{s:02d}.json") for s in SEEDS}
        hw = {json.dumps(u["hardware"], sort_keys=True) for u in units.values()}
        P_te = np.stack([aligned(units[s], "test", subj[te]) for s in SEEDS])
        P_tr = np.stack([aligned(units[s], "train", subj[tr]) for s in SEEDS])

        # Demographic comparator, exactly as Phase 9A: age + sex ridge on the train site.
        D = lambda idx: np.stack([age[idx], male[idx].astype(float)], 1)
        mdl = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                            RidgeCV(alphas=np.logspace(-3, 3, 25))).fit(D(tr), y[tr])
        b_te, b_tr = mdl.predict(D(te)), mdl.predict(D(tr))
        bcut, _ = scr.choose_cut_for_sensitivity(b_tr, truth_tr)
        bcall = b_te < bcut

        per_seed = [score(truth_te, y[te], P_te[i], truth_tr, P_tr[i], bcall) for i in range(len(SEEDS))]
        avg = score(truth_te, y[te], P_te.mean(0), truth_tr, P_tr.mean(0), bcall)
        sa = P_te.mean(0)
        ci = {
            "mae": scr.bootstrap_ci(truth_te, np.abs(sa - y[te]), lambda t, e: float(np.mean(e))),
            "auroc": scr.bootstrap_ci(truth_te, sa, lambda t, s: scr.ranking_metrics(t, s)["auroc"]),
            "sensitivity": scr.bootstrap_ci(truth_te, avg["call"],
                                            lambda t, c: scr.screening_metrics(t, c)["sensitivity"]),
            "specificity": scr.bootstrap_ci(truth_te, avg["call"],
                                            lambda t, c: scr.screening_metrics(t, c)["specificity"]),
        }
        d_sens = scr.paired_difference_ci(truth_te, avg["call"], bcall, "sensitivity")
        verdict_avg = scr.verdict(avg["sensitivity"], avg["specificity"], d_sens["diff"], d_sens["lo"])

        # A2-15 verdict-change rule: seed-mean vs the recorded Phase 9A value, per threshold.
        rec = p9a[tag]
        recorded = {"mae": rec["cnn"]["mae_g_dl"], "sensitivity": rec["cnn"]["sensitivity"],
                    "specificity": rec["cnn"]["specificity"],
                    "margin": rec["cnn_minus_demographics_sensitivity"]}
        seed_mean = {k: float(np.mean([p[m] for p in per_seed])) for k, m in
                     (("mae", "mae"), ("sensitivity", "sensitivity"),
                      ("specificity", "specificity"), ("margin", "margin_sens_vs_demographics"))}
        rules = []
        for name, key, thr in (("MAE band 1.0 g/dL", "mae", 1.0), ("MAE band 2.0 g/dL", "mae", 2.0),
                               ("sensitivity 0.90", "sensitivity", 0.90),
                               ("specificity floor 0.50", "specificity", 0.50),
                               ("margin 0.10", "margin", 0.10)):
            side = lambda v: "at/above" if v >= thr else "below"
            rules.append({"threshold": name, "recorded_9a": recorded[key], "seed_mean": seed_mean[key],
                          "recorded_side": side(recorded[key]), "seed_mean_side": side(seed_mean[key]),
                          "crosses": side(recorded[key]) != side(seed_mean[key])})

        # Seeds 0-2 (same seed values) also exist in cross_site_predictions.csv. NOTE: that
        # file was regenerated by the non-deterministic CNN on 2026-09-25 19:50; it is NOT
        # the 2026-09-17 run that screening.json (the recorded 9A values) was computed from.
        old = p9a_csv[(p9a_csv.direction == tag) & (p9a_csv.split == "test")].set_index("subject_id")
        old_mae = {s: float(np.mean(np.abs(old.loc[subj[te], f"y_pred_seed__{s}"].to_numpy(float) - y[te])))
                   for s in (0, 1, 2)}

        det = load_unit(ROOT / "detcheck" / "units" / "task1_detcheck" / tag / "seed00.json")
        det_diff = max(float(np.max(np.abs(aligned(det, part, subj[idx])
                                           - aligned(units[0], part, subj[idx]))))
                       for part, idx in (("test", te), ("train", tr)))

        maes = [p["mae"] for p in per_seed]
        strip = lambda d: {k: v for k, v in d.items() if k != "call"}
        res["directions"][tag] = {
            "n_test": int(len(te)), "n_train": int(len(tr)),
            "n_anaemic_test": int(truth_te.sum()), "n_nonanaemic_test": int((~truth_te).sum()),
            "hardware": [json.loads(h) for h in hw],
            "train_seconds_total": float(sum(u["train_seconds"] for u in units.values())),
            "seed_averaged": {**strip(avg), "ci95": {k: [v["lo"], v["hi"]] for k, v in ci.items()},
                              "margin_paired_ci95": [d_sens["lo"], d_sens["hi"]],
                              "screening_verdict": verdict_avg},
            "per_seed": [{"seed": s, **strip(p)} for s, p in zip(SEEDS, per_seed)],
            "across_seeds": {k: summary([p[k] for p in per_seed]) for k in
                             ("mae", "auroc", "sensitivity", "specificity",
                              "margin_sens_vs_demographics", "anaemic_flagged", "nonanaemic_cleared")},
            "demographics_age_sex": {"sensitivity": scr.screening_metrics(truth_te, bcall)["sensitivity"],
                                     "specificity": scr.screening_metrics(truth_te, bcall)["specificity"]},
            "recorded_9a": {**recorded, "auroc": rec["cnn"]["auroc"],
                            "anaemic_flagged": rec["cnn"]["tp"],
                            "nonanaemic_cleared": rec["cnn"]["tn"],
                            "mae_phase6_5": rec["cnn"]["mae_recorded"],
                            "verdict": rec["screening_verdict"]},
            "verdict_change_rule": rules,
            "any_verdict_change": any(r["crosses"] for r in rules),
            "seed_spread_mae_max_minus_min": float(max(maes) - min(maes)),
            "old_spread_2026_09_17": OLD_SPREAD,
            "csv_2026_09_25_regeneration_per_seed_mae_seeds_0_2": old_mae,
            "determinism_check_max_abs_diff": det_diff,
            "determinism_check_pass": det_diff <= DET_TOL,
        }
    paths.INTERIM.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def f(x, d=3):
    return f"{x:.{d}f}"


def render(res: dict) -> str:
    L = ["# Phase 10 Task 1: reproducibility of the cross-site image CNN",
         "",
         "*Generated by `scripts/task1_reproducibility_phase10.py` from "
         "`data/interim/phase10_task1/analysis.json`. Do not edit by hand.*",
         "",
         "**Pre-declared** in `docs/PREREG_PHASE10.md` Amendment 2, item A2-15 (`ec277db`); "
         "deviations D3, D9, D10 in `docs/DEVIATIONS_PHASE10.md` (`d15bc8b`). Design: Phase 9A "
         "cross-site ResNet-18 (train on every subject of one site, predict the other), seed "
         "values 20260911 + s for s = 0..9, 30 epochs, deterministic kernels, run through the "
         "resumable runner. Operating point: highest specificity at sensitivity >= 0.90, chosen "
         "on the **training-site** predictions only. Margin: CNN minus an age + sex ridge, on "
         "sensitivity, as Phase 9A computed it.",
         ""]
    for tag, r in res["directions"].items():
        a, s, rec = r["seed_averaged"], r["across_seeds"], r["recorded_9a"]
        L += [f"## {tag.replace('_', ' ')}  (test n = {r['n_test']}: "
              f"{r['n_anaemic_test']} anaemic, {r['n_nonanaemic_test']} not)", "",
              "**Counts first** (seed-averaged prediction; per-seed range in brackets):", "",
              f"- anaemic flagged: **{a['anaemic_flagged']} / {a['anaemic_total']}** "
              f"[per seed {int(s['anaemic_flagged']['min'])}–{int(s['anaemic_flagged']['max'])}]",
              f"- non-anaemic correctly cleared: **{a['nonanaemic_cleared']} / {a['nonanaemic_total']}** "
              f"[per seed {int(s['nonanaemic_cleared']['min'])}–{int(s['nonanaemic_cleared']['max'])}]",
              "",
              "| metric | seed mean | SD | min–max | seed-averaged prediction [95% CI, 2,000 subject bootstrap] | Phase 9A (2026-09-17) |",
              "| --- | --- | --- | --- | --- | --- |"]
        for k, lab in (("mae", "MAE g/dL"), ("auroc", "AUROC"), ("sensitivity", "sensitivity"),
                       ("specificity", "specificity")):
            lo, hi = a["ci95"][k]
            L.append(f"| {lab} | {f(s[k]['mean'])} | {f(s[k]['sd'])} | {f(s[k]['min'])}–{f(s[k]['max'])} "
                     f"| {f(a[k])} [{f(lo)}, {f(hi)}] | {f(rec[k])} |")
        m = s["margin_sens_vs_demographics"]
        L += [f"| sensitivity margin vs age + sex | {f(m['mean'])} | {f(m['sd'])} | {f(m['min'])}–{f(m['max'])} "
              f"| {f(a['margin_sens_vs_demographics'])} [{f(a['margin_paired_ci95'][0])}, "
              f"{f(a['margin_paired_ci95'][1])}] | {f(rec['margin'])} |", "",
              f"Phase 9A recorded {rec['anaemic_flagged']}/{r['n_anaemic_test']} anaemic flagged and "
              f"{rec['nonanaemic_cleared']}/{r['n_nonanaemic_test']} cleared, verdict **{rec['verdict']}**; "
              f"Phase 6.5 recorded MAE {f(rec['mae_phase6_5'])}. Seed-averaged verdict here: "
              f"**{a['screening_verdict']}**.", "",
              "**Verdict-change rule (A2-15)**: seed mean vs recorded Phase 9A value.", "",
              "| threshold | Phase 9A | seed mean | crosses to the other side? |", "| --- | --- | --- | --- |"]
        for v in r["verdict_change_rule"]:
            L.append(f"| {v['threshold']} | {f(v['recorded_9a'])} ({v['recorded_side']}) | "
                     f"{f(v['seed_mean'])} ({v['seed_mean_side']}) | **{'YES' if v['crosses'] else 'NO'}** |")
        old = r["csv_2026_09_25_regeneration_per_seed_mae_seeds_0_2"]
        L += ["", f"**Seed spread.** Max − min per-seed MAE: **{f(r['seed_spread_mae_max_minus_min'])} g/dL** "
              f"over 10 deterministic seeds, against the {OLD_SPREAD:.2f} g/dL run-to-run difference "
              f"recorded on 2026-09-17. Same seed values (0–2) in `cross_site_predictions.csv`, the "
              f"non-deterministic 2026-09-25 regeneration of the Phase 9A run: MAE "
              + ", ".join(f"{f(old[k])}" for k in sorted(old, key=int)) + "; here: "
              + ", ".join(f(p["mae"]) for p in r["per_seed"][:3]) + ".",
              f"**Determinism check.** Seed 0 re-run into a separate folder: max |difference| "
              f"**{r['determinism_check_max_abs_diff']:.3e} g/dL** "
              f"({'PASS' if r['determinism_check_pass'] else 'FAIL'} at {DET_TOL:g}).", ""]
    hw = next(iter(res["directions"].values()))["hardware"]
    L += ["## Provenance", "",
          f"Hardware/software recorded in every unit output: `{json.dumps(hw)}`. "
          "Training labels are real here (unlike Gates A/B). Outputs: "
          "`data/interim/phase10_task1/units/task1/` (gitignored).", ""]
    return "\n".join(L)


def main() -> int:
    res = analyse()
    REPORT.write_text(render(json.loads(OUT_JSON.read_text(encoding="utf-8"))), encoding="utf-8")
    for tag, r in res["directions"].items():
        a = r["seed_averaged"]
        print(f"{tag}: flagged {a['anaemic_flagged']}/{a['anaemic_total']}, cleared "
              f"{a['nonanaemic_cleared']}/{a['nonanaemic_total']}, any verdict change: "
              f"{r['any_verdict_change']}, determinism diff {r['determinism_check_max_abs_diff']:.2e}")
    print(f"wrote {OUT_JSON} and {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
