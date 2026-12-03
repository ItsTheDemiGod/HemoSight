# Phase 10 deviations register

Pre-declared deviations. Thresholds in PREREG_PHASE10.md are unchanged. Each entry is
committed before any script it affects runs. Format: ID | Affects | Gap found (source) |
Handling | Effect on claim survival (EASIER/HARDER/NEUTRAL) | Declared (date, commit).

**Why this file exists.** Amendment 2 (`ec277db`) is the final amendment. Its
last-amendment rule says any later problem is reported as a dated DEVIATION in the
affected sub-phase's results. The owner decided (2026-12-03) to go further: deviations
are written here and committed **before** the scripts they affect run, so each one is
itself pre-declared.

**Append-only.** Entries are never edited or deleted. Notes on what happened when a
deviation was applied (for example, whether D3 was triggered) are added in the NOTES
section at the end, dated.

**Source of every gap below.** The independent review reported with Amendment 2
(`ec277db`, 2026-12-03 session report). "Declared" = the commit that adds this file;
its hash is recorded in the DECISION LOG entry of the same date.

---

**D1**
- **Affects:** 10A, paper wording.
- **Gap:** A2-1's NOT USEFUL test uses an unadjusted (marginal) 95% upper bound for each
  family × variant comparison. "Adds little" claims that *no* comparison is useful, and
  marginal bounds make that easier to reach than a simultaneous statement warrants.
- **Handling:** "Adds little" may be stated only if EVERY family × variant comparison is
  NOT USEFUL using the simultaneous Bonferroni upper bound (level 1 − 0.05/m per arm,
  where m is the number of comparisons in that arm), not the marginal bound.
- **Effect:** **HARDER.** Simultaneous upper bounds are wider, so NOT USEFUL is harder to
  reach for every comparison.
- **Declared:** 2026-12-03, this file's first commit.

**D2**
- **Affects:** 10A triggered permutation tests.
- **Gap:** A2-9's triggered test (5 outer folds, 15 epochs) tests a weaker procedure than
  the one whose interval triggered it. That lowers the power to reach significance,
  which favours the claim.
- **Handling:** use the FULL procedure: 10 outer folds, 30 epochs, the selected inner-CV
  configuration, 400 permutations. The observed statistic is recomputed with the
  identical procedure, so A2-9's consistency is kept. This supersedes the
  5-fold / 15-epoch procedure in A2-9.
- **Effect:** **HARDER.** The permutation test now has the power of the real procedure.
- **Declared:** 2026-12-03, this file's first commit.

**D3**
- **Affects:** all fine-tuned CNNs.
- **Gap:** `torch.use_deterministic_algorithms(True)`, required by A2-15, may fail on the
  backward pass of `AdaptiveAvgPool2d`.
- **Handling:** replace the final adaptive average pool with an explicit spatial mean
  (`x.mean(dim=(2,3), keepdim=True)`). For a 1×1 output this is mathematically
  identical, and it is deterministic. **Applied only if the error actually occurs;**
  whether it did is recorded in NOTES.
- **Effect:** **NEUTRAL.** Same function; only the backward kernel differs.
- **Declared:** 2026-12-03, this file's first commit.

**D4**
- **Affects:** 10B, PPG probability conversion.
- **Gap:** the saved PPG files hold only outer out-of-fold predictions. The inner OOF
  predictions that Amendment 1 item 8 requires cannot be created without retraining,
  which A2-2 forbids.
- **Handling:** cross-fit on the saved outer OOF predictions. For each outer fold k, fit
  the item-8 logistic conversion on the other 9 folds' OOF predictions and apply it to
  fold k. Disclosed in the 10B report.
- **Effect:** **NEUTRAL.** The conversion still never sees fold k's labels.
- **Declared:** 2026-12-03, this file's first commit.

**D5**
- **Affects:** 10B, PPG model identity.
- **Gap:** "the PPG deep model" is undefined. The saved `y_pred` is the 10-seed average
  of a model picked as best of six on the same data.
- **Handling:** report all six Phase 4.5 candidates
  (`y_pred__{cnn1d,gru,speccnn}_{four,660}`) separately. The headline PPG deep model is
  the existing selected 10-seed-average `y_pred`, explicitly noted as selected on the
  same data.
- **Effect:** **HARDER.** The selected model is optimistic for the model, and therefore
  conservative for the claim.
- **Declared:** 2026-12-03, this file's first commit.

**D6**
- **Affects:** 10A / 10B wording.
- **Gap:** A2-1's definition of USEFUL leaves out Amendment 1 item 5's MAE < 1.0 g/dL,
  and does not say how it combines with the BH gate.
- **Handling:** two separately named results, never merged:
  - **"adds value over demographics"**: the A2-1 margin test (Δ = 0.25 g/dL) plus the BH
    gate for USEFUL;
  - **"clinically viable"**: MAE < 1.0 g/dL.

  The title claim uses only the first.
- **Effect:** **NEUTRAL.** It separates two questions without changing either threshold.
- **Declared:** 2026-12-03, this file's first commit.

**D7**
- **Affects:** 10C and 10E.
- **Gap:** A2-6 has an undefined case. If median sensitivity is below 0.85, the second
  NOT USEFUL clause cannot apply.
- **Handling:** apply the three-outcome rule to sensitivity:
  - 97.5th percentile of evaluation sensitivity < 0.85 → **NOT USEFUL** (the operating
    point is not deliverable);
  - median sensitivity < 0.85 but 97.5th percentile ≥ 0.85 → **INCONCLUSIVE**.

  Counts are always reported (e.g. 9/13).
- **Effect:** **NEUTRAL.** It fills an undefined case symmetrically.
- **Declared:** 2026-12-03, this file's first commit.

**D8**
- **Affects:** 10A and 10E.
- **Gap:** 10A did not declare how many seeds the outer refits use, and 10E's model
  trained on both sites had no declared hyperparameters.
- **Handling:** 10A outer refits use 3 seeds, as Phase 6.5 did. 10E's model trained on
  both Eyes-Defy sites uses exactly the Task 1 / Phase 9A configuration (same
  architecture, epochs, learning rate, batch size and augmentation), fixed now.
- **Effect:** **NEUTRAL.** Both choices are fixed before any result exists.
- **Declared:** 2026-12-03, this file's first commit.

**D9**
- **Affects:** implementation, all CNN training.
- **Gap:** Phase 9A copied each batch from the CPU. That is slow, and the per-batch
  copies run outside the deterministic GPU path.
- **Handling:** training data is held resident on the GPU as one tensor, with geometric
  augmentation applied on the GPU from a seeded generator, instead of per-batch CPU
  copies. Same augmentation types and ranges as Phase 9A; the random draws differ from
  9A. Disclosed.
- **Effect:** **NEUTRAL.** Same augmentation distribution; only where it is computed
  changes.
- **Declared:** 2026-12-03, this file's first commit.

**D10**
- **Affects:** implementation, all training.
- **Gap:** the owner requires no long continuous training sessions.
- **Handling:** all training runs through the resumable batch runner
  (`src/hemosight/runner/`) in short sessions. Exact-resume equivalence is tested (Gate
  B, `tests/test_runner.py`) before any real run.
- **Effect:** **NEUTRAL.** Resumption is verified to be exact, so results are unchanged.
- **Declared:** 2026-12-03, this file's first commit.

---

## NOTES (append-only, dated)

**2026-12-03: Gate A (D3).** **D3 triggered: no.** One training step of the unmodified
Phase 9A ResNet-18 (`icnn.build_model`, `AdaptiveAvgPool2d` intact) ran in deterministic
mode on torch 2.14.0+cu126 without error, using real crops and labels permuted with
seed 12345. No metric was computed. `jobs.SPATIAL_MEAN_POOL` stays `False`, so the
architecture is exactly Phase 9A's. (`scripts/runner_gates_phase10.py gate-a`)

**2026-12-03: Gate B (D10).** Shuffled labels (seed 12345), Italy-trained unit, seed
value 20260911. Max |prediction difference| over all 216 subjects:
- one run stopped after epoch 12 by `--max-epochs-this-session` and resumed in a new
  process to epoch 30, vs an uninterrupted 30-epoch run: **0.000e+00 g/dL**;
- the uninterrupted run repeated: **0.000e+00 g/dL**.

**PASS** at the 1e-5 g/dL tolerance; both are bit-identical. The first attempt crashed on
resume, because loading the checkpoint with `map_location=cuda` moved the saved CPU RNG
states onto the GPU. The checkpoint is now loaded to the CPU, and the gate was re-run
from scratch. (`data/interim/phase10_task1/gates/gate_b.json`)

**2026-12-03: D9 clarification.** The register says the random draws "differ from 9A".
In the implementation they do **not**. Data order and every augmentation draw come from
the same seeded **CPU** `torch.Generator` that `fit_one` uses, consumed in the same
sequence (`icnn._augment`, unchanged). So the draw sequence is identical to Phase 9A's.
What differs is where the arithmetic runs: the flip, crop and bilinear resize run on the
GPU-resident tensor instead of on CPU copies, and the kernels are deterministic. This is
closer to Phase 9A than declared. The D9 entry stands unedited.
