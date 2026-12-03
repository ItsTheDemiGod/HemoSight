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

**Stopping rule** *[drafted at freeze]*.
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

**Stopping rule** *[drafted at freeze]*. 10B starts only after 10A's report exists. If any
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

**Interpretation rule.** If transfer is recovered, the claim is reworded from **"signal
does not transfer"** to **"requires per-site calibration"**. If not, **"does not
transfer"** stands. Each direction is judged and reported separately.

**Power.** Report power for each comparison, design-based, as in Phase 9D: the minimum
detectable effect at 80% and 90% power, never retrospective power.

**Stopping rule** *[drafted at freeze]*. Exactly n = 10, 20 and 30 with 200 repeats each.
No other n is added after results are seen. A repeat in which recalibration is undefined
(for example, no anaemic subject in the calibration sample) is counted and reported,
never silently redrawn.

## 6. Sub-phase 10D: audit harness check 9

**Candidate check 9: decision curve.** FAIL if net benefit does not exceed the
demographics-only model over the declared range (0.10–0.40).

**Shipping rule.** Check 9 must pass the **same validation protocol as checks 1–8**
before it ships: known verdicts reproduced, injected faults detected, and the
negative-control false-positive rate measured and reported. Until then it is not
registered in `src/hemosight/audit/registry.py`.

**Stopping rule** *[drafted at freeze]*. If check 9 misses a known verdict or an injected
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
2. **The permutation criterion may be unreachable for the expensive families, which
   would make the claim survive by construction.** With selection across ALL families
   inside each permutation, every permutation refits the fine-tuned CNNs (10 folds × 3
   seeds, plus inner CV). Only the cheap-model count (≥ 1,000) is declared. Phase 6.5 ran
   30 CNN permutations, floor 0.032. Under BH across about 18 imaging comparisons the
   smallest BH threshold is 0.05/18 ≈ 0.0028, so the permutation count must be at least
   about 360 before any p can survive correction. A smaller count makes "beats baseline"
   impossible for the CNN families, whatever their real performance.
3. **The selection-aware p and BH answer different questions.** A selection-aware
   permutation (best model across all families picked inside each draw) produces **one**
   p for the selected model. BH "across all family × variant comparisons" needs **one p
   per comparison**. The procedure has to say which p goes into BH.
4. **The bootstrap-CI half of "beats baseline" is not multiplicity-adjusted.** Only the
   p-value is BH-corrected; each 95% CI stays marginal. If the intent is joint control,
   the CI also needs adjusting.
5. **On the PPG arm, "clinically useful" adds nothing.** Sex alone already reaches
   **0.831 g/dL**, under the 1.0 VIABLE line. Any PPG model that beats the baseline is
   therefore automatically "clinically useful", so a model at 0.80 g/dL, 0.03 g/dL
   better than sex, would weaken the claim. If that is not intended, the criterion needs
   a minimum improvement, for example a Phase 9D-style yardstick.
6. **"ResNet-18 (existing)" conflicts with "hyperparameters by inner CV".** Phase 6.5 used
   fixed hyperparameters (30 epochs, 224 px, batch 32), not inner CV. Either it is re-run
   under inner CV, in which case it is no longer the existing result, or it is reused as
   is, in which case it is tuned differently from its comparators.
7. **The existing "+ demographics" construction leaks slightly.** Phase 6.5's "CNN + site
   + sex + age" fits a ridge on out-of-fold CNN predictions using the same outer folds.
   For outer fold k, the stacker's training rows carry OOF predictions from CNNs that were
   trained on fold k's subjects. A nested construction avoids this.

**10B**
8. **Decision curves need a probability, and the models output g/dL.** How predicted Hb
   becomes P(anaemic) is not declared. One option is logistic regression of WHO status on
   predicted Hb and sex, fitted on training folds; another is a residual-distribution
   model. Net benefit depends on that choice.
9. **The decision-curve criterion has undeclared details.**
   - The threshold grid step is not declared.
   - "At least half of the range" could mean contiguous or total.
   - The CIs are pointwise across thresholds.
   - The 0.02 absolute margin is prevalence-dependent: PPG prevalence is 7.1%, so the
     best possible net benefit there is about 0.071, while imaging cross-site target
     prevalences are 72% (India) and 19% (Italy).
   - The survival condition is defined "in a cross-site evaluation", and **the PPG arm has
     no sites**, so the decision-curve survival condition is undefined for PPG.
10. **The Bland–Altman ±1.0 g/dL criterion is much stricter than the VIABLE band it is
    said to match.** For unbiased normal errors, limits of ±1.0 g/dL need an error SD of
    about 0.51, which is an MAE of about 0.41 g/dL. An MAE of exactly 1.0 corresponds to
    limits of about ±2.46 g/dL. So a VIABLE model (say MAE 0.9) fails the criterion as
    written. A stricter usefulness bar makes "claim survives" easier, which tilts this
    test toward confirming the claim. Also, "best model per arm" has no declared selection
    rule.
11. **NRI and calibration have no pass/fail threshold and no interpretation rule.** The
    rule that classifies a subject for the NRI is also not declared. The plug-in rule
    (predicted Hb < WHO threshold) is the one Phase 9A showed is systematically
    insensitive; the 9A operating point is the alternative. For calibration, it is not
    declared whether "slope and intercept per site" is for predicted Hb against observed
    Hb, or for the converted probabilities (issue 8). PPG has one site.

**10C**
12. **The calibration samples hold very few anaemic subjects in one direction.** Italy
    has 23 anaemic of 121. A stratified n = 10 holds about 2 of them and n = 30 about 6.
    A threshold aimed at sensitivity ≥ 0.90 cannot be estimated from 2–6 positives:
    sensitivity moves in steps of 0.5 down to 0.17. Going the other way, India has 27
    non-anaemic subjects, so at n = 30 specificity is evaluated on about 18 of them per
    repeat. The rule that sets the threshold from the calibration sample is not declared.
13. **Under the current wording, recalibration (b) is the same decision rule as (a).** A
    referral decision from a monotone score is "score > t". Logistic recalibration of the
    intercept (or of intercept and positive slope) is a monotone transform, so the ROC is
    unchanged. If (b)'s threshold is then chosen by the same sensitivity rule, it gives
    exactly (a)'s decision. (b) differs only if its threshold is fixed in probability units
    (refer if P ≥ p*), and p* is not declared.
14. **The 2.5th percentile over 200 repeats is not a confidence interval.** It describes
    variation due to which calibration subjects were drawn from one finite site (95 or
    121 subjects, overlapping draws), not sampling uncertainty about the site's population.
    It should be reported under that name.
15. **The source-site model is not named.** "Train on the source site as in Phase 9A" does
    not say which model: Phase 9A evaluated both the image CNN and the mean-CIELAB ridge
    cross-site.

**10D**
16. **The audit input contract cannot carry what check 9 needs.** The contract is
    `subject_id, y_true, y_pred` plus optional columns, with predictions in g/dL. It has
    no probability column and no demographics-only predictions. Check 9 would need
    issue 8's conversion rule built in, and would need to fit its own demographics-only
    model, as check 3 does.
17. **No ceiling is declared for the negative-control false-positive rate** that check 9
    must stay under to ship. Checks 1–8 together recorded 6 of 160 (3.75%).

## 9. Amendment log

*Empty at freeze. Each entry: date, the value before, the value after, the reason, the
DECISION LOG entry, and whether any Phase 10 result existed at the time.*
