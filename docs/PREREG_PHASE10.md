# Phase 10 pre-registration: clinical-utility fortification

**Status: FROZEN at the commit that adds this file (2026-12-03).** At that commit no
Phase 10 code, result or report exists. There is no `scripts/*phase10*`, no
`data/interim/phase10*/` and no `reports/phase10*`. The commit timestamp, and the public
GitHub copy pushed with it, is the evidence that everything below predates its results.

**Changing anything below.** Every value is frozen. A later change goes into
`docs/archive/decision_log.md`, dated, with the reason, and **both the old and the new
value are kept**. The change is also appended to §9 of this file, and nothing above §9 is
edited. The open issues in §8 were found at freeze and are *not* resolved here. Resolving
one before its sub-phase starts is an amendment like any other.

**Values supplied by the project owner are recorded exactly as given.** Two kinds of text
here were not in the owner's brief, and each is marked where it appears:
- *[from the repository]*: facts read from existing code or records, such as fold
  construction, seeds and cohort sizes.
- *[drafted at freeze]*: stopping rules, written to follow project precedent. They bind
  unless amended before the sub-phase starts.

---

## 0. The claim under test

> **"Statistically real but clinically useless."** Conjunctival colour (imaging arm) and
> raw PPG (PPG arm) carry haemoglobin information that is distinguishable from chance
> (imaging z = −10.5, PPG z = −4.96), but no model built on them beats a demographics-only
> model by a clinically meaningful amount, and the within-site screening gain does not
> transfer across sites.

Phase 10 tests whether that claim depends on **one model family** (10A), on **MAE as the
only utility metric** (10B), or on **the absence of per-site recalibration** (10C). Each
sub-phase states in advance the result that would **weaken** the claim. A weakening is
reported as a correction, as Phase 9A did, and is never absorbed into the existing wording.

## 1. General rules

- **Bands, unchanged:** Hb MAE **< 1.0 g/dL VIABLE**, **1.0–2.0 MARGINAL**, **> 2.0 NOT
  RECOVERABLE**.
- **WHO thresholds, unchanged from Phase 9A:** anaemic if Hb **< 13.0 g/dL (men)** or
  **< 12.0 g/dL (women)**. Every subject is an adult. Pregnancy status is unrecorded, so
  the non-pregnant threshold applies to all women, a limitation carried into every result.
- **Screening operating point, unchanged from Phase 9A:** the highest specificity subject
  to **sensitivity ≥ 0.90**, chosen **on the training folds only**. The clinically
  meaningful margin is **≥ 0.10** over the best demographic baseline, and the specificity
  floor is **0.50**.
- **Bootstrap:** subject-level and paired, **2,000 resamples**, seed **20260911** unless
  stated otherwise.
- **Compute:** before 10A the GPU must be confirmed with `scripts/check_gpu.py`.
- **Outputs:** JSON under `data/interim/phase10*/` and reports under `reports/`, following
  the existing naming (content-first name, phase suffix, e.g.
  `model_breadth_phase10a.py`).
- **Never pooled:** within-site and cross-site results are reported separately, and the
  two cross-site directions are reported separately.
- **Section 3 of CLAUDE.md still binds:** public data only, retrospective only, screening
  not diagnosis, and no clinical validation claimed.

## 2. Data and folds, shared by every sub-phase *[from the repository]*

| arm | data | n | anaemic (WHO) | folds |
| --- | --- | --- | --- | --- |
| Imaging | Eyes-Defy-Anemia, one image per subject, palpebral crop | **216** (India 95, Italy 121) | 91 (42.1%) | `KFold(10, shuffle=True, random_state=20260911)`, one partition, as in `src/hemosight/baseline/image_cnn.py`. Phase 6.5's "3 seeds" are training seeds **20260911 + s, s = 0, 1, 2** on that single partition, and its CNN prediction is the mean over the three seeds |
| PPG | `Hb_PPG_Dataset`, one record per subject | **252** | 18 (7.1%) | `KFold(10, shuffle=True, random_state=20260911)` as in `src/hemosight/ppg/cv.py`, the Phase 4 / 4.5 folds |

One image or one record per subject means subject-level K-fold **is** leave-subject-out.
Cross-site (imaging only) is India → Italy and Italy → India, as in Phase 9A.

---

## 3. Sub-phase 10A: model breadth

**Question.** Does any model family, not just ResNet-18, beat the demographic baseline
**and** reach clinically useful accuracy?

**Data.** Imaging arm: Eyes-Defy-Anemia on the 10 subject-disjoint folds × 3 seeds used in
Phase 6.5. PPG arm: `Hb_PPG_Dataset` on the folds used in Phase 4 / 4.5 (§2).

**Procedure.**
1. Model families. Each family also gets a **"+ site + age + sex"** variant.
   - **(i) Hand-crafted conjunctival colour features**: mean, median and percentiles of
     CIELAB and RGB inside the conjunctiva mask, with **ridge**, **random forest** and
     **gradient boosting** heads.
   - **(ii) CNNs fine-tuned end to end**: **ResNet-18** (existing), **ResNet-50** and
     **EfficientNet-B0**.
   - **(iii) Frozen foundation-model embeddings with a ridge head**: **DINOv2 ViT-S/14**,
     **DINOv2 ViT-B/14** and **CLIP ViT-B/32**.
   → Superseded in part by Amendment 2, item A2-8 (ResNet-50 dropped).
2. Augmentation: **geometric only, no colour jitter**, as in Phase 6.5.
3. Hyperparameters are chosen by **inner CV inside each training fold only**.
4. Baselines on identical folds: **population mean**, **each demographic variable
   alone**, and **site + age + sex (ridge)**.

**Metric.** MAE in g/dL per model, with a subject-level bootstrap 95% CI on the paired MAE
difference against the best demographic baseline.

**Pass/fail thresholds.**
- **"Beats baseline"** requires both of the following:
  - the MAE improvement over the best demographic baseline has a **subject-level
    bootstrap 95% CI (2,000 resamples) whose lower bound is > 0**; AND
  - the **selection-aware permutation p < 0.05**, with the whole model selection
    **across ALL families** re-run inside each permutation. At least **1,000
    permutations for cheap models**, and the **1/(n+1) floor** is reported.
- **"Clinically useful" (regression)** means **MAE < 1.0 g/dL**, the existing VIABLE band.
- **Multiple comparisons:** **Benjamini–Hochberg** across all family × variant
  comparisons.

**Interpretation rule.** **The claim survives if no model is both "beats baseline" and
"clinically useful".** If any model is both, the claim is weakened for that arm. That is
reported first, logged as a correction, and the claim is reworded to name the model
family. A model that beats baseline but stays ≥ 1.0 g/dL fits the claim as it stands
(statistically real, clinically useless), and is reported as further support, not as a
change.
→ Superseded in part by Amendment 2, item A2-1 (three outcomes; "adds little" only for NOT USEFUL).

**Stopping rule** *[drafted at freeze]* [approved by owner 2026-12-03, Amendment 1].
- If `scripts/check_gpu.py` fails, stop before any training.
- The family list above is closed: no family or variant is added after any 10A result is
  seen.
- A model that fails to train (NaN or divergence) is reported as a failure with its
  error. It is re-run only with the same inner-CV grid and a changed seed, and both runs
  are reported.
- If any model meets both criteria, stop and report before 10B starts, as Phase 9A Task 3
  did.

## 4. Sub-phase 10B: clinical utility

**Question.** Judged on clinical-utility metrics rather than MAE, does any model add value
over the demographics-only model?

**Data.** All 10A models, plus the existing Phase 9A screening models
(`reports/phase9a_screening_metrics.md`), in both arms, on the §2 folds. Imaging is
evaluated within site and in both cross-site directions.

**Procedure and metrics.**
1. **Decision curve analysis.** Net benefit over threshold probabilities **0.10–0.40**.
   The range is low because a referral leads to a cheap confirmatory blood Hb test.
   Compare against **refer-all**, **refer-none** and the **demographics-only model**.
2. **Bland–Altman.** Bias and 95% limits of agreement for the **best model per arm**,
   with bootstrap CIs on the limits.
3. **Net reclassification.** Categorical NRI at the **WHO threshold** vs the
   demographics-only model, with a bootstrap CI.
4. **Calibration.** Calibration slope and intercept **per site**.

**Pass/fail thresholds.**
- **Decision curve, clinically useful** if net benefit exceeds all three comparators by
  **≥ 0.02 over at least half of the 0.10–0.40 range**, AND the **bootstrap CI of the
  difference vs the demographics-only model excludes 0** at those thresholds.
- **Bland–Altman, acceptable agreement** if **both limits fall within ±1.0 g/dL**, which
  the brief describes as matching the VIABLE band.
- **NRI and calibration:** no pass/fail threshold was declared, so both are reported
  descriptively (see §8).

**Interpretation rule.** **The claim survives if no model meets the decision-curve
criterion in a cross-site evaluation, and no model meets the Bland–Altman criterion.** A
model that meets the decision-curve criterion within site only fits the Phase 9A finding
(it works within site, then collapses across sites) and is reported as such. If either
survival condition fails, the claim is weakened, reported first and logged as a
correction.
→ Superseded in part by Amendment 2, items A2-1 and A2-12 (three outcomes; imaging reported within-site and cross-site).

**Stopping rule** *[drafted at freeze]* [approved by owner 2026-12-03, Amendment 1]. 10B starts only after 10A's report exists. If any
model meets a criterion, stop and report before 10C. The model set is fixed by 10A plus
Phase 9A; nothing is added on seeing 10B results.

## 5. Sub-phase 10C: cross-site recalibration

**Question.** Does refitting only the threshold, or the intercept and threshold, on a
small target-site sample recover screening performance across sites?

**Data.** Imaging arm, India ↔ Italy, both directions. Target sites: India 95 subjects
(68 anaemic, 27 not); Italy 121 (23 anaemic, 98 not) *[from the repository, Phase 9D]*.

**Procedure.**
1. Train on the source site as in Phase 9A.
2. From the target site, draw a calibration sample of **n = 10, 20 and 30** subjects,
   **stratified by anaemia status**, **200 repeats** each.
3. Recalibrate **only**:
   - **(a)** the decision threshold; and
   - **(b)** the intercept + threshold (logistic recalibration).
4. Evaluate on the **remaining** target-site subjects.
5. Apply the **identical** recalibration to the demographics-only model.

**Metric.** Specificity at sensitivity ≥ 0.90 on the held-out target subjects, and the
specificity margin over the equally recalibrated demographic model, summarised over the
200 repeats.

**Pass/fail threshold.** **Transfer is recovered if, at n = 30**, the **median specificity
is ≥ 0.50 at sensitivity ≥ 0.90**, AND the **median specificity margin over the equally
recalibrated demographic model is ≥ 0.10**, with the **2.5th percentile of the margin
> 0**.
→ Superseded by Amendment 2, items A2-4 and A2-6 (decided at 10 + 10 under the three-outcome recovery rule).

**Interpretation rule.** If transfer is recovered, the claim is reworded from **"signal
does not transfer"** to **"requires per-site calibration"**. If not, **"does not
transfer"** stands. Each direction is judged and reported separately.
→ Superseded in part by Amendment 2, items A2-1 and A2-6 ("does not transfer" only if both directions are NOT USEFUL for both methods).

**Power.** Report power for each comparison, design-based, as in Phase 9D: the minimum
detectable effect at 80% and 90% power, never retrospective power.

**Stopping rule** *[drafted at freeze]* [approved by owner 2026-12-03, Amendment 1]. Exactly n = 10, 20 and 30 with 200 repeats each.
No other n is added after results are seen. A repeat in which recalibration is undefined
(for example, no anaemic subject in the calibration sample) is counted and reported,
never silently redrawn.
→ Superseded in part by Amendment 2, item A2-4 (sizes 5 + 5, 10 + 10 and 15 + 15 per class, primary 10 + 10; the rest of this rule stands).

## 6. Sub-phase 10D: audit harness check 9

**Candidate check 9: decision curve.** FAIL if net benefit does not exceed the
demographics-only model over the declared range (0.10–0.40).

**Shipping rule.** Check 9 must pass the **same validation protocol as checks 1–8**
before it ships: known verdicts reproduced, injected faults detected, and the
negative-control false-positive rate measured and reported. Until then it is not
registered in `src/hemosight/audit/registry.py`.

**Stopping rule** *[drafted at freeze]* [approved by owner 2026-12-03, Amendment 1]. If check 9 misses a known verdict or an injected
fault, it does not ship, and the failure is recorded.

## 7. What would change the claim, at a glance

| sub-phase | the result that weakens the claim | what the claim becomes |
| --- | --- | --- |
| 10A | any model "beats baseline" (CI and BH-adjusted selection-aware p) **and** has MAE < 1.0 | names the family that escapes it |
| 10B | decision-curve criterion met **cross-site**, or Bland–Altman limits within ±1.0 g/dL | utility shown on that metric; reported as a correction |
| 10C | at n = 30: median specificity ≥ 0.50 at sensitivity ≥ 0.90, margin ≥ 0.10, 2.5th percentile > 0 | "requires per-site calibration" instead of "does not transfer" |

## 8. Open issues found at freeze: recorded, NOT resolved

These are technical problems with the declared values or gaps in the procedure. Nothing
above was changed because of them. The owner decides each one before the sub-phase it
affects starts. Each decision is logged as an amendment (§9 and the DECISION LOG), with
the old value kept. **If a sub-phase starts with an issue unresolved, the issue and the
choice actually made are reported in that sub-phase's results.**

**10A**
1. **No PPG model families are declared.** All three families are image models
   (conjunctival colour, ImageNet CNNs, DINOv2 / CLIP image embeddings), so the PPG arm
   of 10A has no model list. The "+ site + age + sex" variant also has no site on PPG; the
   variant there can only be "+ age + sex".
   → Resolved by Amendment 1, §9 item 1.
2. **The permutation criterion may be unreachable for the expensive families, which
   would make the claim survive by construction.** With selection across ALL families
   inside each permutation, every permutation refits the fine-tuned CNNs (10 folds × 3
   seeds, plus inner CV). Only the cheap-model count (≥ 1,000) is declared. Phase 6.5 ran
   30 CNN permutations, floor 0.032. Under BH across about 18 imaging comparisons the
   smallest BH threshold is 0.05/18 ≈ 0.0028, so the permutation count must be at least
   about 360 before any p can survive correction. A smaller count makes "beats baseline"
   impossible for the CNN families, whatever their real performance.
   → Resolved by Amendment 1, §9 item 2.
3. **The selection-aware p and BH answer different questions.** A selection-aware
   permutation (best model across all families picked inside each draw) produces **one**
   p for the selected model. BH "across all family × variant comparisons" needs **one p
   per comparison**. The procedure has to say which p goes into BH.
   → Resolved by Amendment 1, §9 item 3.
4. **The bootstrap-CI half of "beats baseline" is not multiplicity-adjusted.** Only the
   p-value is BH-corrected; each 95% CI stays marginal. If the intent is joint control,
   the CI also needs adjusting.
   → Resolved by Amendment 1, §9 item 4.
5. **On the PPG arm, "clinically useful" adds nothing.** Sex alone already reaches
   **0.831 g/dL**, under the 1.0 VIABLE line. Any PPG model that beats the baseline is
   therefore automatically "clinically useful", so a model at 0.80 g/dL, 0.03 g/dL
   better than sex, would weaken the claim. If that is not intended, the criterion needs
   a minimum improvement, for example a Phase 9D-style yardstick.
   → Resolved by Amendment 1, §9 item 5.
6. **"ResNet-18 (existing)" conflicts with "hyperparameters by inner CV".** Phase 6.5 used
   fixed hyperparameters (30 epochs, 224 px, batch 32), not inner CV. Either it is re-run
   under inner CV, in which case it is no longer the existing result, or it is reused as
   is, in which case it is tuned differently from its comparators.
   → Resolved by Amendment 1, §9 item 6.
7. **The existing "+ demographics" construction leaks slightly.** Phase 6.5's "CNN + site
   + sex + age" fits a ridge on out-of-fold CNN predictions using the same outer folds.
   For outer fold k, the stacker's training rows carry OOF predictions from CNNs that were
   trained on fold k's subjects. A nested construction avoids this.
   → Resolved by Amendment 1, §9 item 7.

**10B**
8. **Decision curves need a probability, and the models output g/dL.** How predicted Hb
   becomes P(anaemic) is not declared. One option is logistic regression of WHO status on
   predicted Hb and sex, fitted on training folds; another is a residual-distribution
   model. Net benefit depends on that choice.
   → Resolved by Amendment 1, §9 item 8.
9. **The decision-curve criterion has undeclared details.**
   - The threshold grid step is not declared.
   - "At least half of the range" could mean contiguous or total.
   - The CIs are pointwise across thresholds.
   - The 0.02 absolute margin is prevalence-dependent: PPG prevalence is 7.1%, so the
     best possible net benefit there is about 0.071, while imaging cross-site target
     prevalences are 72% (India) and 19% (Italy).
   - The survival condition is defined "in a cross-site evaluation", and **the PPG arm has
     no sites**, so the decision-curve survival condition is undefined for PPG.
   → Resolved by Amendment 1, §9 item 9.
10. **The Bland–Altman ±1.0 g/dL criterion is much stricter than the VIABLE band it is
    said to match.** For unbiased normal errors, limits of ±1.0 g/dL need an error SD of
    about 0.51, which is an MAE of about 0.41 g/dL. An MAE of exactly 1.0 corresponds to
    limits of about ±2.46 g/dL. So a VIABLE model (say MAE 0.9) fails the criterion as
    written. A stricter usefulness bar makes "claim survives" easier, which tilts this
    test toward confirming the claim. Also, "best model per arm" has no declared selection
    rule.
    → Resolved by Amendment 1, §9 item 10.
11. **NRI and calibration have no pass/fail threshold and no interpretation rule.** The
    rule that classifies a subject for the NRI is also not declared. The plug-in rule
    (predicted Hb < WHO threshold) is the one Phase 9A showed is systematically
    insensitive; the 9A operating point is the alternative. For calibration, it is not
    declared whether "slope and intercept per site" is for predicted Hb against observed
    Hb, or for the converted probabilities (issue 8). PPG has one site.
    → Resolved by Amendment 1, §9 item 11.

**10C**
12. **The calibration samples hold very few anaemic subjects in one direction.** Italy
    has 23 anaemic of 121. A stratified n = 10 holds about 2 of them and n = 30 about 6.
    A threshold aimed at sensitivity ≥ 0.90 cannot be estimated from 2–6 positives:
    sensitivity moves in steps of 0.5 down to 0.17. Going the other way, India has 27
    non-anaemic subjects, so at n = 30 specificity is evaluated on about 18 of them per
    repeat. The rule that sets the threshold from the calibration sample is not declared.
    → Resolved by Amendment 1, §9 item 12.
13. **Under the current wording, recalibration (b) is the same decision rule as (a).** A
    referral decision from a monotone score is "score > t". Logistic recalibration of the
    intercept (or of intercept and positive slope) is a monotone transform, so the ROC is
    unchanged. If (b)'s threshold is then chosen by the same sensitivity rule, it gives
    exactly (a)'s decision. (b) differs only if its threshold is fixed in probability units
    (refer if P ≥ p*), and p* is not declared.
    → Resolved by Amendment 1, §9 item 13.
14. **The 2.5th percentile over 200 repeats is not a confidence interval.** It describes
    variation due to which calibration subjects were drawn from one finite site (95 or
    121 subjects, overlapping draws), not sampling uncertainty about the site's population.
    It should be reported under that name.
    → Resolved by Amendment 1, §9 item 14.
15. **The source-site model is not named.** "Train on the source site as in Phase 9A" does
    not say which model: Phase 9A evaluated both the image CNN and the mean-CIELAB ridge
    cross-site.
    → Resolved by Amendment 1, §9 item 15.

**10D**
16. **The audit input contract cannot carry what check 9 needs.** The contract is
    `subject_id, y_true, y_pred` plus optional columns, with predictions in g/dL. It has
    no probability column and no demographics-only predictions. Check 9 would need
    issue 8's conversion rule built in, and would need to fit its own demographics-only
    model, as check 3 does.
    → Resolved by Amendment 1, §9 item 16.
17. **No ceiling is declared for the negative-control false-positive rate** that check 9
    must stay under to ship. Checks 1–8 together recorded 6 of 160 (3.75%).
    → Resolved by Amendment 1, §9 item 17.

## 9. Amendment log

*Empty at freeze. Each entry: date, the value before, the value after, the reason, the
DECISION LOG entry, and whether any Phase 10 result existed at the time.*

### Amendment 1 (2026-12-03): owner decisions on §8 issues

**Recorded 2026-12-03, before any Phase 10A code exists.** At the commit that carries this
amendment there is still no `scripts/*phase10*`, no `data/interim/phase10*/`, no
`reports/phase10*`, and no file under `scripts/` or `src/` that mentions phase 10. **No
Phase 10 result existed when these decisions were made.** The owner decided all 17 §8
issues. The decisions are recorded below as given. §1–§8 are unchanged except for one
appended "→ Resolved by Amendment 1" line under each §8 issue, and an "[approved by owner]"
tag on each stopping rule drafted at freeze. **Where this amendment conflicts with §1–§8,
this amendment governs from this commit; the frozen text stays as the record of what was
declared first.** DECISION LOG entry: 2026-12-03, "PREREG Phase 10 Amendment 1".

**The four stopping rules marked *[drafted at freeze]*** in §3, §4, §5 and §6 are
**approved by the owner** as written.

**How "effect on claim survival" is judged.** It is judged against the frozen wording in
§1–§8. **EASIER** means the amended rule makes "the claim survives" more likely than the
frozen rule did; **HARDER** means less likely; **NEUTRAL** means no direction.

---

**Item 1: PPG model families (10A)**
- *Original:* "Families: (i) hand-crafted conjunctival colour features …; (ii) CNNs
  fine-tuned end to end: ResNet-18 (existing), ResNet-50, EfficientNet-B0; (iii) frozen
  foundation-model embeddings …" (§3). No PPG family was declared (§8 issue 1).
- *Amended:* The PPG arm families are:
  - **(i)** the Phase 4 hand-crafted PPG features (AC/DC per wavelength, ratio-of-ratios,
    and any morphology features already defined in the Phase 4 code), with **ridge,
    random forest and gradient boosting** heads;
  - **(ii)** the existing **Phase 4.5 deep raw-waveform model**;
  - **(iii)** a **small 1D-CNN** on the same 50 Hz z-scored windows.

  Each family also has a **"+ age + sex"** variant; PPG has no site variable. Same folds
  as Phase 4 / 4.5.
- *Reason:* the PPG arm of 10A had no model list.
- *Effect:* **HARDER.** The PPG claim now has to survive three more model families than
  it did before (none were declared).
→ Superseded by Amendment 2, item A2-2 (withdrawn: no new PPG model training).

**Item 2: permutation counts**
- *Original:* "selection-aware permutation p < 0.05, with the whole model selection across
  ALL families re-run inside each permutation. At least 1,000 permutations for cheap
  models" (§3). The count for expensive families was undeclared.
- *Amended:*
  - **Cheap families get 1,000 label permutations per comparison.** These are:
    hand-crafted features + ridge / RF / GBM; frozen DINOv2 / CLIP embeddings + ridge;
    and the PPG hand-crafted families. **Embeddings are extracted once**, since they do
    not depend on labels, and only the ridge head is refit per permutation.
  - **Fine-tuned networks** are ResNet-18, ResNet-50, EfficientNet-B0, the PPG 1D-CNN and
    the PPG deep model. A permutation test is **triggered only** for a comparison whose
    **marginal bootstrap 95% CI lower bound for the MAE improvement over the best
    demographic baseline is > 0**.
  - **When triggered:** run **400 permutations** (floor 1/401 ≈ 0.0025), **1 seed**,
    hyperparameters **fixed at the selected inner-CV configuration**.
  - **If a triggered test cannot be completed for compute reasons**, that comparison is
    recorded as **UNRESOLVED** and **counts AGAINST the claim**. The claim may not be
    reported as surviving while any triggered comparison is unresolved.
  - **Non-triggered fine-tuned comparisons** get **p = 1** for BH purposes and are
    recorded as "not triggered".
- *Reason:* §8 issue 2. Without a declared count, the fine-tuned families could never
  reach BH significance, so the claim would survive by construction.
- *Effect:* **HARDER.** The fine-tuned families can now reach significance (the 0.0025
  floor is below the ≈ 0.0028 smallest BH threshold), and an unresolved test now counts
  against the claim. Skipping a non-triggered test costs nothing, because such a
  comparison already fails the CI half of the gate.
→ Superseded in part by Amendment 2, items A2-8 (fine-tuned list), A2-9 (null procedure) and A2-10 (UNRESOLVED only as a last resort).

**Item 3: which p enters BH**
- *Original:* "selection-aware permutation p … Multiple comparisons: Benjamini–Hochberg
  across all family × variant comparisons" (§3); "BH-adjusted selection-aware p" (§7).
- *Amended:* **Benjamini–Hochberg (q = 0.05)** is applied to the **per-comparison
  permutation p-values**: one p per family × variant comparison, **separately per arm**.
  The **selection-aware best-of-all p** is reported as a **SECONDARY** result, computed
  over the **cheap families only**, and stated as such.
- *Reason:* §8 issue 3. One selection-aware p and a BH correction over many comparisons
  cannot both decide the gate.
- *Effect:* **HARDER.** A per-comparison p does not pay for selecting the best of all
  families, so it is smaller than a selection-aware p. That makes "beats baseline" easier
  for a model to reach.

**Item 4: CI multiplicity**
- *Original:* "the MAE improvement over the best demographic baseline has a subject-level
  bootstrap 95% CI (2,000 resamples) whose lower bound is > 0" (§3), unadjusted.
- *Amended:* The decisive **"beats baseline"** gate is **BH-adjusted p < 0.05 AND
  marginal 95% CI lower bound > 0**. **Bonferroni-adjusted CIs** (level 1 − 0.05/m, with m
  the number of comparisons in that arm) are reported alongside for transparency and are
  **not** used as the gate.
- *Reason:* §8 issue 4. It is now explicit that multiplicity is controlled on the p side
  and that the CI gate stays marginal.
- *Effect:* **NEUTRAL.** The gate keeps the marginal CI exactly as frozen; the
  Bonferroni CIs are descriptive only.

**Item 5: minimum clinically important improvement**
- *Original:* "'Clinically useful' (regression) means MAE < 1.0 g/dL, the existing VIABLE
  band." (§3)
- *Amended:* "Clinically useful" (regression) = **MAE < 1.0 g/dL AND MAE improvement over
  the best demographic baseline ≥ 0.25 g/dL with its marginal 95% CI lower bound > 0**.
  Applies to **both arms**. *Owner's justification:* 0.25 g/dL is a quarter of the
  narrowest (1.0 g/dL wide) WHO severity band, and it exceeds the Phase 9D minimum
  detectable effects (0.181 imaging, 0.137 PPG), so the study has power to detect it.
- *Reason:* §8 issue 5. On PPG, sex alone (0.831 g/dL) already sits under the VIABLE
  line, so "MAE < 1.0" added nothing there.
- *Effect:* **EASIER.** A model must now also clear a 0.25 g/dL improvement to count as
  useful. On imaging this is already implied by MAE < 1.0 against the 1.273 baseline, so
  the change bites only on PPG, where a useful model now needs MAE ≤ 0.581 g/dL.
→ Superseded in part by Amendment 2, item A2-1 (three outcomes; Δ = 0.25 g/dL kept).

**Item 6: ResNet-18**
- *Original:* "ResNet-18 (existing)" alongside "Hyperparameters are chosen by inner CV
  inside each training fold only" (§3).
- *Amended:* ResNet-18 is **re-run under the same inner-CV protocol** as the other
  fine-tuned CNNs. The inner-CV grid for all fine-tuned image CNNs:
  - learning rate **{1e-4, 3e-4}** × epochs **{15, 30}**;
  - **one inner subject-grouped split per outer fold**;
  - batch size the **largest that fits the 8 GB GPU**, recorded.

  The **Phase 6.5 result (1.301 g/dL) is kept** and reported as the historical
  fixed-hyperparameter result, not overwritten.
- *Reason:* §8 issue 6. Every fine-tuned network should be tuned the same way.
- *Effect:* **HARDER.** ResNet-18 now gets tuned, which can only help it.
→ Superseded in part by Amendment 2, item A2-7 (5-fold inner CV replaces the single inner split; the grid stands).

**Item 7: stacking leak**
- *Original:* the "+ site + age + sex" variant (§3), built as in Phase 6.5: a ridge on
  out-of-fold predictions over the same outer folds (§8 issue 7).
- *Amended:* Every **"+ demographics" variant of a fine-tuned model uses NESTED
  stacking**:
  1. within each outer training fold, generate inner out-of-fold predictions;
  2. fit the ridge stacker (prediction + demographics) on those;
  3. apply it to the outer test fold.

  **Cheap models take demographics directly as input features.** The **Phase 6.5
  non-nested value is kept as historical** and its leak is noted.
- *Reason:* §8 issue 7. The non-nested stacker sees predictions from models that were
  trained on the test fold.
- *Effect:* **EASIER**, relative to the frozen construction. Removing a leak that
  favoured the model makes the "+ demographics" variants look slightly worse. Relative to
  a leak-free test it is neutral.

**Item 8: Hb to probability**
- *Original:* undeclared (§8 issue 8). §4 needs threshold probabilities, and the models
  output g/dL.
- *Amended:* **P(anaemic) = logistic regression of WHO anaemia status** (13.0 g/dL men,
  12.0 g/dL women) **on predicted Hb and sex**, fitted **on the training fold only using
  inner out-of-fold predictions**. A **residual-distribution conversion** is run as a
  **sensitivity analysis only** and decides no verdict.
- *Reason:* decision curves, NRI and calibration all need a declared probability.
- *Effect:* **NEUTRAL.** It fills a gap with a standard, cross-fitted conversion, and the
  demographics-only comparator is converted the same way.

**Item 9: decision-curve criterion (replaces the §4 rule)**
- *Original:* "net benefit exceeds all three comparators by ≥ 0.02 over at least half of
  the 0.10–0.40 range, AND the bootstrap CI of the difference vs the demographics-only
  model excludes 0 at those thresholds"; and "The claim survives if no model meets the
  decision-curve criterion in a cross-site evaluation" (§4).
- *Amended:*
  - **Grid:** 0.10 to 0.40 in steps of 0.01 (31 points).
  - **Standardised net benefit:** sNB = NB / prevalence.
  - **At each grid point:** sNB(model) − max(sNB(refer-all), sNB(refer-none),
    sNB(demographics-only model)).
  - **PRIMARY statistic:** the **mean of that difference over the 31 points**.
  - **"Clinically useful"** if the mean difference is **≥ 0.05** AND its
    **subject-level bootstrap 95% CI (2,000 resamples) lower bound is > 0**.
  - **Pointwise curves are descriptive only.**
  - **Imaging:** the verdict is decided on **CROSS-SITE** evaluation (both directions);
    within-site results are reported as a qualification.
  - **PPG (single site):** the verdict is decided on **within-dataset subject-grouped
    CV**, stated explicitly.

  This **REPLACES** the original "0.02 over half the range" rule.
- *Reason:* §8 issue 9. The grid, the meaning of "half the range", the pointwise CIs, the
  prevalence dependence, and the PPG arm (which has no sites) were all undeclared.
- *Effect:* **HARDER.** PPG now has a decision-curve test that can refute the claim,
  where before its survival condition was undefined. Standardising by prevalence also
  lowers the absolute net-benefit bar at the low-prevalence targets (PPG 7.1%, Italy 19%).
→ Superseded in part by Amendment 2, items A2-1 and A2-12 (three outcomes; imaging reported within-site and cross-site).

**Item 10: Bland–Altman**
- *Original:* "acceptable agreement if both limits fall within ±1.0 g/dL" (§4); "best
  model per arm" had no selection rule.
- *Amended:* **Acceptable agreement = 95% limits-of-agreement half-width ≤ 2.46 g/dL AND
  |mean bias| ≤ 0.5 g/dL.** *Owner's justification:* an unbiased normal error with MAE 1.0
  g/dL (the VIABLE line) has limits ≈ ±2.46 g/dL, so the criterion now matches the VIABLE
  band instead of being stricter. **"Best model per arm" = the lowest pooled out-of-fold
  MAE among all 10A models.** This choice is optimistic toward the model, and therefore
  conservative for the claim. Limits are reported with bootstrap CIs.
- *Reason:* §8 issue 10. The frozen ±1.0 g/dL rule matched an MAE of about 0.41 g/dL,
  not the VIABLE band.
- *Effect:* **HARDER.** The limits are loosened from ±1.0 to ±2.46 g/dL, and the
  optimistic best-model choice makes "acceptable agreement" easier for a model to reach.
→ Superseded in part by Amendment 2, item A2-11 (demographic comparator added; the absolute criterion stands).

**Item 11: NRI and calibration**
- *Original:* "Categorical NRI at the WHO threshold vs the demographics-only model, with a
  bootstrap CI" and "Calibration slope and intercept per site"; "NRI and calibration: no
  pass/fail threshold was declared, so both are reported descriptively" (§4).
- *Amended:*
  - **NRI classification rule = the Phase 9A operating point** (highest specificity
    subject to sensitivity ≥ 0.90, chosen on training folds), **not the plug-in rule**.
  - **NRI vs the demographics-only model, with a bootstrap 95% CI.** If the **CI lower
    bound is > 0**, the model "**adds reclassification value**", which **counts AGAINST
    the claim**.
  - **Calibration** (slope and intercept, with bootstrap CIs) is computed on the **item-8
    probabilities**: **per site for imaging, pooled for PPG**. It is **DESCRIPTIVE only**,
    has no pass/fail, and is used to interpret 10C.
- *Reason:* §8 issue 11.
- *Effect:* **HARDER.** NRI turns from descriptive into a new way the claim can be
  counted against.
→ Superseded in part by Amendment 2, item A2-12 (NRI evaluation settings).

**Item 12: calibration sample sizes (10C)**
- *Original:* "draw a calibration sample of n = 10, 20 and 30 subjects, stratified by
  anaemia status, 200 repeats each"; "Transfer is recovered if, at n = 30 …" (§5). The
  threshold rule was undeclared.
- *Amended:*
  - **Calibration samples are drawn by class count:** n_pos = n_neg ∈ {5, 10, 15}
    (anaemic / non-anaemic) from the target site, **PRIMARY size 15 + 15**.
  - **Threshold rule:** threshold = the score of the **k-th lowest-scoring anaemic
    subject** in the calibration sample, **k = floor(0.10 × n_pos) + 1**. With n_pos = 5
    this is the minimum positive score.
  - **Evaluate on all remaining target-site subjects.**
  - **The evaluation-set sizes per direction are reported explicitly as a limitation**,
    with design-based power as in Phase 9D. For example, Italy has 23 − 15 = 8 anaemic
    left.
- *Reason:* §8 issue 12. A stratified sample of 30 held only about 6 Italian anaemic
  subjects, too few to set a threshold aimed at sensitivity ≥ 0.90.
- *Effect:* **HARDER.** A balanced 15 + 15 draw puts 15 anaemic subjects in every Italian
  calibration sample instead of about 6, so the threshold can actually be estimated and
  recovery becomes reachable.
→ Superseded in part by Amendment 2, item A2-4 (primary size 10 + 10; the threshold rule stands).

**Item 13: recalibration (b)**
- *Original:* "(b) the intercept + threshold (logistic recalibration)" (§5).
- *Amended:* (b) is **replaced** by:
  1. **intercept-only logistic recalibration on the target calibration sample**;
  2. then the **SOURCE site's operating point expressed in probability units, p\*** (the
     probability threshold that gave sensitivity ≥ 0.90 on the source training folds).

  This tests whether **correcting the prevalence shift alone** recovers transfer. **(a)
  remains the threshold-only rule from item 12.**
- *Reason:* §8 issue 13. The frozen (b) gave exactly the same decisions as (a).
- *Effect:* **HARDER.** It turns a duplicate rule into a second, genuinely different
  route by which transfer can be recovered.
→ Superseded by Amendment 2, item A2-5 (prior-shift correction).

**Item 14: uncertainty in 10C**
- *Original:* "with the 2.5th percentile of the margin > 0" (§5), taken over the 200
  repeats.
- *Amended:*
  - The spread across the 200 calibration draws is reported as **"calibration-draw
    variability"**, not as a CI.
  - **Inferential uncertainty uses nested resampling:** for each of the 200 calibration
    draws, **200 subject-level bootstrap resamples of the evaluation set**.
  - The transfer-recovered rule's lower-bound condition uses the **2.5th percentile of
    this combined distribution** of the specificity margin.
- *Reason:* §8 issue 14. The spread over calibration draws is not a confidence interval.
- *Effect:* **EASIER.** The combined distribution adds evaluation-set sampling error, so
  its 2.5th percentile sits lower, and "transfer recovered" is harder to declare.

**Item 15: 10C source model**
- *Original:* "Train on the source site as in Phase 9A" (§5), with no model named.
- *Amended:* **PRIMARY:** mean palpebral CIELAB + ridge, the model with the +0.192
  within-site specificity gain in Phase 9A. **SECONDARY:** the image CNN from Phase 9A,
  and the best 10A image model if it differs. **Only the primary decides the 10C
  verdict.**
- *Reason:* §8 issue 15.
- *Effect:* **HARDER.** The deciding model is the one with the strongest within-site
  screening signal, which gives transfer its best chance.
→ Superseded in part by Amendment 2, item A2-3 (the best-10A-image-model run becomes a 10C add-on).

**Item 16: check 9 input contract**
- *Original:* "Candidate check 9: decision curve. FAIL if net benefit does not exceed the
  demographics-only model over the declared range (0.10–0.40)." (§6)
- *Amended:*
  - Add an **OPTIONAL column `y_score`** (probability of anaemia, 0–1) to the audit input
    contract. **If it is absent**, check 9 derives P(anaemic) from `y_pred` and sex using
    the **item-8 rule**, with **cross-fitting inside the check**.
  - Check 9 **fits its own demographics-only model** on the available demographic
    columns, as check 3 does.
  - **INSUFFICIENT_DATA if:** there is no sex column and no `y_score`, OR there are fewer
    than 10 anaemic subjects, OR fewer than 10 non-anaemic subjects.
  - **The verdict uses the item-9 criterion.**
- *Reason:* §8 issue 16.
- *Effect:* **NEUTRAL.** This concerns the audit tool, not the claim.
→ Superseded in part by Amendment 2, item A2-14 (INSUFFICIENT_DATA rule).

**Item 17: check 9 shipping bar**
- *Original:* "Check 9 must pass the same validation protocol as checks 1–8 … the
  negative-control false-positive rate measured and reported" (§6), with no ceiling.
- *Amended:* Check 9 ships **only if all three hold**:
  - its **negative-control false-positive rate is ≤ 5% over at least 40 negative-control
    runs**;
  - it **detects 100% of its own injected faults**, at minimum a no-signal model, a
    disguised demographics-only model, and a prevalence-miscalibrated model;
  - **checks 1–8 reproduce their existing validation results unchanged** (19/19 known
    verdicts, 13/13 faults).
- *Reason:* §8 issue 17.
- *Effect:* **NEUTRAL.** This concerns the audit tool, not the claim.

**Tally:** EASIER 3 (items 5, 7, 14), HARDER 10 (items 1, 2, 3, 6, 9, 10, 11, 12, 13, 15),
NEUTRAL 4 (items 4, 8, 16, 17).

### Amendment 2 (2026-12-03)

**LAST-AMENDMENT RULE: This is the final amendment to the Phase 10 thresholds. Any problem
found after this commit is reported as a dated DEVIATION in the affected sub-phase's
results (what was planned, what was done, why, likely effect on the verdict) and is never
applied as a further amendment. New experiments not covered here (the external
re-implementation audit) get their own separate pre-declaration file, committed before
their script runs.**

**Recorded 2026-12-03, before any Phase 10 analysis code or result exists.** At this
commit the only Phase 10 script is `scripts/benchmark_gpu_timing_phase10.py`. It trains
on labels replaced by a fixed random permutation (seed 12345) and records timings only:
no prediction, loss value or metric (see "Compute estimate" below). **No Phase 10 result
existed when these decisions were made.** §1–§9 and Amendment 1 are unchanged, except
for appended "→ Superseded by Amendment 2" lines. **Where Amendment 2 conflicts with
§1–§8 or Amendment 1, Amendment 2 governs.** DECISION LOG entry: 2026-12-03, "Paper
direction set; PREREG Phase 10 Amendment 2 (final amendment)".

**Paper direction (owner decision, 2026-12-03), recorded here for context.**
- Provisional working title: "Smartphone and PPG anaemia screening adds little beyond
  age, sex and site, and fails across hospitals."
- The paper leads with two findings: demographic baselines match or beat the models, and
  the models do not transfer across sites.
- No new PPG model training, no expansion of the literature audit, no Flutter app.
- Task order: Task 1 reproducibility → 10C → 10A (then a 10C add-on) → 10B → external
  re-implementation audit → 10D → publication cleanup → paper outline. Conditional 10E
  runs only if the dataset can be obtained.

Effect on claim survival is judged as in Amendment 1, against the rules in force before
this amendment (§1–§8 as amended by Amendment 1).

---

**A2-1: Global three-outcome rule**
- *Changes:* the two-outcome survive / fail wording throughout Phase 10. This includes
  §3 "The claim survives if no model meets both conditions in either arm", §4 "The claim
  survives if no model meets the decision-curve criterion in a cross-site evaluation", §5
  "If not, 'does not transfer' stands", and Amendment 1 item 5 ("Clinically useful" =
  improvement ≥ 0.25 g/dL with CI lower bound > 0) and item 9 ("Clinically useful" if
  mean difference ≥ 0.05 and CI lower bound > 0).
- *New rule:* Every Phase 10 usefulness test reports one of three outcomes against its
  margin Δ:
  - **USEFUL:** point estimate ≥ Δ AND 95% interval lower bound > 0.
  - **NOT USEFUL:** 95% interval **upper** bound < Δ (the data rule out a useful effect).
  - **INCONCLUSIVE:** anything else. Must be reported as "underpowered; cannot rule out
    a useful effect", with the design-based minimum detectable effect.

  The margins are:
  - **Δ = 0.25 g/dL** MAE improvement over the best demographic baseline (10A
    regression);
  - **Δ = 0.05** mean standardised net-benefit difference (10B decision curves);
  - **Δ = 0.10** specificity margin over the equally treated demographic model (10C,
    10E).

  **The paper may only state "adds little" or "does not transfer" for NOT USEFUL
  outcomes.** This replaces the two-outcome survive / fail wording everywhere in Phase 10.
- *Reason:* the Amendment 1 fairness review, point (a). Under two outcomes, a test too
  small to detect anything counted as support for the claim.
- *Effect:* **HARDER.** A non-significant result no longer supports the claim; only an
  interval that excludes a useful effect does.

**A2-2: PPG scope**
- *Changes:* Amendment 1 item 1 ("The PPG arm families are: (i) the Phase 4 hand-crafted
  PPG features … (ii) the existing Phase 4.5 deep raw-waveform model; (iii) a small
  1D-CNN …"). It is withdrawn.
- *New rule:* **No new PPG model training in Phase 10.** PPG evidence = the existing
  Phase 4 / 4.5 results. In 10B, the PPG decision curves, Bland–Altman and NRI are
  computed **only from saved out-of-fold predictions**, if they exist. If they do not,
  PPG is excluded from 10B and this is stated as a limitation. No PPG model is retrained
  to create them.

  *Checked read-only at this commit:* they exist, 252 subjects each, in
  `data/interim/phase6/known_truth/`:
  - `phase4_ppg_features_only.csv` and `phase4_ppg_plus_demographics.csv` (`subject_id,
    y_true, y_pred, age, sex` + the 41 Phase 4 features);
  - `phase5_deep_model.csv` (`subject_id, y_true`, `y_pred_seed__0` … `__9`, `y_pred`,
    the six Phase 4.5 candidates `y_pred__{cnn1d,gru,speccnn}_{four,660}`, `sex, age`).
- *Reason:* owner decision on paper scope. The PPG arm is already NOT VIABLE on MAE and
  NNS.
- *Effect:* **EASIER.** It withdraws three PPG model families that could have refuted the
  PPG half of the claim.

**A2-3: Order change**
- *Changes:* the §1 sequence 10A → 10B → 10C → 10D, and Amendment 1 item 15 ("SECONDARY:
  the image CNN from Phase 9A, and the best 10A image model if it differs").
- *New rule:* Task 1 (reproducibility, A2-15) runs first, then 10C before 10A. The 10C
  secondary "best 10A image model" becomes a separate **10C ADD-ON**, run after 10A
  under the identical 10C rules. **It never changes the primary 10C verdict.**
- *Reason:* 10C's primary model (mean CIELAB + ridge) does not depend on 10A, and the
  transfer finding leads the paper.
- *Effect:* **NEUTRAL.** Amendment 1 item 15 already said only the primary decides; only
  the order moves.

**A2-4: 10C calibration sample**
- *Changes:* Amendment 1 item 12 ("n_pos = n_neg ∈ {5, 10, 15} …, PRIMARY size 15 +
  15"). Also the §5 pass/fail threshold ("Transfer is recovered if, at n = 30") and the
  §5 stopping rule ("Exactly n = 10, 20 and 30 with 200 repeats each").
- *New rule:* **PRIMARY calibration sample = 10 anaemic + 10 non-anaemic** from the
  target site. Secondary sizes 5 + 5 and 15 + 15 are reported but do not decide. The §5
  stopping rule now reads with these sizes: exactly 5 + 5, 10 + 10 and 15 + 15, with 200
  repeats each; the rest of it stands. The recovery rule is decided at 10 + 10 (A2-6).
  The original "n = 10, 20, 30" and "at n = 30" wording stays visible in §5, marked
  superseded. The Amendment 1 item 12 threshold rule is unchanged: k = floor(0.10 ×
  n_pos) + 1, so k = 2 at the primary size. **Evaluation uses all remaining target
  subjects**, with the exact remaining counts reported per direction. Expected, from the
  216-subject cohort:

  | direction | anaemic left | non-anaemic left |
  | --- | --- | --- |
  | India → Italy (Italy target) | 23 − 10 = **13** | 98 − 10 = 88 |
  | Italy → India (India target) | 68 − 10 = 58 | 27 − 10 = **17** |
- *Reason:* 15 + 15 left only 8 Italian anaemic and 12 Indian non-anaemic subjects to
  evaluate on, which is the low-power problem in fairness-review point (a).
- *Effect:* **NEUTRAL.** It trades calibration precision (threshold from 10 positives,
  not 15) for evaluation precision (13 and 17, not 8 and 12). Which way that moves
  recovery cannot be known in advance.

**A2-5: 10C recalibration (b)**
- *Changes:* Amendment 1 item 13 ("(b) is replaced by: intercept-only logistic
  recalibration on the target calibration sample; then the SOURCE site's operating point
  … p\*").
- *New rule:* (b) = **prior-shift correction**. Logit offset = logit(π_target) −
  logit(π_source), using each site's **OBSERVED** prevalence; then apply the source
  operating point in probability units, p\*. The observed target prevalence is unknowable
  in deployment, so this is a best case for the model and conservative for the claim.
  **No calibration sample is used for (b).** (a) stays the threshold-only rule from the
  calibration sample (Amendment 1 item 12's threshold rule, A2-4 sizes). The demographic
  comparator gets the identical correction.
- *Reason:* fairness-review point (b2). Intercept-only recalibration on a balanced 15 +
  15 sample would estimate a 50% prevalence, not the target's.
- *Effect:* **HARDER.** The correction uses the true target prevalence, an oracle no
  deployed model would have.

**A2-6: 10C recovery rule (three outcomes, per direction, per recalibration method)**
- *Changes:* the §5 pass/fail threshold ("median specificity is ≥ 0.50 at sensitivity ≥
  0.90, AND the median specificity margin … ≥ 0.10, with the 2.5th percentile of the
  margin > 0") and the §5 interpretation rule ("Each direction is judged and reported
  separately").
- *New rule:* per direction and per recalibration method:
  - **USEFUL (transfer recovered):** median evaluation sensitivity ≥ 0.85 AND median
    specificity ≥ 0.50 AND median specificity margin over the equally recalibrated
    demographic model ≥ 0.10, with the 2.5th percentile of the nested-resampling
    distribution (Amendment 1 item 14) > 0.
  - **NOT USEFUL (does not transfer):** 97.5th percentile of the margin < 0.10, OR
    97.5th percentile of specificity < 0.50 at median sensitivity ≥ 0.85.
  - **INCONCLUSIVE** otherwise.

  **USEFUL in EITHER direction counts against "does not transfer".** The paper may state
  "does not transfer" only if **BOTH directions are NOT USEFUL for BOTH recalibration
  methods**. The 0.85 sensitivity floor is a declared tolerance for small evaluation
  sets.
- *Reason:* fairness-review points (b4) and (b9). Sensitivity ≥ 0.90 could not be
  guaranteed on a small evaluation set, and the either/both question was open.
- *Effect:* **HARDER.** Recovery needs only sensitivity ≥ 0.85, one direction is enough
  to count against the claim, and "does not transfer" needs all four cells NOT USEFUL.

**A2-7: 10A inner CV**
- *Changes:* Amendment 1 item 6 ("one inner subject-grouped split per outer fold").
- *New rule:* inner CV = **5-fold, subject-grouped, within each outer training fold**.
  It is used both for hyperparameter selection (Amendment 1 item 6 grid) and for the
  inner out-of-fold predictions needed by nested stacking (item 7) and the probability
  conversion (item 8).
- *Reason:* fairness-review point (b6). One inner split cannot produce the inner
  out-of-fold predictions that items 7 and 8 require.
- *Effect:* **HARDER.** Selecting on five inner folds instead of one split gives the
  fine-tuned models better-chosen hyperparameters.

**A2-8: 10A model list**
- *Changes:* §3 families ("(ii) CNNs fine-tuned end to end: ResNet-18 (existing),
  ResNet-50 and EfficientNet-B0"), and Amendment 1 item 2's list of fine-tuned networks
  ("ResNet-18, ResNet-50, EfficientNet-B0, the PPG 1D-CNN and the PPG deep model").
- *New rule:* image families only:
  - **(i)** hand-crafted conjunctival colour features + ridge / random forest / gradient
    boosting;
  - **(ii)** fine-tuned **ResNet-18 and EfficientNet-B0**. **ResNet-50 is DROPPED**: 216
    subjects, an 8 GB GPU, and large-capacity pretrained representations are covered by
    (iii);
  - **(iii)** frozen **DINOv2 ViT-S/14, DINOv2 ViT-B/14 and CLIP ViT-B/32** embeddings +
    ridge.

  Each with and without **site + age + sex**.
- *Reason:* owner decision on compute and scope.
- *Effect:* **EASIER.** It removes one family that could have beaten the demographic
  baseline.

**A2-9: 10A permutation null**
- *Changes:* Amendment 1 item 2 ("When triggered: run 400 permutations …, 1 seed,
  hyperparameters fixed at the selected inner-CV configuration"). The observed statistic
  was the 10-fold, multi-seed, per-fold-tuned result.
- *New rule:* when a fine-tuned comparison's permutation test is triggered, the
  **observed statistic is RECOMPUTED with exactly the null's procedure** (1 seed, the
  selected fixed configuration, same folds), and **that p enters BH**. Triggered tests
  use **5 outer folds, 15 epochs, 400 permutations**. **"+ demographics" variants use
  3-fold inner CV inside the permutation loop.** The observed statistic is recomputed
  under that same procedure.
- *Reason:* fairness-review point (b5). A null built by a weaker procedure than the
  observed statistic makes p too small.
- *Effect:* **EASIER.** It removes a mismatch that biased p downward, in the model's
  favour.

**A2-10: Complete every triggered test**
- *Changes:* Amendment 1 item 2 ("If a triggered test cannot be completed for compute
  reasons, that comparison is recorded as UNRESOLVED and counts AGAINST the claim").
- *New rule:* every triggered permutation test **MUST be completed**, on the local RTX
  4060 (8 GB) or a rented cloud GPU.
  - Record for every result: GPU model, driver, CUDA, torch version, seeds.
  - Local and rented runs are stored and labelled separately.
  - Results are saved in resumable chunks, e.g. every 25 permutations.

  UNRESOLVED (counts against the claim, Amendment 1 item 2) remains only as a last
  resort if completion is impossible, with the reason logged.
- *Reason:* fairness-review compute estimate (c). Some "+ demographics" tests looked
  out of reach locally, which would have made UNRESOLVED likely by default.
- *Effect:* **EASIER.** UNRESOLVED was an automatic count against the claim; a completed
  test can come out either way. Against a neutral test, this is neutral.

**A2-11: Bland–Altman comparator**
- *Changes:* Amendment 1 item 10 ("Acceptable agreement = 95% limits-of-agreement
  half-width ≤ 2.46 g/dL AND |mean bias| ≤ 0.5 g/dL").
- *New rule:* acceptable agreement requires Amendment 1 item 10's absolute criterion
  **AND** a 95% LoA half-width **smaller than the demographics-only model's** on the same
  subjects, **with the bootstrap 95% CI of the half-width difference excluding 0**.
- *Reason:* fairness-review point (b1). A demographics-only predictor (sex alone on PPG,
  LoA ≈ ±2.04 g/dL) met the absolute criterion with no signal at all.
- *Effect:* **EASIER.** A model must now also beat demographics on agreement. Against a
  neutral test, which would include a comparator, this is neutral.

**A2-12: NRI and decision-curve settings**
- *Changes:* Amendment 1 item 9 ("Imaging: the verdict is decided on CROSS-SITE
  evaluation (both directions); within-site results are reported as a qualification")
  and item 11, whose evaluation setting was unstated.
- *New rule:*
  - **Imaging:** report **BOTH** within-site (subject-grouped CV) and cross-site (both
    directions) verdicts for decision curves and NRI. If within-site is USEFUL and
    cross-site NOT USEFUL, the claim is worded **"useful within a site; does not
    transfer"**.
  - **PPG** (allowed by A2-2): within-dataset only, stated.
- *Reason:* fairness-review points (a), (b8) and (b9). The within-site imaging effect is
  already on the record (Phase 9A, +0.192), and the wording should carry it.
- *Effect:* **HARDER.** A within-site USEFUL result now changes how the claim is worded,
  instead of staying a footnote.

**A2-13: The 0.25 g/dL margin**
- *Changes:* nothing in the rule (Amendment 1 item 5 and A2-1 keep Δ = 0.25 g/dL). It
  adds a disclosure.
- *New rule:* recorded openly: **"This margin was set after the Phase 4 sex-alone PPG
  MAE (0.831 g/dL) and the Phase 6.5 imaging results were known."** This sentence must
  appear in the paper.
- *Reason:* fairness-review point (a).
- *Effect:* **NEUTRAL.** A disclosure; no threshold moves.

**A2-14: Check 9 input**
- *Changes:* Amendment 1 item 16 ("INSUFFICIENT_DATA if: there is no sex column and no
  `y_score`, …").
- *New rule:* add an optional column **`y_true_anaemic`** (0/1). Check 9 returns
  INSUFFICIENT_DATA if **neither `y_true_anaemic` nor a sex column** is present, because
  WHO status cannot be derived. The other INSUFFICIENT_DATA conditions of item 16 (fewer
  than 10 anaemic or 10 non-anaemic) stand.
- *Reason:* fairness-review point (b11). With `y_score` present and sex absent, item 16
  let the check run but could not derive WHO status from `y_true`.
- *Effect:* **NEUTRAL.** It concerns the audit tool, not the claim.

**A2-15: Task 1 pre-declaration (reproducibility of the cross-site image CNN, Phase 9A
design)**
- *Changes:* nothing in §1–§9. It adds Task 1, which was not in the plan. It follows
  from the 2026-09-17 RESULTS LOG entry: cross-site CNN predictions reproduced only to
  0.05–0.10 g/dL on the seed average, up to 0.17 per seed, with no cause isolated.
- *New rule:*
  - **Determinism:** `torch.use_deterministic_algorithms(True)`,
    `torch.backends.cudnn.deterministic = True`, `torch.backends.cudnn.benchmark =
    False`, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, fixed Python / NumPy / torch seeds,
    deterministic data order.
  - **Determinism check:** seed 0 run twice must give identical predictions (max abs
    difference ≤ 1e-5 g/dL). If not, it is reported as a failure with its source.
  - **Seeds 0–9** (10 seeds), both directions (Italy → India, India → Italy), otherwise
    identical to Phase 9A.
  - **Report per direction:**
    - counts first: anaemic flagged / anaemic total, non-anaemic correctly cleared /
      total;
    - then MAE, AUROC, sensitivity and specificity as seed mean, SD and min–max;
    - plus subject-bootstrap 95% CIs on the seed-averaged prediction.
  - **VERDICT-CHANGE RULE:** a recorded Phase 9A verdict changes only if the seed-mean
    result crosses a pre-registered threshold on the other side from the recorded
    verdict. The thresholds are the MAE bands (1.0 / 2.0 g/dL) and, for screening,
    sensitivity 0.90, the specificity floor 0.50 and the 0.10 margin. Any change is
    logged as a NEW results-log entry that supersedes (does not overwrite) the old one.
  - **Also in Task 1:** regenerate all reports from the EXISTING saved JSON (no
    retraining) and resolve the two known mismatches:
    - deep-PPG best MAE: 1.107 in the report vs 1.113 in the log;
    - India → Italy MDE: 0.171 in the report vs 0.165 in the log.

    For each, state which value the current code and JSON produce, and log a superseding
    entry. **No PPG model is run.**
- *Reason:* owner decision. The transfer finding leads the paper, so its CNN arm must
  reproduce.
- *Effect:* **NEUTRAL.** Ten deterministic seeds measure the recorded result more
  precisely and favour neither side.

**A2-16: Conditional Phase 10E, external third site (frozen BEFORE any download)**
- *Changes:* nothing in §1–§9. It adds a conditional sub-phase.
- *Dataset:* "Dataset for Non-Invasive Anemia Screening Using Conjunctiva, Palm, and
  Nail-Bed Images", R Girija et al., IEEE DataPort, 2026, doi:10.21227/n7km-nr64.
  Faridabad, India; blood-donation camp; 1,485 participants; laboratory Hb; WHO < 12 g/dL
  used by the authors; reported 166 anaemic / 1,318 non-anaemic; CC BY 4.0; subscriber
  access. **Runs ONLY if the owner obtains legitimate access**; otherwise it is reported
  as a limitation.
- *New rule:* the procedure, in this order:
  1. **Data-integrity audit FIRST**, with the existing harness methods:
     - exact (MD5) and perceptual-hash duplicates within the dataset and against
       Eyes-Defy-Anemia and CP-AnemiC;
     - label sanity: one Hb per participant ID, plausible range, and the anaemic count
       recomputed with the sex-specific WHO thresholds if sex becomes available,
       otherwise with the authors' 12 g/dL rule, stated;
     - image type (full eye vs conjunctiva crop), and whether a conjunctiva region can
       be extracted with the existing segmentation.

     If the audit finds the data unusable (e.g. cross-dataset duplication, no usable
     conjunctiva region), 10E stops and that finding is reported.
  2. Models trained on **ALL Eyes-Defy subjects** (both sites), using the Phase 9A / 10C
     primary model (mean palpebral CIELAB + ridge) and the Task 1 deterministic CNN, are
     **applied UNCHANGED** to the new site.
  3. Report counts first, then sensitivity, specificity, AUROC and MAE with
     subject-bootstrap 95% CIs, at the source operating point. Then 10C-style
     recalibration: (a) 10 + 10 threshold-only; (b) prior-shift with the observed 11.2%
     prevalence.
  4. **Outcome under A2-1 / A2-6 with Δ = 0.10**, against a **prevalence-only
     comparator**. Age and sex are not available on this site, so state that "beyond
     demographics" cannot be tested here, only transfer.
  5. No model may be tuned, retrained or selected using any 10E data except the declared
     recalibration samples.
- *Reason:* owner decision. A third site is the strongest available test of "does not
  transfer". The dataset was found by the owner's literature search on 2026-12-03 and has
  not been downloaded.
- *Effect:* **HARDER** (if run). It adds a third site on which transfer can be shown.

**Tally (A2-1 to A2-16):** EASIER 5 (A2-2, A2-8, A2-9, A2-10, A2-11), HARDER 6 (A2-1,
A2-5, A2-6, A2-7, A2-12, A2-16), NEUTRAL 5 (A2-3, A2-4, A2-13, A2-14, A2-15).

**Compute estimate (INFORMATIONAL, NON-BINDING).** These figures come from
`scripts/benchmark_gpu_timing_phase10.py`, run once on 2026-12-03. The run used labels
replaced by a fixed permutation (seed 12345) and recorded timings only, in
`logs/benchmark_gpu_timing_phase10.json` (gitignored). **Measured:** RTX 4060 Laptop GPU,
driver 621.24, CUDA 12.6, torch 2.14.0+cu126, cuDNN 9.1.0. One 30-epoch fit on one outer
training fold (194 images, 224 px, batch 32, mixed precision, data resident on the GPU)
took:
- ResNet-18: **9.20, 7.58, 7.79 s**; peak VRAM 685 MiB.
- EfficientNet-B0: **38.25, 13.70, 13.27 s**; peak VRAM 1,607 MiB. The first fit includes
  cuDNN warm-up.
- DINOv2 ViT-B/14 embedding pass over all 216 images: **0.84 s**; peak VRAM 893 MiB.
  Loading the weights took 334 s, including a one-off 330 MB download.

The estimates use the steady-state times (7.7 s and 13.5 s per fit) and count work in
*fit-equivalents*: one 30-epoch fit on 194 images. Cost is scaled linearly by training-set
size and by epochs. The assumptions:
- **Main 10A run, per family:** 10 outer folds × (4 grid configurations × 5 inner folds,
  plus 3 outer refits at 30 epochs). That is ≈ 150 fit-equivalents. The inner OOF
  predictions for stacking and the probability conversion reuse the inner fits.
- **Triggered permutation test:** 401 runs (400 permutations plus the recomputed observed
  statistic, A2-9), each 5 outer folds × 15 epochs ≈ 2.2 fit-equivalents. For a
  "+ demographics" variant, add 3 inner folds per outer fold, ≈ 6.7 fit-equivalents per
  run.

| family | main 10A run (local) | triggered test, base | triggered test, + demographics |
| --- | --- | --- | --- |
| ResNet-18 | ≈ 0.3 h | ≈ 1.9 h | ≈ 5.7 h |
| EfficientNet-B0 | ≈ 0.6 h | ≈ 3.4 h | ≈ 10.1 h |
| DINOv2 ViT-S/14, ViT-B/14, CLIP ViT-B/32 + ridge | minutes (one extraction pass each; ridge on CPU) | 1,000 ridge refits: minutes | same |
| colour features + ridge / RF / GBM | CPU minutes | 1,000 permutations: CPU, estimated under a few hours with inner CV | same |
| Task 1 (20 single-site fits + 2 determinism reruns) | minutes | — | — |

**Worst case:** all four fine-tuned comparisons are triggered, ≈ 21 GPU-hours locally,
within reach of the local GPU. A rented GPU (A2-10) should not be needed, on these
figures.

These are **estimates, not measurements of the real pipeline.** They have three known
sources of error:
- `fit_one` moves each batch from the CPU, while the benchmark kept the data on the GPU.
- The deterministic mode of A2-15 can be slower.
- Model selection, bootstrap resampling and I/O are not counted.

Read them as ±2–3×. They bind nothing.

