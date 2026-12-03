# CLAUDE.md — HemoSight

**This document governs all work in this repository.** It is the source of truth for
scope, claims, constraints, and sequencing. Read it fully before starting any task.
If a request conflicts with this document, say so before acting.

**The evidentiary record — every DECISION LOG entry, every RESULTS LOG entry, every
superseded claim and every correction — lives in `docs/archive/`.** See THE ARCHIVE
below. Nothing was summarised away in moving it.

**A reader arriving cold, or looking for a file the phase plan cites by an old name,
starts at `docs/CODE_MAP.md`** — the directory map, the audit checks table, the
headline-result-to-script table, and the rename mapping from the 2026-09-25
rename/documentation pass.

---

## CURRENT STATE

*Updated 2026-12-03. This section is the one-screen answer to "where is the
project?". The evidence behind every statement here is in `docs/archive/`.*
Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §CURRENT STATE.

**Active phase: none — next: 10C. The project is RE-OPENED (2026-12-03) for Phase 10;
Task 1 closed 2026-12-04.** Phase 10, *clinical-utility fortification*, makes the central
claim "statistically real but clinically useless" independent of any one model and of
MAE alone. **10.0 Groundwork, Amendment 1 and Amendment 2 (the final amendment) are
complete, and so is Task 1 (reproducibility); 10C is next and has not started.**
Pre-declared deviations D1–D10 are in **`docs/DEVIATIONS_PHASE10.md`**, committed
before any Phase 10 training. Every Phase 10
threshold is frozen in **`docs/PREREG_PHASE10.md`**, committed before any Phase 10
analysis code existed; §9 holds Amendment 1 (the 17 freeze issues) and Amendment 2,
after which problems are reported as dated DEVIATIONS, never as amendments. This supersedes the
earlier "nothing further should be built" position by the owner's decision (DECISION
LOG 2026-12-03). Phases 0–9F remain closed and unchanged. Flutter (original-plan
Phase 10) remains 🔴 SUPERSEDED. *(The words "Active phase: none" are asserted by
`tests/test_docs.py::test_closed_phase_predeclarations_are_not_inline`. The session
that starts 10C must amend that test and this line together.)*

**Paper direction (owner decision, 2026-12-03; DECISION LOG "Paper direction set").** The
target is a journal paper.
- **Working title (PROVISIONAL, final only after 10C):** "Smartphone and PPG anaemia
  screening adds little beyond age, sex and site, and fails across hospitals."
- **It leads with two findings:** (1) demographic baselines match or beat the models;
  (2) the models do not transfer across sites. The audit harness is supporting material.
  The physics/sclera work (Phases 2–3.5) is background only.
- **DO NOT:** no more physics work; no new PPG experiments (no new PPG model training);
  no expansion of the literature audit; no Flutter app.
- **Wording rule (Amendment 2, A2-1):** "adds little" and "does not transfer" may be
  stated only for NOT USEFUL outcomes; INCONCLUSIVE is reported as "underpowered; cannot
  rule out a useful effect".

| | |
| --- | --- |
| Phases complete | 0, 1, 1.5, 2, 2.5, 3 (closed at gate), 3.5 (closed at gate), 4, 4.5, 5, 6, 6.5, 7, 8A, 8B, 9A, 9B, 9C, 9D, 9E, 9F |
| Phase 10 (opened 2026-12-03) | 10.0 Groundwork ✅; 10.0a Amendment 1 ✅ (all 17 §8 issues resolved, `docs/PREREG_PHASE10.md` §9); 10.0b Amendment 2 ✅ (final); Task 1 reproducibility ✅ (2026-12-04). **10C, 10A, 10C add-on, 10B, external re-implementation audit, 10D, 10E (conditional): not started.** Thresholds in `docs/PREREG_PHASE10.md` |
| Next | **Next: 10C cross-site recalibration.** |
| Task 1 (Phase 10, 2026-12-04) | Cross-site CNN **reproduces bit-exactly** (seed re-run diff 0.0) over 10 deterministic seeds. Italy→India **flags 30 of 68 anaemic, clears 25 of 27**; India→Italy **flags 22 of 23, clears 39 of 98**; both NOT USEFUL, unchanged. Seed-to-seed MAE spread 0.47 / 0.67 g/dL (`reports/phase10_task1_reproducibility.md`) |
| Open plan items | **9**: Phase 10's revised task list (section 6), 10E conditional on data access. In phases 0–9F every unticked box is 🔴 SUPERSEDED or ⛔ BLOCKED; the gate or blocker is in its phase's summary |
| Imaging arm | 🔴 **CLOSED, FINAL**: four representations refuted, each with a measured mechanism. Phase 9A: within site the image beats site+sex+age (+0.192 specificity at matched sensitivity, CI [+0.114, +0.276]); cross-site it **flags 27 of 68 anaemic subjects and misses 41** (sensitivity 0.397, 95% CI [0.278, 0.514]). Not deployable, for the cross-site reason |
| PPG arm | 🔴 **NOT VIABLE**: negative R²; sex alone beats it by 30%. As a screening task NNS is 15.8 vs 14.0 for referring everybody |
| Conventional CNN baseline (§3) | ✅ ResNet-18, Phase 6.5: MAE 1.301, MARGINAL; site + sex + age alone 1.273 |
| Shipped software | **HemoSight Audit**: `src/hemosight/audit/` (eight checks + registry) and `app/` |
| The benchmark nothing beat | **sex alone, MAE 0.831 g/dL** (PPG); on the imaging screening task, **site + sex + age**, AUROC 0.816 |
| The one positive claim | raw-PPG spectrogram CNN, z = −4.96, empirical p ≤ 0.0041 (a **floor**, not a measurement), and clinically useless: ~0.05 g/dL better than a constant |
| Gate result (Phase 9C) | point estimate 3.893 g/dL; **median 4.67, 95% [2.37, 8.02]** over the parameter prior, so the refutation is **ROBUST**. The studio 1.040 is **FRAGILE**: 95% [0.60, 4.90] (`reports/phase9c_uncertainty.md`) |
| Guided-capture gap (Phase 9E) | **named, not closed**, and not measurable here. Interpolated 1.450 dE2000 → 1.44 g/dL MARGINAL, 95% [0.83, 5.73]; VIABLE needs < 0.986 dE2000, below the best measured condition (`reports/phase9e_boundaries.md`) |
| Power (Phase 9D) | the two regression arms are ADEQUATELY POWERED (MDE 0.18 and 0.14 g/dL vs a 1.0 g/dL yardstick). Within-site screening, both cross-site directions (italy→india MDE 0.314 on 27 non-anaemic) and PPG AUROC are UNDERPOWERED (`reports/phase9d_power.md`) |
| Required n (Phase 9E) | italy→india 27 non-anaemic now; **266 on the 1/√n reference, 778 on the measured slope**. Size against the larger |
| Literature (Phase 9B) | 7 full texts read, 12 identified; demographic baseline reported by 0 of 7. A convenience sample; the claim was narrowed |

**The write-up.** A fresh write-up will be produced later. **The old paper draft PDF
will NOT be used** and is not a source for any claim. It is not in this repository;
the drafts sit outside it, in the sibling `HemoSight project/` folder.

**Three things the write-up must not do** (Phase 9E language pass, 2026-09-21).
**(i)** Quote a cross-site **rate** bare. The counts are bulletproof and lead — *27 of 68
anaemic subjects flagged, 41 missed* — and any rate carries its interval (sensitivity
0.397 [0.278, 0.514]; specificity 0.418 [0.323, 0.516] the other way). The verdict is
unchanged; only the precision claimed for the magnitude is.
**(ii)** State an **underpowered null as an absence**. Say *no specificity gain of 0.10
or larger was detected, and the design could have detected 0.116*. The PPG AUROC
comparison (MDE 0.270 on 18 anaemic subjects) is uninformative alone and **nothing may
lean on it**; that arm rests on its MAE and NNS. **The two regression arms are
ADEQUATELY POWERED (MDE 0.181 and 0.137 g/dL against a 1.0 g/dL band) and keep their
full strength — hedging them is the same error in the other direction.**
**(iii)** Quote the **studio 1.040 without its interval** — 95% [0.60, 4.90], spanning
all three bands. The "within 8% of viable" reading holds only at the nominal parameters.

**And one it must not repeat.** Phase 9A retired the phrase "moves no
clinical threshold" (`docs/archive/corrections.md` §8). Within site the image does
move a referral threshold; what fails is transfer to another site. If any future
imaging work is ever started, it should begin from **three mean palpebral CIELAB
numbers**, which match the CNN on AUROC and beat it on specificity — not from a CNN.

**Before adding anything to this file, read the WORKING PROTOCOL (section 9).** New
decisions, results and corrections go to `docs/archive/`, not here.

## THE ARCHIVE

**The project's evidentiary record lives in `docs/archive/`.** It was moved there on
2026-09-17, when this file reached 233,820 characters and was being truncated on
load — which meant sessions were silently reading a partial record. The split moved
text; it changed none. The pre-split file is recoverable from the git tag
`pre-claude-md-split` (commit `715096a`).

| file | what is in it |
| --- | --- |
| `docs/archive/decision_log.md` | **Section 7, DECISION LOG** — the 81 entries that stood in this file, 2026-09-10 to 2026-09-13, in date order, verbatim, plus everything appended since. Every design decision, deviation and changed assumption. |
| `docs/archive/results_log.md` | **Section 8, RESULTS LOG** — the 48 entries that stood in this file, in date order, verbatim, plus everything appended since. Every metric produced, including failures and negative results. |
| `docs/archive/superseded_claims.md` | Every original claim wording retained under a refuted or superseded banner (N1 headline, N1 pre-restructure, N2 justification, N5 method), plus a register of the 10 other superseded banners and where each is retained. |
| `docs/archive/corrections.md` | All 7 standalone correction entries verbatim, each with the entry it corrects, plus a register of 9 in-place correction banners. |
| `docs/archive/predeclarations.md` | **Every pre-declaration this project made, verbatim** — all 10 threshold-and-gate blocks, in phase order, moved out of section 6 on 2026-09-21 under section 9's pre-declaration rule. Section 6 keeps each heading, a one-line summary and a pointer. **Moving them does not weaken them:** what makes a declaration a *pre*-declaration is that it was committed before the run, and git records that permanently. |
| `docs/archive/CLAUDE_phases_0-9_detail.md` | **The long-form text CLAUDE.md carried for phases 0–9 until 2026-12-03**, verbatim: every phase block with its task-by-task annotations, the full CURRENT STATE and section 2 narrative, section 4's Phase 1 detail, the old section 5, and the 2026-12-03 Session Log. Section 6 keeps each phase's checkboxes, a short summary and a `§` pointer into it. |
| `docs/archive/README.md` | The index, the split's verification numbers, and the append rules. |

`superseded_claims.md` and `corrections.md` are **cross-cutting collections**: every
block in them also stands in its original place, in this file's section 2 or in the
decision log. Neither file is the only copy of anything.
*(Since 2026-12-03, N1's original wording no longer stands in section 2; its copies are
`superseded_claims.md` and `CLAUDE_phases_0-9_detail.md`.)*

Section 7 and section 8 below are stubs that point into the archive. The section
numbering is unchanged, so existing references elsewhere in the repository —
`reports/*.md` cite "section 8 RESULTS LOG" and "DECISION LOG 2026-09-11" — still
resolve.

---

## 1. PROJECT IDENTITY

HemoSight is a non-invasive anemia screening system that estimates blood hemoglobin
from ordinary photographs (palpebral conjunctiva, palm, fingernail) and optionally
fingertip PPG. It is a **research project first and a deployable product second**.
Web application first, Flutter mobile app second.

### The core scientific bet

Treat the photograph as a **SPECTROSCOPIC MEASUREMENT, not as pixels for a CNN**.
Recover a reflectance spectrum from RGB, unmix it into chromophore concentrations
(hemoglobin, oxyhemoglobin, melanin), and report hemoglobin in g/dL with a calibrated
uncertainty interval.

Every design decision is answerable to that bet. If a proposed step cannot be traced
back to a physical quantity, it needs justification in the DECISION LOG (`docs/archive/decision_log.md`).

---

## 2. THE NOVELTY CLAIMS

These drive every design decision.

> **Revised 2026-09-11 (Phase 1.5).** N1 was split into three sub-claims, N2's
> justification was corrected, N5 was rebuilt without SCIN, and N6 was scoped to what
> the data actually supports. The **original wording of every changed claim is preserved
> verbatim in the DECISION LOG (`docs/archive/decision_log.md`)** — nothing was deleted. Each revision cites the Phase 1
> finding that forced it.

### CLAIM HIERARCHY (restructured 2026-09-11 after Phase 2.5 refuted N1)

| rank | claim | status |
| --- | --- | --- |
| ~~**CO-PRIMARY (imaging arm)**~~ | N3 + N4 from photographs | 🔴 **CLOSED, FINAL (Phase 3.5)** — four approaches refuted, each with a mechanism. **Phase 9A (screening reframe) WEAKENED this within site and CONFIRMED it cross-site**: the image does move a referral threshold within site; it collapses across sites |
| ~~**CO-PRIMARY (PPG arm)**~~ | N3 + N4 from four-wavelength PPG | 🔴 **NOT VIABLE (Phase 4)** — negative R², loses to the population mean; sex alone beats it by 30% |
| **SECONDARY** | **N1** — as a **negative result plus a practical recommendation** | REFUTED as a method; the diagnosis stands |
| supporting | **N2** — Monte Carlo forward model | unchanged in substance (Phase 3) |
| supporting | **N5** — mechanistic fairness audit | unchanged in substance |
| supporting | **N6** — multimodal fusion, scoped | unchanged in substance |

> ## 🔴 FINAL STATUS — EVERY REPRESENTATION TESTED (2026-09-11, after Phase 4.5; rows 7–10 added later)
>
> **Both modalities have been tested to pre-declared gates. Neither yields a usable
> haemoglobin estimator.**
>
> | # | modality | representation | phase | verdict | key number |
> | --- | --- | --- | --- | --- | --- |
> | 1 | Imaging | Sclera as absolute white reference | 2 | **REFUTED** | loses to grey-world, p~3e-8 |
> | 2 | Imaging | Corneal specular highlight | 2.5 | **REFUTED** | no better than sclera, p=0.29 |
> | 3 | Imaging | Absolute colorimetric Hb inversion | 3 | **NOT RECOVERABLE** | signal 0.45 (sim) / **0.84** (measured, CI 0.57-1.17) vs 3.9 dE2000 noise = 4.7x *(corrected 2026-09-12; was "0.45-0.70")*; gate MAE **3.893 g/dL, 95% [2.37, 8.02]** over the parameter prior — **ROBUST** (Phase 9C) |
> | 4 | Imaging | Illuminant-free within-image ratio | 3.5 | **REFUTED** | reference within/between = 1.447 |
> | 5 | PPG | AC/DC + ratio-of-ratios features | 4 | **NOT VIABLE** | R² **-0.025**; permutation **p=0.978** |
> | 6 | PPG | Raw waveform, 3 deep architectures | 4.5 | **NOT VIABLE** | best MAE 1.113; **sex alone 0.831** |
> | 7 | Imaging | **Conventional CNN baseline** (ResNet-18, Eyes-Defy, the §3 comparison arm) | 6.5 | **MARGINAL** | MAE 1.301; site+sex+age alone 1.273; image adds +0.08; cross-site italy_to_india 1.96, india_to_italy 1.99 |
> | 8 | Imaging | **Controlled capture** (studio residual 1.06 dE2000 vs 3.94 uncontrolled) | 7 | **MARGINAL**, and **FRAGILE** under parameter uncertainty (Phase 9C) | gate MAE 1.04 g/dL at the measured studio residual, **95% [0.60, 4.90] over the parameter prior — spanning VIABLE, MARGINAL and NOT RECOVERABLE**; VIABLE needs < 0.99; Eyes-Defy (fixed LED) colour model 1.34 - refutation restated in two parts |
> | 9 | Both | **The SCREENING reframe** — the same models re-scored as a referral decision, not a g/dL estimate | 9A | **imaging WEAKENED within site, CONFIRMED cross-site; PPG CONFIRMED** | within site the image beats site+sex+age by **+0.192 specificity at matched sensitivity, CI [+0.114,+0.276]** (mean-CIELAB) — margin cleared; cross-site it **flags 27 of 68 anaemic subjects and misses 41** (sensitivity 0.397, 95% CI [0.278, 0.514]). PPG: AUROC diff **−0.000, CI [−0.195,+0.189]** — but that comparison's MDE is 0.270 on 18 anaemic subjects, so **the PPG verdict rests on MAE and NNS 15.8 vs 14.0 for referring everybody**, not on AUROC |
> | 10 | Imaging | **Guided capture** — one phone, one session, a framing overlay and a quality gate | 9E | ⚪ **NOT MEASURED, and not measurable here** | the regime a deployed app actually uses, bracketed by the measured 1.981 and 1.062 dE2000. **Interpolated** at 1.450 → 1.44 g/dL MARGINAL, **95% [0.83, 5.73]** over the prior. VIABLE needs < 0.986, below the best measured condition in the project. A **named boundary**, not an open task |
>
> **Standing rules for the write-up, each from a recorded phase or correction:**
> - **Phases 9A–9E** set the write-up rules stated once in CURRENT STATE. Two more: "CLOSED, FINAL" is a decision not to build further, not a claim that the image carries no decision-relevant information (within site it cuts referrals from 0.634 to 0.519 at ~0.90 detection; `docs/archive/corrections.md` §8). And melanin ranks 3rd at the gate residual and 1st at the studio residual (Phase 9C); its +9.6 g/dL result belongs to the *mismatch* setting.
> - **The strongest within-site screening model is not the CNN**: three mean palpebral CIELAB numbers plus a ridge match it on AUROC (0.874 vs 0.875) and beat it on specificity at matched sensitivity (0.752 vs 0.656).
> - **The one positive claim** (raw-PPG spectrogram CNN, empirical p ≤ 0.0041 at n = 240, a floor; z = −4.96; 11.9× the seed SD) is real and clinically useless. Writing "deep learning found nothing" would be false; writing "deep learning worked" would be far more false.
>
> **The project's contribution is the body of negative results and their mechanisms** —
> six refutations, thresholds declared before every experiment, cross-device and
> cross-subject validation throughout, and a demographic baseline that exposes how
> easily an apparently working estimator is really a sex classifier. That last point
> alone is a contribution to ~~a literature that frequently omits it~~ *(wording
> **narrowed 2026-09-20**, Phase 9B: none of the **seven** anaemia-estimation papers whose
> full text this project read reports a demographics-only baseline — a statement about
> those seven, from a convenience sample, not about the field; original wording kept in
> `docs/archive/superseded_claims.md` §6)*.

**In one line each:** the PPG arm was promoted to co-primary in
Phase 3.5 because contact PPG has no ambient illuminant to estimate, so the Phase 3 failure
does not apply to it; the headline moved off N1 because two endogenous ocular references
both lost to grey-world; and N1's surviving contribution is that negative result plus the
recommendation **grey-world on a tight periocular crop** (6.076 → 3.935 ΔE2000 at 25% FOV). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Section 2: claim hierarchy and final status.

> ⚠️ **The Phase 2 diagnosis is INCOMPLETE and must not be presented as settled.**
> Phase 2 attributed the sclera's failure to inter-individual reflectance variance.
> Phase 2.5 then removed that term entirely by using a specular reference — and the
> result did not improve: **specular vs sclera p = 0.29, no significant difference.**
> Inter-individual reflectance variance is therefore **not the sole limiting factor**.
> Something else contributes and has not been identified. Any write-up must say so.

### N1 — Calibration-free spectral super-resolution (~~THE HEADLINE CLAIM~~ — **REFUTED**)

> 🔴 **REFUTED 2026-09-11 (Phase 2.5).** Neither endogenous ocular reference beats grey-world (grey-world 6.076 dE2000, sclera 7.427, specular 7.821; specular vs sclera p = 0.29). The contribution is the **diagnosis**, not the method; downstream normalisation is grey-world on a tight periocular crop. The original claim wording is retained verbatim in `docs/archive/superseded_claims.md`. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Section 2: N1.

**N1a — Illuminant estimation accuracy across sensors.**
Validated on `nus8`: 6 cameras, 1,265 images, ground-truth illuminants.
*Metric:* angular error and ΔE2000 against the colorchecker-derived illuminant.
The colorchecker must be masked out of the input using `cc_coords`, or the answer leaks
into the estimate.

**N1b — The sclera is a valid endogenous white reference across devices and lighting.**
Validated on `MOBIUS` (3 phones × 3 lighting conditions × 100 subjects) and `SBVPI`.
**No haemoglobin labels are required for this test**, which is why it can use the only
datasets that have real device diversity.
*Protocol — self-consistency.* For one subject, images captured under different phones
and lighting conditions depict the same tissue, so a valid white reference should make
their corrected colour agree. Report the **ΔE2000 spread across conditions, per subject,
before versus after sclera-referenced correction**, on conjunctival/scleral colour.
*Controls:* grey-world, white-patch, and a no-correction baseline. The claim holds only
if sclera-referenced correction reduces spread by more than those.

**N1c — Sclera-referenced correction improves haemoglobin estimation end to end.**
Validated on **Eyes-Defy-Anemia only**.
*Metric:* Hb MAE, bias, and Bland-Altman limits, with and without the correction.
**Hard limitation, to be stated in every claim built on N1c: 218 subjects, 2 sites, and
2 regional variants of a single Samsung Galaxy S6 (`SM-G920F`, `SM-G920I`). No severe
cases (minimum 7.0 g/dL).** N1c is the narrowest of the three and must never be reported
without those numbers attached.

### N2 — Monte Carlo forward model of layered eyelid tissue

Generates synthetic reflectance spectra across Hb 4-18 g/dL, oxygenation, blood volume
fraction, layer thickness and melanin; projected through camera spectral sensitivity
curves and illuminant SPDs to synthetic RGB. Train on simulation, test on real.

**Justification (corrected 2026-09-11).** The only real severe-anemia cases available
(n=48, single site) carry mutually contradictory haemoglobin labels, as established in
Phase 1. The Monte Carlo forward model is therefore the only source of reliably
labelled severe anemia in this project. **Its purpose is label trustworthiness, not
merely data quantity.**

### N3 — Physical interpretability

Output hemoglobin concentration in g/dL and oxygenation, not a class probability.
Explanations are chromophore concentration maps, not saliency heatmaps.

### N4 — Conformal prediction with selective abstention over a physical quantity

Three-state output: screen negative / screen positive-refer / cannot decide. Spectral
reconstruction residual provides a principled non-conformity signal.

### N5 — Mechanistic fairness audit

Report performance stratified by skin tone and source device, and DECOMPOSE any gap
into melanin absorption versus illuminant estimation error.

**Method (rebuilt 2026-09-11, SCIN removed).**

- **Skin tone:** estimated by **Individual Typology Angle (ITA)**, computed in closed
  form from CIELAB on periocular skin regions, applied to **N1-calibrated images**.
  Reusing the N1 pipeline is what makes the decomposition *mechanistic* rather than
  descriptive: the same illuminant estimate that N1 produces is what makes ITA
  comparable across captures.
- **Population axis:** the India versus Italy sites within Eyes-Defy-Anemia.
- **Device axis:** MOBIUS, 3 phones × 3 lighting conditions.
- **Decomposition:** melanin versus illuminant-estimation error, testable in simulation
  (N2) where melanin is known by construction.

**Limitations, to be carried verbatim into the paper:** *there are no ground-truth skin
tone labels in this project; ITA is a proxy, not a measurement; and the tone axis is
confounded with site.*

### N6 — Multimodal fusion with graceful degradation

Conjunctiva, palm, nail and PPG are all measurements of the same molecule through
different optical paths. Fuse into one physical estimate. Train with modality dropout so
missing or low-quality inputs degrade gracefully rather than failing.

**Scope (fixed 2026-09-11). These are limits, not open problems to be solved later.**

- **Real multimodal fusion is conjunctiva + nail, CLASSIFICATION ONLY, never
  regression.** The ~454 participants with paired body sites come from the Ghana pool,
  which is BINARY-LABEL-ONLY (see N2's justification and the DECISION LOG (`docs/archive/decision_log.md`)). No fused,
  calibrated Hb estimate in g/dL can be validated on paired modalities.
- **Image + PPG fusion is simulation-only, permanently.** `Hb_PPG_Dataset` shares no
  participants with any image dataset and never will, because no new data will be
  collected. Any image+PPG result is a simulation result and must be labelled as one.

---

## 3. HARD CONSTRAINTS

These are not negotiable and not subject to convenience.

- **Public datasets ONLY. No new data will ever be collected. No human subjects.**
- **All evaluation is retrospective. The project must NEVER claim clinical validation.
  All user-facing output must be framed as screening, not diagnosis.**
- **Cross-site and cross-device generalization must be reported honestly, including
  negative results. Single-site accuracy numbers are considered worthless.**
- **A conventional CNN baseline must be built and maintained as the comparison arm for
  every claim.**

### Operating rules that follow from the constraints

- `data/raw/` is **READ-ONLY**. Never write, rename, move or delete inside it. All
  derived data goes to `data/interim/`, `data/processed/` or `data/synthetic/`.
- Splits are **patient-level and site-aware**, never image-level. An image-level split
  on these datasets is a leak, because subjects contribute multiple images.
- No result is reportable until it has been produced on a held-out site or device.
- Negative results are recorded in the RESULTS LOG (`docs/archive/results_log.md`) with the same weight as positive ones.

---

## 4. DATASET INVENTORY

All under `data/raw/`. **Audited 2026-09-11**; full detail in `reports/phase1_data_audit.md`
and `reports/phase1_summary.md`.

| Folder | What it is | Role |
| --- | --- | --- |
| `nus8` | NUS 8-camera color constancy benchmark. Linear PNGs, colorchecker masks, ground-truth illuminant `.mat` per camera. | Validates N1 |
| `SBVPI` | High-resolution periocular sclera segmentation dataset. No Hb labels. | Sclera segmentation |
| `MOBIUS` | Mobile sclera segmentation. **3 phones × 3 lighting × 100 subjects**, recoverable from filenames. No Hb. | **N1b** and N5 device axis |
| `CP-AnemiC dataset` | Conjunctival pallor, Ghana, children 6–60 months. Hb present but **REJECTED** (Phase 1.5). Contained inside the Ghana conjunctiva set. The audit used **Version 1**; Version 2 (Mendeley, Sept 2026) was later removed at the authors' request. | Binary label only |
| `Application of Machine Learning ... Conjunctiva image Dataset from Ghana` | Ghana conjunctiva (Mendeley `nt7r8hv2pz`). Superset of CP-AnemiC. No Hb. | Binary label only |
| `Detection of Anemia using Colour of the Fingernails Image Datasets from Ghana` | Ghana fingernails (Mendeley `2xx4j3kjg2`). Shares a participant roster with the conjunctiva set. No Hb. | Nail modality (N6), binary only |
| `dataset anemia` | **CONFIRMED Eyes-Defy-Anemia** (Phase 1). 218 subjects across India (95) and Italy (123); full photographs plus palpebral/forniceal masks; Hb in per-site `.xlsx`. | Conjunctiva, the ONLY cross-site Hb data (N1) |
| `Hb_PPG_Dataset` | 252 subjects, four-wavelength PPG (660/730/850/940 nm), 200 Hz, 60 s, venous-blood Hb reference via HemoCue. CSV per subject plus `subject information.xlsx`. | PPG modality (N6) |
| ~~Eyes-Defy-Anemia (expected separately)~~ | Present on disk as `dataset anemia`; see the row above. No separate folder exists. | — |

**DELETED 2026-09-11:** `scin-main` was removed from `data/raw/` in Phase 1.5. It held
no data (5 documentation files), and SCIN is dermatology imagery with no conjunctiva, no
Hb and no participant overlap, so its skin-tone labels could not be attached to any
subject here. N5 no longer depends on it. Recoverable from
`github.com/google-research-datasets/scin` if ever needed.

### 🔴 KNOWN RISK — participant overlap (highest-priority Phase 1 item)

**VERDICT (2026-09-11): CONFIRMED AND WORSE THAN FEARED.** CP-AnemiC is largely
*contained inside* the Ghana conjunctiva set (419 shared MD5 hashes; 87.3% of CP-AnemiC
files byte-identical to a Ghana file). They are permanently **one site**: no paper text,
figure or table may describe them as independent, and no split may place one in train
and the other in test. CP-AnemiC's Hb labels also conflict on its duplicated images.
Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Section 4: known risk.

### Phase 1 findings (2026-09-11) — these SUPERSEDE the scaffold-time guesses

`dataset anemia` **is** Eyes-Defy-Anemia (218 subjects, India 95 + Italy 123). `nus8` has
**six** extracted cameras and 1,265 images, so say "six sensors", not eight
(SamsungNX2000's ground truth is read via `paths.resolve_nus8_gt()`). CP-AnemiC and Ghana
conjunctiva images are pre-segmented cutouts with **no sclera**. The Ghana conjunctiva and
fingernail sets share a roster (~454 paired subjects, binary labels only). MOBIUS is
3 phones × 3 lighting × 100 subjects; SBVPI and MOBIUS carry no Hb. `scin-main` held no
data and was deleted. See `reports/phase1_data_audit.md` and
`reports/phase1_summary.md`. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Section 4: Phase 1 findings.

## 5. TECH STACK

- **Core:** Python 3.12, PyTorch, NumPy, SciPy, scikit-learn, OpenCV, rawpy, pandas,
  matplotlib, colour-science
- **Backend:** FastAPI. Database: SQLite for development, PostgreSQL-ready.
- **Frontend:** React + TypeScript + Vite, Tailwind CSS, Framer Motion for animation,
  GSAP + ScrollTrigger (lazy-loaded, motion-on only) for the scroll sequences. Target a
  polished, modern, animated interface. *(Corrected 2026-12-03: Three.js /
  react-three-fiber were listed here but never installed, and GSAP, which is used,
  was missing; see `app/frontend/package.json`.)*
- **Mobile (later phase):** Flutter, located at `C:\src\flutter` (original-plan Phase 10, 🔴 SUPERSEDED; nothing built)
- **Experiment tracking:** local, file-based. No cloud services requiring accounts.
- **Platform:** Windows. Use Windows-compatible paths and commands throughout.
- **GPU:** NVIDIA GeForce RTX 4060 Laptop GPU, **8 GB VRAM** (8188 MiB), driver 621.24 *(610.62 when first recorded; updated 2026-12-03)*.
  PyTorch must be installed from the CUDA index
  (`--index-url https://download.pytorch.org/whl/cu126`); the default PyPI index
  serves a CPU-only wheel on Windows and must never be used here.
  **The 8 GB ceiling is a design constraint, not a footnote.** It caps batch size
  and backbone choice in Phase 5 (CNN baseline) and Phase 8 (multimodal fusion,
  where several modality encoders may be resident at once). Plan for gradient
  accumulation and mixed precision rather than discovering the limit at train time.

---
- **Folders not described elsewhere:** `graphify-out/` (tracked code-graph output), `logs/`
  (gitignored), `notebooks/` (empty), `src/hemosight/audit/checks/` (empty; the eight
  checks are `src/hemosight/audit/check1_*.py` to `check8_*.py`).

## 6. PHASE PLAN

Every task starts unchecked. Tick a checkbox only when the task is actually complete
and its output exists on disk.

> **Legend for unticked boxes.** `🔴 SUPERSEDED —` not to be done: a pre-declared gate
> that preceded it failed, cited in the phase summary. `⛔ BLOCKED —` cannot be done here.
> `🟡 OUTSTANDING —` genuinely still to do. Each phase below keeps every checkbox with its
> tick state and task wording, a short summary, and a `§` pointer to its full original text
> (task-by-task annotations, rationale, superseded plan text). The phase-by-phase status
> table (STATE AT A GLANCE, audit 2026-09-12) is archived with it. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Section 6: state at a glance.
>
> **Open work: Phase 10, sub-phases 10A–10D (opened 2026-12-03),** with thresholds frozen in
> `docs/PREREG_PHASE10.md`. The write-up follows Phase 10. Phases 0–9F have no open work.
>
> ⚠️ **The write-up must carry the Phase 9A correction**: the imaging arm's refutation is
> about **cross-site transfer**, not about the absence of a within-site screening effect.

### Phase 0: Scaffold

✅ Scaffold built: repo layout, `pyproject.toml`, venv, git. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 0.

- [x] Create the repository directory structure
- [x] Write `pyproject.toml` pinning Python 3.12 and the core dependencies
- [x] Write `.gitignore` excluding `data/`, caches, model artefacts and `node_modules`
- [x] Write `README.md` pointing to CLAUDE.md as the source of truth
- [x] Write this CLAUDE.md with claims, constraints, inventory, phase plan and logs
- [x] Create and populate the Python virtual environment
- [x] Verify the environment imports the package and passes the smoke test
- [x] Initialise the git repository and make the first commit *(everything is committed; the 2026-09-12 note that Phase 4 onward was uncommitted is stale, corrected 2026-12-03, tree clean at `6dc96cc`)*

### Phase 1: Data audit, manifests, overlap check, patient-level splits

✅ Every dataset inventoried, manifests and the tidy `labels` table built, patient-level site-aware splits frozen in `data/interim/splits/`. CP-AnemiC sits inside the Ghana conjunctiva set (one site); `dataset anemia` is Eyes-Defy-Anemia (`reports/phase1_data_audit.md`, `reports/phase1_summary.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 1.

- [x] Inventory every dataset: file counts, formats, resolutions, colour encoding, EXIF and device metadata
- [x] Identify the contents of `dataset anemia` and confirm or refute that it is Eyes-Defy-Anemia
- [x] Parse every Hb label source into one tidy `labels` table (subject, site, Hb g/dL, age, sex, device, modality)
- [x] Build a per-dataset image manifest in `data/interim/manifests/` with a stable subject ID and provenance for every file
- [x] **Run the CP-AnemiC / Ghana-conjunctiva overlap check** (perceptual hashing, EXIF timestamps, filename structure, subject metadata) and log the verdict
- [x] Define and freeze patient-level, site-aware train/calibration/test splits; write them to `data/interim/splits/`
- [x] Characterise label distributions per site: Hb range, anemia prevalence, severe-anemia count, class balance
- [x] Record dataset licences and redistribution terms; confirm no data is committed to git

### Phase 1.5: Remediation of the Phase 1 findings

✅ N1 split into N1a/N1b/N1c; Ghana Hb labels arbitrated and rejected (`hb_label_trusted`); N2's justification corrected; N5 rebuilt on ITA and SCIN deleted; N6 scoped (`reports/phase1_5_remediation.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 1.5.

- [x] Restructure N1 into N1a (sensor accuracy), N1b (sclera as white reference), N1c (end-to-end Hb)
- [x] Search exhaustively for uncropped / full-eye originals and record the result conclusively
- [x] Arbitrate the Ghana-pool haemoglobin labels and implement `hb_label_trusted` as a hard manifest flag
- [x] Correct N2's justification from "no public dataset contains severe anemia" to the label-trustworthiness argument
- [x] Rebuild N5 without SCIN: ITA on N1-calibrated periocular skin; delete `data/raw/scin-main`
- [x] Fix the figures licence exposure: gitignore `reports/figures/`, untrack it, document regeneration
- [x] Fix N6's scope: conjunctiva+nail classification only; image+PPG simulation-only, permanently
- [x] Write `reports/phase1_5_remediation.md` and update the "CANNOT support" list

### Phase 2: Sclera segmentation and illuminant estimation (N1)

✅ N1 **REFUTED**: the sclera as a white reference loses to grey-world (p ~3e-8) on the MOBIUS held-out-iris protocol; grey-world on a tight periocular crop is the normalisation adopted (`reports/phase2_calibration.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 2.

- [x] Build loaders for SBVPI and MOBIUS with their segmentation masks
- [x] Train or adapt a sclera segmentation model; report IoU on SBVPI and on MOBIUS separately
- [x] Implement sclera-as-white-reference illuminant estimation from a segmented region
- [x] Validate illuminant estimation on `nus8` against ground-truth illuminants (angular error), per camera
- [x] Compare against standard colour-constancy baselines (grey-world, max-RGB, grey-edge) on the same split
- [x] Quantify sensitivity to mask error, specular highlights, scleral yellowing and vessel coverage
- [x] Apply the estimator to the conjunctiva datasets and inspect stability within and across sites
- [x] Write up the calibration-free argument with its failure modes stated explicitly
- [x] N1b self-consistency on MOBIUS (3 phones x 3 lighting x 100 subjects), evaluated on a held-out region
- [x] Per-image segmentation quality score, validated against MOBIUS's deliberately-bad frames
- [x] Vasculature exclusion inside the sclera, checked against SBVPI's ground-truth vessel masks

### Phase 2.5: Specular (corneal highlight) rescue attempt for N1 — TIME-BOXED

✅ **REFUTED**: the corneal highlight is no better than the sclera (p = 0.29) and neither beats grey-world (6.076 dE2000; 3.935 at 25% FOV) (`reports/phase2_5_specular.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 2.5.

**Thresholds declared BEFORE running (2026-09-11).** ➡️ Verbatim in `docs/archive/predeclarations.md` §1. In summary: a **30% feasibility gate** on detectable, unsaturated corneal highlights; then SUPPORTED if specular beats grey-world on the held-out-iris protocol (paired Wilcoxon p < 0.05), PARTIALLY SUPPORTED if it beats only no-correction, REFUTED otherwise.

- [x] Task 1: feasibility census — highlight detection rate, saturation distribution, area, by phone and lighting
- [x] Apply the 30% feasibility gate and report the number before proceeding
- [x] Task 2: dichromatic specular illuminant estimation (not a mean of bright pixels)
- [x] Task 2: report the number of distinct chromatic clusters rather than forcing one estimate
- [x] Task 3: evaluate on the identical MOBIUS protocol, held-out iris, circularity guard intact
- [x] Task 3: paired statistics against grey-world specifically, plus per-subject win rates and variance decomposition
- [x] Task 4: deployment-realism — how grey-world degrades as the field of view narrows to a tight crop
- [x] Task 5: `reports/phase2_5_specular.md` with a verdict against the pre-declared thresholds

### Phase 3: Monte Carlo tissue simulator (N2)

🔴 **CLOSED AT GATE**: Task 0 gate MAE **3.893 g/dL** at the 3.935 dE2000 residual vs > 2.0 NOT RECOVERABLE (Phase 9C: 95% [2.37, 8.02], ROBUST). Measured colour signal 0.84 dE2000 per g/dL (CI 0.57–1.17) vs 0.452 simulated (`reports/phase3_simulation.md`). Every unticked box is SUPERSEDED by that gate. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 3.

**TASK 0 GATE — interpretation thresholds declared BEFORE running (2026-09-11).** ➡️ Verbatim in `docs/archive/predeclarations.md` §2. In summary: propagate the residual colour error grey-world actually leaves through the forward model and measure the resulting haemoglobin error — **< 1.0 g/dL VIABLE, 1.0–2.0 MARGINAL, > 2.0 NOT RECOVERABLE, stop and report as a major finding**. Residuals tested 3.935, 6.076 and 1.0 dE2000; the result reported before any further work, whatever it showed.

- [x] Task 0: minimal forward model plus error propagation; report the gate result first
- [x] Task 0: report whether Hb error is uniform or worse at low Hb, where screening decisions are made
- [ ] 🔴 SUPERSEDED — Task 1: layered conjunctival optical model with EVERY constant cited in one documented module
- [ ] 🔴 SUPERSEDED — Task 1: radiative transfer, validated against published benchmark cases before any output is trusted
- [ ] 🔴 SUPERSEDED — Task 2: validate simulated spectra against published conjunctival/eyelid reflectance measurements
- [x] Task 2: compare simulated RGB against real Eyes-Defy images at matched Hb; report the gap honestly
- [x] Task 2: state plainly what the model does NOT capture
- [ ] 🔴 SUPERSEDED — Task 3: generate the synthetic corpus, storing spectra AND RGB with full generating parameters
- [x] Task 4: quantify how much reflectance-prior error is tolerable (closes the question Phase 2 could not answer)
- [x] Task 5: `reports/phase3_simulation.md` with the gate result first and an N2 verdict
- [x] Assemble chromophore absorption spectra (HbO2, Hb, melanin, water) and tissue scattering parameters with cited sources
- [x] Define the layered eyelid/conjunctiva optical model (layer count, thickness ranges, blood volume fraction, oxygenation)
- [ ] 🔴 SUPERSEDED — Implement the Monte Carlo photon-transport forward model producing diffuse reflectance spectra
- [ ] 🔴 SUPERSEDED — Validate the simulator against published reflectance spectra or an analytic limiting case
- [ ] 🔴 SUPERSEDED — Sample the parameter space across Hb 4-18 g/dL and export a synthetic spectral library to `data/synthetic/`
- [x] Collect or fit camera spectral sensitivity curves and illuminant SPDs; project spectra to synthetic RGB
- [x] Compare the synthetic RGB distribution against real conjunctiva pixels and document the sim-to-real gap
- [ ] 🔴 SUPERSEDED — Log the severe-anemia coverage the simulator adds relative to the real data

### Phase 3.5: Ratio reformulation — TIME-BOXED test of a possible rescue

🔴 **CLOSED AT GATE**: best ratio 10.04 g/dL equivalent vs > 2.0, so Task 2 was not run; sclera reference within/between = 1.447 on phones. PPG promoted to co-primary (Task 4) (`reports/phase3_5_ratio.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 3.5.

**Thresholds declared BEFORE running (2026-09-11).** ➡️ Verbatim in `docs/archive/predeclarations.md` §3. In summary: the same bands in the **equivalent-Hb units of the Phase 3 gate**, so the comparison is direct — **< 1.0 g/dL the illuminant cancels** and Task 2 proceeds, 1.0–2.0 partial cancellation, **> 2.0 the reformulation does not rescue the claim: stop, do not proceed to Task 2.**

- [x] Task 0: replace transcribed constants with the downloaded sourced files; report disagreements
- [x] Task 1: cancellation test on the unchanged MOBIUS protocol; report before proceeding
- [x] Task 1: decompose the ratio residual by phone, lighting and interaction
- [ ] 🔴 SUPERSEDED — Task 2: re-run the Phase 3 gate on ratio features
- [x] Task 2: report ratio sensitivity in dE2000-equivalent per g/dL — a ratio may attenuate signal as well as noise
- [x] Task 3: within- versus between-subject sclera reference stability; state which regime the data is in
- [x] Task 3: test whether a per-subject offset helps, and whether it is obtainable in deployment
- [x] Task 4: record the PPG scope change — promoted to co-primary, not subject to the Phase 3 failure
- [x] Task 5: `reports/phase3_5_ratio.md` with the Task 1 result first and a verdict

### Phase 4: Spectral reconstruction and Hb estimation (N3)

🔴 **SUPERSEDED IN FULL**: the imaging arm is CLOSED, FINAL (Phase 3 gate 3.893, Phase 3.5 gate 10.04 g/dL, both vs > 2.0). Every item presupposes the never-built synthetic library. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 4 (imaging, N3).

- [ ] 🔴 SUPERSEDED — Implement RGB-to-reflectance-spectrum reconstruction trained on the synthetic library
- [ ] 🔴 SUPERSEDED — Implement chromophore unmixing from the reconstructed spectrum to Hb, HbO2 and melanin
- [ ] 🔴 SUPERSEDED — Produce per-pixel chromophore concentration maps as the explanation artefact
- [ ] 🔴 SUPERSEDED — Aggregate pixel-level estimates to a per-image Hb value in g/dL with an uncertainty estimate
- [ ] 🔴 SUPERSEDED — Evaluate on real data with MAE, bias, Bland-Altman limits of agreement and correlation, per site
- [ ] 🔴 SUPERSEDED — Run leave-one-site-out and leave-one-device-out evaluation; report the drop honestly
- [ ] 🔴 SUPERSEDED — Ablate the N1 illuminant estimation to show what calibration-free costs or buys
- [ ] 🔴 SUPERSEDED — Record the spectral reconstruction residual per image for downstream use in N4

### Phase 4: PPG arm — TWO GATES (imaging arm is CLOSED)

✅ **NOT VIABLE**: Gate A failed (AC/DC does not cancel nuisance variance on real data); Gate B MAE 1.190, R² −0.025, permutation p = 0.978; sex alone 0.831 g/dL (`reports/phase4_ppg_gate.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 4 (PPG).

**GATE A and GATE B thresholds, declared BEFORE running (2026-09-11).** ➡️ Verbatim in `docs/archive/predeclarations.md` §4. In summary: **Gate A** passes on a nuisance variance reduction **≥ 50%** with signal exceeding non-Hb variation. **Gate B** applies the Phase 3 bands (< 1.0 viable, 1.0–2.0 marginal, > 2.0 not viable) **separately** to four-wavelength, 660-nm-only and simulated phone-RGB — and if the physics ceiling passes while the deployable condition fails, that is the honest finding and is reported as such. Cancellation is verified on **real** data; any synthetic check is an implementation test only.

- [x] Task 0 / GATE A: AC-DC extraction documented precisely; cancellation verified on real data
- [x] Task 0 / GATE A: nuisance variance reduction and signal-to-noise in per-g/dL units; report before proceeding
- [x] Task 1 / GATE B: Hb estimators under 4-wavelength, 660-nm-only, and simulated phone-RGB conditions
- [x] Task 1 / GATE B: grouped leave-subject-out CV; never split within a subject
- [x] Task 2: signal quality index; check explicitly whether it rejects anything at the operating threshold
- [x] Task 2: verify the dataset's own SNR claims (940 nm worst, 850 nm cleanest) independently
- [x] Task 3: demographics-only and population-mean baselines on identical splits
- [x] Task 4: `reports/phase4_ppg_gate.md` with both gate results stated first

### Phase 4.5: Deep models on raw PPG — closing the last untested representation

✅ **NOT VIABLE**: best deep MAE 1.113 (spectrogram CNN, 660 nm) vs sex alone 0.831; one real but useless signal, z = −4.72 (`reports/phase4_5_deep.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 4.5.

**Same pre-declared thresholds as Phase 4 Gate B.** ➡️ Verbatim in `docs/archive/predeclarations.md` §5. In summary: Gate B's bands, baselines (population mean, sex alone, full demographics) and grouped leave-subject-out splits, all unchanged; subject-disjoint folds **verified explicitly**, the train–test gap reported, and **a sex probe run FIRST on the learned representation of any model that beats the demographic baseline** — because Phase 4 Task 3 showed how easily an apparent Hb model is really a sex classifier.

- [x] Task 1: 1D CNN and a sequence model over raw waveforms; 4-channel and 660-nm-only
- [x] Task 1: verify subject-disjoint folds explicitly; report train-test gap
- [x] Task 1: sex probe on the learned representation if any model beats demographics
- [x] Task 2: mutual information and ranked correlations with multiple-comparison correction
- [x] Task 2: permutation test — establish numerically what "no signal" looks like
- [x] Task 3: `reports/phase4_5_deep.md`, and a FINAL status table of every tested representation

### Phase 5: Harden the positive claim, and consolidate

✅ Positive claim hardened: selection-aware empirical p ≤ 0.0041 at n = 240 (the floor), z = −4.96, 11.9× the seed SD. `reports/final_results.md`, single-entry reproduction, dataset manifest, `reports/literature_gap.md`. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 5.

- [x] Task 1: >=200 permutations of the selected model; report EMPIRICAL p beside the parametric z
- [x] Task 1: account for selection — run the full best-of-six inside each permutation
- [x] Task 1: seed stability; retract if seed spread is comparable to the real-vs-null gap
- [x] Task 1: verify the effect is not carried by a small subset of subjects
- [x] Task 2: `reports/final_results.md` — master table, mechanisms, limitations, corrections
- [x] Task 3: single entry-point reproduction script with documented runtime
- [x] Task 3: dataset manifest with source, licence status and how to obtain
- [x] Task 3: confirm no data files and no dataset-derived figures are tracked in git
- [x] Task 4: `reports/literature_gap.md` — counts only, from papers already cited

### Phase 5 (original plan): CNN baseline comparison arm

✅ **BUILT in Phase 6.5** (`scripts/image_cnn_baseline_phase6_5.py`): ResNet-18 on Eyes-Defy, MAE 1.301 MARGINAL vs site + sex + age 1.273, which it does not beat. The last item is SUPERSEDED: there is no physical model left to change. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 5 (original plan).

- [x] Define the baseline: standard backbone, conjunctiva crop input, Hb regression head
- [x] Train the baseline under identical splits, preprocessing and augmentation budget
- [x] Evaluate with the identical metric suite, including leave-one-site-out
- [x] Add a colour-feature baseline (mean/percentile RGB or HSV statistics plus a shallow regressor)
- [x] Build a single comparison table that every subsequent claim must cite
- [ ] 🔴 SUPERSEDED — Establish the protocol for keeping the baseline current whenever the physical model changes

### Phase 6: HemoSight Audit - the software deliverable (web application)

✅ HemoSight Audit: eight checks returning PASS / FAIL / INSUFFICIENT DATA, FastAPI backend, React front end; validated against project data, injected faults and clean inputs (`reports/phase6_audit_harness.md`). The ⛔ item is closed as not applicable: the skill file is a Linux path that does not exist on this machine. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 6.

- [x] Task 1: generalise Phases 1-5 into `src/hemosight/audit/`, wrapping the existing modules rather than rewriting them
- [x] Task 1: one generic input contract (subject_id, y_true, y_pred + optional split/age/sex/device/site/group/images)
- [x] Task 1: eight checks, each returning PASS / FAIL / INSUFFICIENT DATA with the measured quantity and a plain-language explanation
- [x] Task 1: INSUFFICIENT DATA is a first-class outcome; no verdict is ever inferred from what could not be measured
- [x] Task 1: existing tests continue to pass (121 passing, was 102)
- [x] Task 2: FastAPI backend - upload, run, retrieve, export, with long checks as background jobs reporting progress
- [x] Task 2: pre-registration endpoint recording thresholds and whether they predate the results
- [x] Task 2: SQLite for development, PostgreSQL-ready; no authentication in this phase
- [x] Task 3: React + TypeScript + Vite + Tailwind + Framer Motion front end, seven pages *(eight page components on ten routes since Phase 8A added Glossary; CaseStudy was one of the original seven. Corrected 2026-12-03)*
- [ ] ⛔ BLOCKED — Task 3: read `/mnt/skills/public/frontend-design/SKILL.md` before writing components
- [x] Task 4: validate the harness against this project's own data, where every verdict is already on the record
- [x] Task 4: validate against synthetic inputs carrying one known injected fault each
- [x] Task 4: validate against clean inputs and report the false-positive rate whatever it is
- [x] Task 4: end-to-end validation of the three Phase 5 checks against the Phase 4.5 DEEP model
- [x] Task 5: `reports/phase6_audit_harness.md` - architecture, catalogue with provenance, validation, limitations

### Phase 6.5: Closure of every outstanding audit item (2026-09-12)

✅ Closure: colour signal measured (0.84; the 0.70 constant withdrawn); CNN baseline built; deep-model predictions written and the three Phase 5 checks validated 19/19; licences verified (`reports/phase6_5_closure.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 6.5.

- [x] Task 1: measure the empirical colour-per-g/dL signal; store it; reproduce stage; reports read it
- [x] Task 2: image CNN baseline on Eyes-Defy with the Phase 4 baselines, bands and scrutiny
- [x] Task 3: per-subject deep-model predictions written; the three Phase 5 checks run end to end
- [x] Task 4: Phase 2 estimator applied to Eyes-Defy and stored; PDF export working with reportlab declared
- [x] Task 5: 8 licences verified from source; constants banner narrowed (epithelium lifted, rest retained); test pre-registration rows deleted and title validated; stray log entries moved
- [x] Task 6: everything committed; no data, figures or binaries tracked (test-enforced)
- [x] Task 7: `reports/phase6_5_closure.md`; CLAUDE.md updated; every decision and correction logged

### Phase 7: Three additions before the write-up (2026-09-12)

✅ Controlled capture: **outcome B**. Studio residual 1.06 dE2000 → 1.04 g/dL MARGINAL (Phase 9C: 95% [0.60, 4.90], FRAGILE); VIABLE needs < 0.99 dE2000, reached by no measured condition. External audit: 0 of 3 candidates auditable (`reports/phase7.md`, `reports/statistical_vs_clinical.md`, `reports/external_audit.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 7.

**Thresholds declared BEFORE running (2026-09-12).** ➡️ Verbatim in `docs/archive/predeclarations.md` §6. In summary: the Phase 3 gate is re-run at **MEASURED** within-subject residuals, never assumed ones, across three capture conditions from least to most controlled, under the Phase 3 bands; outcomes **A** (closes the gap — restate the refutation narrowly), **B** (partial — controlled capture reaches MARGINAL only) and **C** (generalises — the refutation is stronger) were fixed in advance, and reported whichever way it fell.

- [x] Task 1: measure within-subject residuals per capture condition (MOBIUS across conditions, MOBIUS within condition, SBVPI studio), with and without grey-world
- [x] Task 1: re-run the Phase 3 gate at each measured residual; report MAE against the bands
- [x] Task 1: state the residual required for VIABLE and whether any measured condition achieves it
- [x] Task 1: restate the imaging refutation as the outcome dictates; log it
- [x] Task 2: `reports/statistical_vs_clinical.md` - the statistically-real / clinically-useless pattern, quantified on comparable axes in both modalities, with a reporting standard and a retrospective check
- [x] Task 3: external-audit ingestion path (`hemosight.audit.ingest`), documented conversion procedure, INSUFFICIENT DATA prominent, external report template, attempted-audit register - built, NOT run
- [x] Task 3B: availability record for every external candidate examined - `reports/external_audit_availability.md`, register with "upon request" as its own category
- [x] Task 3B: run the one released codebase in an isolated environment, paths repointed only, stop at the first error
- [x] Task 3B: methodology from paper text for the paper that cannot be run - `reports/literature_gap.md` extended with NOT REPORTED as a value distinct from UNKNOWN and from NO
- [x] Task 3B: `reports/external_audit.md`, leading with the availability result
- [x] `reports/phase7.md`; CLAUDE.md updated; decisions and results logged

### Phase 8A: The audit tool's language, for a dual audience (2026-09-13)

✅ Dual-audience content model in `hemosight.audit.content`; what-to-do as FIXABLE / REPORT IT / STOP; 24-term glossary (`reports/content_review.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 8A.

- [x] Task 1: content model in ONE place - `hemosight.audit.content` - per check: plain headline (rendered from the measured values), what it means, mechanism (plain and computational), technical statement (the check's own wording, verbatim), what to do, provenance
- [x] Task 2: what-to-do in exactly one of FIXABLE / REPORT IT / STOP, category always visible, never phrased as a way to make a failing check pass; this project as the STOP worked example
- [x] Task 3: pages rewritten for orientation - landing (the problem in plain terms, how it works in three steps, a live worked example from the PPG result), pre-registration (why, with the project's own gate as the example), upload (what a predictions file is, each column in plain words, downloadable samples), results (plain headline per check, technical statement one click away), report export (both layers in Markdown and PDF)
- [x] Task 4: every user-facing string audited; glossary (`/glossary`, 24 terms) linked from unavoidable terms; `reports/content_review.md` with both layers side by side and real sample outputs; tests that every field is populated and INSUFFICIENT DATA never carries pass styling

### Phase 8B: Visual redesign (2026-09-13)

✅ Visual redesign: one token file with measured contrast, generated imagery only (no raster ships), motion behind one switch; Lighthouse 97–100 / 100 / 100; 48 page states verified (`reports/phase8b_design.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 8B.

- [x] Task 1: colour system - deep near-black ground, three surface elevations, one accent, three verdict hues each with a distinct glyph and label; all tokens in ONE file generated by `scripts/design_tokens_contrast_phase8b.py`, which measures every text/ground pair
- [x] Task 2: imagery - oxy/deoxy-haemoglobin extinction curves (OMLC) as the glowing hero and story visual; spectral band (CIE -> sRGB) as divider; null distribution, noise-vs-signal ladder and breakeven curve from the project's own results; grid, reticle, synthetic trace and particles by code
- [x] Task 3: motion - GSAP + ScrollTrigger (lazy, motion-on only) for the pinned five-step scrollytelling, three-layer parallax and staggered reveals; canvas particle field (<= 70 points, 6 px/s, off-screen paused); glowing conic borders; hover lifts and drawn underlines; reticle cursor
- [x] Task 4: accessibility and performance - `prefers-reduced-motion` and an in-app toggle disable every decorative motion and the cursor; native cursor restored; reticle hides on keyboard; visible focus rings; skip link
- [x] Task 5: restraint - verdict cards calm and legible, numbers undecorated, disclaimer in the frame of every page
- [x] Task 6: verified at 1440 / 834 / 390 in both motion modes on every page - 48 page states, 0 with a problem - and `reports/phase8b_design.md` with palette, ratios, motion inventory, measurements and what was cut

### Phase 9A: The screening reframe — re-evaluating both arms as a TRIAGE task (2026-09-17)

✅ Screening reframe: imaging **WEAKENED** within site and **CONFIRMED** cross-site; PPG **CONFIRMED**. One recorded claim corrected (`docs/archive/corrections.md` §8; `reports/phase9a_screening_metrics.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 9A.

#### PRE-DECLARED, 2026-09-17, before any Phase 9A script was run

➡️ **Verbatim in `docs/archive/predeclarations.md` §7.** Adult WHO thresholds only (men < 13.0, non-pregnant women < 12.0 g/dL; pregnancy unrecorded, a stated limitation); operating point = highest specificity with sensitivity ≥ 0.90, chosen on training folds only; clinically meaningful = ≥ 0.10 gain with bootstrap CI lower bound > 0, either direction; USEFUL / MARGINAL / NOT USEFUL with a 0.50 specificity floor; 2,000 paired subject-level resamples, seed 20260911; within and cross site never pooled.

- [x] Task 1: screening metrics (sens, spec, PPV, NPV, AUROC, AUPRC, ROC, NNS, false-referral and referral rate) for every model AND every baseline on identical folds, bootstrap CIs
- [x] Task 1: regenerate any per-subject baseline predictions not already on disk, with the recorded seeds and folds, and report that they were regenerated
- [x] Task 1: within-site and cross-site reported separately for the imaging arm
- [x] Task 2: model vs best demographic baseline at identical operating points, paired bootstrap CI on the difference, against the pre-declared ≥ 0.10 margin
- [x] Task 2: how many anaemic subjects each model actually flags at its chosen operating point, in the headline comparison
- [x] Task 3: a table placing every model's recorded regression verdict beside its new screening verdict
- [x] Task 3: state per arm whether the screening framing CONFIRMS, WEAKENS or OVERTURNS the recorded verdict; if any verdict moves, stop and report before anything else
- [x] Task 4: `reports/phase9a_screening_metrics.md`, leading with model-vs-baseline, not AUROC alone
- [x] Task 4: CLAUDE.md updated; results logged including any that weaken the project's own conclusions

### Phase 9B: The literature methodology audit, widened to every full text obtained (2026-09-20)

✅ 7 full texts scored on 6 criteria with five answer categories; demographic baseline reported by 0 of 7; the literature claim **narrowed** (`reports/literature_gap.md` §9B). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 9B.

- [x] Task 1: score each of the 7 PDFs on six criteria — demographic baseline; split level *and* augmentation-before/after-split; cross-site or cross-device; duplicate *and* leakage statement; pooled versus per-site; dataset used
- [x] Task 2: five answer categories kept strictly distinct; single-site status recorded as NOT APPLICABLE, never as a failure
- [x] Task 3: the dataset-overlap consequence — how many audited papers use the Ghana collections; any paper treating overlapping collections as independent recorded factually, no conclusion drawn
- [x] Task 4: `reports/literature_gap.md` extended with the full table, counts per criterion, the obtainability count, and what the sample can and cannot support
- [x] Task 5: the claim follows the counts — narrowed
- [x] CLAUDE.md updated; decisions and results logged to `docs/archive/`; `tests/test_phase9b.py`; reproduce stage added

### Phase 9C: Parameter uncertainty propagated into the gate result (2026-09-20)

✅ The gate result carries an interval: **ROBUST** at 3.935 and 3.456 dE2000, **FRAGILE** at the studio 1.062. Efron 2009 read (no palpebral thickness), Zhivov 2006 not obtained, banner kept (`reports/phase9c_uncertainty.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 9C.

#### PRE-DECLARED, 2026-09-20, before any Phase 9C script was run

➡️ **Verbatim in `docs/archive/predeclarations.md` §8**, with the 14-parameter prior table. **ROBUST** if the whole 95% interval of the gate MAE over the prior falls on one side of 2.0 g/dL (and of 1.0 for the studio condition), **FRAGILE** if it spans it; θ = nominal must reproduce 3.893 / 3.471 / 1.040 exactly or the run is invalid; Sobol–Saltelli N = 1024, Jansen estimators, seed 20260911; ranges not adjusted after results.

- [x] Task 1: parameter prior declared with SOURCED / UNSOURCED status and justification per parameter; nominal reproduces the three point estimates exactly; gate MAE reported as a distribution (median, 95% interval, histogram) at 3.935, 3.456 and 1.062 dE2000
- [x] Task 2: fraction of the prior above 2.0 g/dL per residual; the interpretation rule applied; any combination below 2.0 identified with its plausibility; the studio condition against 1.0 g/dL
- [x] Task 3: Sobol first-order and total indices, ranked; one-at-a-time swing per parameter; the melanin recommendation stated if supported
- [x] Task 4: Efron 2009 and Zhivov 2006 sought; outcome recorded; banner lifted or kept
- [x] Task 5: `reports/phase9c_uncertainty.md`; the interval placed beside the point estimate in CLAUDE.md, `final_results.md`, the audit package provenance and the case study, the point estimate retained with a pointer; CLAUDE.md, logs, tests, reproduce stage

### Phase 9D: Power analysis — what this study could have detected (2026-09-20)

✅ MDE on each deciding comparison: 2 arms **ADEQUATELY POWERED**, 3 comparisons **UNDERPOWERED**; retrospective power deliberately not computed (`reports/phase9d_power.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 9D.

#### PRE-DECLARED, 2026-09-20, before any Phase 9D number was computed

➡️ **Verbatim in `docs/archive/predeclarations.md` §9.** The minimum detectable effect at 80% and 90% power, never retrospective power; one paired comparison per arm, the one that decided it; yardsticks already declared (the 0.10 screening margin, the 1.0 / 2.0 g/dL bands, the WHO boundaries); **ADEQUATELY POWERED** if MDE at 80% ≤ the yardstick, else **UNDERPOWERED**; cross-site directions never pooled.

- [x] Task 1: n and MDE at 80% and 90% power for the deciding comparison of each arm, paired methods stated per comparison; cross-site reported per direction and prominently
- [x] Task 2: every MDE restated in clinical units — g/dL against the WHO boundaries and the gate bands; percentage points against additional anaemic subjects detected and unnecessary referrals avoided at the reported operating point
- [x] Task 3: retrospective power explicitly NOT computed, and the distinction stated in the report
- [x] Task 4: `reports/phase9d_power.md` with the single summary table; ADEQUATELY POWERED / UNDERPOWERED per arm; the statements added to `final_results.md` limitations and to CLAUDE.md; logs, tests, reproduce stage

### Phase 9E: The project's boundaries, stated precisely (2026-09-21)

✅ Guided-capture gap **named, not closed**; required n for every underpowered comparison; three overstatements corrected; **no verdict changed** (`reports/phase9e_boundaries.md`). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 9E.

#### PRE-DECLARED, 2026-09-21, before any Phase 9E script was run

➡️ **Verbatim in `docs/archive/predeclarations.md` §10**, committed in `f4a3fc0` before any Phase 9E script ran. The guided-capture gap is named, not closed, and bounded by an interpolation at the geometric mean **1.450 dE2000**; required n = observed group n × (observed MDE / 0.10)², with the SE scaling measured by subsampling; the language pass may not weaken a supported conclusion; **no verdict may change**.

- [x] Task 1 (Part A): the guided-capture gap named as a boundary in CLAUDE.md, `final_results.md` and `reports/phase7.md`; the evidence that would settle it specified (protocol, measurement, sample, result in either direction); the interpolation run and labelled; recorded as the primary future-work item
- [x] Task 2 (Part B): required n at 80% and 90% power for all three underpowered comparisons, with the SE scaling measured by subsampling; reported as a minimum count in the group that carries the metric, then as totals; minimum non-anaemic count stated per cross-site direction
- [x] Task 3 (Part C): the three overstatements corrected everywhere they appear; generating scripts edited and reports regenerated, never hand-patched; supported conclusions verified unweakened
- [x] Task 4 (Part D): `reports/phase9e_boundaries.md` with all three parts and a consolidated "what a confirmatory study would need" section; CLAUDE.md updated; `tests/test_phase9e.py`; reproduce stages; decisions and results logged to `docs/archive/`

### Phase 9F: Housekeeping after 9E — no new analysis (2026-09-21)

✅ No new analysis: both italy→india required-n figures (266 / 778) side by side; pre-declarations routed to `docs/archive/predeclarations.md` by rule and test. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 9F.

- [x] Task 1: report **both** italy→india required-n figures side by side wherever the requirement appears, with the rule that selected between them, the R² that triggered it, and the fact that the rule was added mid-run; same treatment for every other comparison the floor decided
- [x] Task 2: amend the WORKING PROTOCOL so a pre-declaration stays inline only while its phase is active, and moves verbatim to `docs/archive/predeclarations.md` when the phase closes; apply retroactively; verify nothing was lost; enforce by test

### Phase 10: Clinical-utility fortification (opened 2026-12-03)

**Goal.** Make the central claim "statistically real but clinically useless" independent
of any one model and of MAE alone. **Every question, procedure, metric, pass/fail
threshold, interpretation rule and stopping rule is in `docs/PREREG_PHASE10.md`**, frozen
at the commit that added it, before any Phase 10 code existed. Its §8 issues were
settled by Amendment 1, and Amendment 2 (final) set the order and rules below.
Not to be confused with original-plan Phase 10 (Flutter, 🔴 SUPERSEDED, below). The GPU
is confirmed with `scripts/check_gpu.py` before 10A. Results go to
`data/interim/phase10*/` and `reports/`.

- [x] 10.0 Groundwork: CLAUDE.md condensed (phases 0–9 detail archived verbatim), stale items fixed, the 2026-09-25 rename pass logged, Phase 10 pre-registered and committed before any code
- [x] 10.0a Pre-registration Amendment 1 (all 17 §8 issues resolved, committed before any 10A code)
  ➡ Owner decisions, with original wording and effect on claim survival per item: `docs/PREREG_PHASE10.md` §9, Amendment 1.
- [x] 10.0b Pre-registration Amendment 2 (final): three-outcome rule, paper direction, revised order, Task 1 and conditional 10E pre-declared, GPU timing benchmark (timing only, shuffled labels)
  ➡ `docs/PREREG_PHASE10.md` §9, Amendment 2. Order and wording changed by DECISION LOG 2026-12-03 "Paper direction set"; the 10A–10D task wording below keeps its original text, updated only where Amendment 2 changed it.
- [x] Task 1 Reproducibility: deterministic 10-seed cross-site image CNN, both directions (A2-15); regenerate all reports from saved JSON; resolve the 1.107 / 1.113 and 0.171 / 0.165 mismatches
  ➡ Counts first, seed-averaged over 10 seeds: **Italy→India flags 30/68 anaemic (per seed 18–50) and clears 25/27**; sensitivity 0.441 [0.323, 0.559], MAE 1.805 [1.565, 2.064]. **India→Italy flags 22/23 and clears 39/98**; specificity 0.398 [0.299, 0.500], MAE 1.987 [1.780, 2.192]. Both NOT USEFUL, as in 9A.
  Verdict-change rule: Italy→India no threshold crossed; India→Italy seed-mean MAE 2.012 crosses 2.0 and sensitivity 0.878 crosses 0.90, **both against the model**. Seed re-run diff 0.0 g/dL; seed-to-seed MAE spread 0.47 / 0.67 g/dL vs the 0.17 run-to-run figure of 2026-09-17. 1 of 20 seed runs meets both floors but fails the margin.
  Mismatches: 1.107 and 0.171 are what current code + JSON produce; both pairs are non-deterministic GPU re-runs from 2026-09-25 (RESULTS LOG 2026-12-04). `reports/phase10_task1_reproducibility.md`.
- [ ] 10C Cross-site recalibration: threshold-only and prior-shift, on 10 + 10 target-site subjects (5 + 5 and 15 + 15 secondary), both directions; primary model mean CIELAB + ridge (A2-4 to A2-6) *(was: "threshold-only and intercept + threshold, on n = 10 / 20 / 30")*
- [ ] 10A Model breadth: colour-feature, fine-tuned CNN (ResNet-18, EfficientNet-B0) and frozen foundation-model families, each ± site + age + sex, on the Phase 6.5 folds vs the same demographic baselines; image only, no PPG training (A2-2, A2-8)
- [ ] 10C add-on: the best 10A image model under the identical 10C rules; never changes the primary 10C verdict (A2-3)
- [ ] 10B Clinical utility: decision curves (net benefit, thresholds 0.10–0.40), Bland–Altman limits of agreement, categorical NRI vs demographics-only, calibration per site; PPG from saved out-of-fold predictions only
- [ ] External re-implementation audit (its own pre-declaration file, committed before its script runs)
- [ ] 10D Audit check 9: decision-curve check, shipped only after passing the checks-1–8 validation protocol
- [ ] 10E (CONDITIONAL on legitimate data access): external third site, Faridabad dataset, doi:10.21227/n7km-nr64, frozen in A2-16 before any download
- [ ] Publication cleanup
- [ ] Paper outline

### Phase 6 (original plan): Conformal prediction and abstention (N4)

🔴 **SUPERSEDED**: there is no estimator to wrap in conformal intervals. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 6 (original plan, N4).

- [ ] 🔴 SUPERSEDED — Carve a dedicated calibration split, disjoint from training and test at patient level
- [ ] 🔴 SUPERSEDED — Implement split conformal prediction intervals over the Hb estimate
- [ ] 🔴 SUPERSEDED — Verify empirical coverage against the nominal level, overall and per site
- [ ] 🔴 SUPERSEDED — Define the non-conformity signal from the spectral reconstruction residual and justify it
- [ ] 🔴 SUPERSEDED — Implement the three-state decision rule: screen negative / screen positive-refer / cannot decide
- [ ] 🔴 SUPERSEDED — Plot accuracy versus abstention rate and choose an operating point with a stated rationale
- [ ] 🔴 SUPERSEDED — Test coverage under distribution shift (unseen site, unseen device) and report the degradation
- [ ] 🔴 SUPERSEDED — Compare against the CNN baseline equipped with the same conformal wrapper

### Phase 7: Fairness audit (N5)

🔴 **SUPERSEDED**: no estimator to stratify. The N5 mechanism was measured in Phase 3 Task 4 (melanin fraction 0.005 shifts recovered Hb by +9.6 g/dL). Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 7 (original plan, N5).

- [ ] 🔴 SUPERSEDED — Attach skin tone labels using SCIN (self-reported Fitzpatrick, dermatologist Fitzpatrick, Monk Skin Tone); document how labels transfer to the anemia datasets and where they cannot
- [ ] 🔴 SUPERSEDED — Stratify every headline metric by skin tone and by source device
- [ ] 🔴 SUPERSEDED — Report abstention rate by stratum, not only accuracy
- [ ] 🔴 SUPERSEDED — Decompose any performance gap into a melanin-absorption component and an illuminant-estimation-error component
- [ ] 🔴 SUPERSEDED — Use the simulator to test the decomposition on synthetic data where true melanin is known
- [ ] 🔴 SUPERSEDED — Compare the gap profile of the physical model against the CNN baseline
- [ ] 🔴 SUPERSEDED — Write the audit with the limits of the skin-tone labelling stated plainly

### Phase 8: Multimodal fusion (N6)

🔴 **SUPERSEDED** except two items found already done; no modality yields a g/dL estimate to fuse, and no palm dataset exists. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 8 (original plan, N6).

- [x] Build the PPG pipeline: load `Hb_PPG_Dataset`, filter, extract four-wavelength features, produce a per-subject Hb estimate
- [ ] 🔴 SUPERSEDED — Build the nail and palm pipelines against their datasets
- [ ] 🔴 SUPERSEDED — Define the fusion model that combines modalities into one physical Hb estimate rather than an ensemble average
- [ ] 🔴 SUPERSEDED — Train with modality dropout and evaluate every subset of available modalities
- [ ] 🔴 SUPERSEDED — Add per-modality quality gating so low-quality inputs are down-weighted rather than trusted
- [ ] 🔴 SUPERSEDED — Demonstrate graceful degradation: performance versus number of available modalities
- [ ] 🔴 SUPERSEDED — Propagate uncertainty through fusion and re-verify conformal coverage
- [x] Document which subjects have which modalities and the resulting evaluation limits

### Phase 9: Web application

🔴 **SUPERSEDED** except the two scaffold items, ticked for the AUDIT tool, not an inference app. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 9 (original plan, web app).

- [x] Scaffold the FastAPI backend with SQLite and a PostgreSQL-ready data layer
- [ ] 🔴 SUPERSEDED — Define the inference API: image upload, optional PPG, three-state result with interval
- [x] Scaffold the React + TypeScript + Vite frontend with Tailwind
- [ ] 🔴 SUPERSEDED — Build the capture and upload flow with input quality feedback
- [ ] 🔴 SUPERSEDED — Build the results view: Hb value, uncertainty interval, three-state decision, chromophore map
- [ ] 🔴 SUPERSEDED — Add the Three.js / react-three-fiber visualisation and Framer Motion transitions
- [ ] 🔴 SUPERSEDED — Enforce screening-not-diagnosis framing and the no-clinical-validation disclaimer everywhere a result appears
- [ ] 🔴 SUPERSEDED — Add end-to-end tests covering the abstention path and the missing-modality path

### Phase 10: Flutter mobile application

🔴 **SUPERSEDED IN FULL**: every item ports an estimator's capture and results flow that does not exist; `mobile/README.md` is a placeholder. Full detail: `docs/archive/CLAUDE_phases_0-9_detail.md` §Phase 10 (original plan, Flutter).

- [ ] 🔴 SUPERSEDED — Verify the Flutter toolchain at `C:\src\flutter` and scaffold the project in `mobile/`
- [ ] 🔴 SUPERSEDED — Implement camera capture with on-device quality checks (focus, exposure, sclera visibility)
- [ ] 🔴 SUPERSEDED — Integrate with the backend API, including offline and failure states
- [ ] 🔴 SUPERSEDED — Port the results view with parity to the web three-state output
- [ ] 🔴 SUPERSEDED — Evaluate on-device versus server-side inference and record the decision
- [ ] 🔴 SUPERSEDED — Test across a range of phone cameras and log the cross-device behaviour
- [ ] 🔴 SUPERSEDED — Carry the screening-not-diagnosis framing into every mobile surface

## 7. DECISION LOG

➡️ **Moved to `docs/archive/decision_log.md`.** All 81 entries that stood here, in date
order, verbatim, plus everything appended since. Nothing was summarised or deleted.

Dated entries recording any design decision, deviation from this plan, or changed
assumption. Append only. Never delete an entry; supersede it with a newer one that
says what changed and why.

Format: `### YYYY-MM-DD — Title`, then **Decision**, **Rationale**, **Alternatives
considered**, **Consequences**.

**New entries append to the END of `docs/archive/decision_log.md`.**
Corrections are additionally collected in `docs/archive/corrections.md`.

---

## 8. RESULTS LOG

➡️ **Moved to `docs/archive/results_log.md`.** All 48 entries that stood here, in date
order, verbatim, plus everything appended since. Nothing was summarised or deleted.

Dated entries recording **every** metric produced, including failures and negative
results. A run that produced a bad number is a result. A run that crashed after
consuming a day is a result. Append only; never delete an entry.

Format: `### YYYY-MM-DD — Experiment name`, then **Config** (script, config file,
commit), **Data** (split, sites, n), **Metric(s)**, **Interpretation**, **Status**
(provisional / confirmed / superseded).

**New entries append to the END of `docs/archive/results_log.md`.**

---

## 9. WORKING PROTOCOL

After completing any task:

1. **Tick its checkbox in CLAUDE.md.** A task is complete when its output exists on
   disk, not when the code is written.
2. **Record any deviation in the DECISION LOG**, dated, with the rationale —
   appended to the END of `docs/archive/decision_log.md`.
3. **Record any metric in the RESULTS LOG**, dated, including failures and negative
   results — appended to the END of `docs/archive/results_log.md`.
4. **Never delete a log entry.** Supersede it with a newer entry instead. **This
   rule applies to the archive files exactly as it applied to CLAUDE.md**: they are
   append-only, and a superseded entry stays where it is under a banner saying what
   superseded it.
5. **Never silently change a phase plan item.** Editing or removing a task requires a
   DECISION LOG entry saying what changed and why.

### Where each kind of writing goes (amended 2026-09-17 and 2026-09-21; see the DECISION LOG)

| what you are writing | where it goes |
| --- | --- |
| A new DECISION LOG entry | append to `docs/archive/decision_log.md` |
| A new RESULTS LOG entry | append to `docs/archive/results_log.md` |
| A correction to anything already on the record | append the entry to `docs/archive/decision_log.md`, **and** add it to `docs/archive/corrections.md` |
| Claim text being refuted or superseded | the original wording moves to `docs/archive/superseded_claims.md`; the claim keeps its place in section 2 under a verdict banner |
| A phase plan change, a tick, a classification | **CLAUDE.md section 6** |
| A change to what is done / outstanding / active | **CLAUDE.md, CURRENT STATE** |
| A change to the claim set or a verdict | **CLAUDE.md section 2** |
| A pre-declaration for a phase that is **active** | inline in **CLAUDE.md section 6**, under that phase. **Exception: Phase 10's** pre-registration is the standalone `docs/PREREG_PHASE10.md`, frozen at the commit that added it; amendments go to its §9 and the DECISION LOG, keeping both values |
| A pre-declaration for a phase that has **closed** | the block moves verbatim to `docs/archive/predeclarations.md`; section 6 keeps the heading, **one line** of summary and a pointer |

**CLAUDE.md itself records only the claim set, the constraints, the inventory, the
tech stack, the phase plan, the current state and this protocol.** It must stay
small enough to load in full: a test fails the suite if it exceeds **120,000
characters** (`tests/test_docs.py::test_claude_md_fits_in_context`). If it grows
past that, split again — move content to `docs/archive/`, never delete it.

### The pre-declaration rule (added 2026-09-21)

**A pre-declaration stays inline only while its phase is active. When the phase closes,
its block moves verbatim to `docs/archive/predeclarations.md`, and section 6 keeps the
heading, a one-line summary and a pointer.**

*Why the rule exists.* The 2026-09-17 split cut this file to about 76,000 characters, and
it was back at **120,380** four phases later — over the limit. The logs already route to
`docs/archive/`, so essentially all of that regrowth was per-phase pre-declaration blocks
accumulating inline. They are the one kind of content that is **load-bearing while a
phase runs and pure evidence once it ends**: what stops a threshold being chosen after
the result is known is that it was fixed in advance, and once the phase is closed the
reader who wants to check that goes to the evidence, not to the working document.

> **Moving a pre-declaration does not weaken it, and it must never be described as
> doing so.** What makes a declaration a *pre*-declaration is **not which file it sits
> in** — it is that it was **committed before the run**, which git records permanently
> and no later edit can forge. Phase 9E's block is in commit `f4a3fc0`, whose message
> says it pre-declares the phase; its results landed in `cc4767f`. The commit is the
> evidence; `predeclarations.md` is the readable copy. **Nothing in a moved block may be
> summarised, condensed or reworded** — only the copy in section 6 is a summary, and it
> is one line, and it always carries the pointer.

**Enforced:** `tests/test_docs.py::test_closed_phase_predeclarations_are_not_inline`
fails the suite if a pre-declaration block is found inline in section 6 without a pointer
to `docs/archive/predeclarations.md` beside it, and
`test_every_predeclaration_pointer_resolves` fails if a pointer names a section that does
not exist. Applied retroactively on 2026-09-21 to all **10** closed-phase blocks (2.5, 3,
3.5, 4, 4.5, 7, 9A, 9C, 9D, 9E), verified block by block as byte-identical.

Additional standing rules:

- Never write to `data/raw/`.
- Never split at image level; splits are patient-level and site-aware.
- Never report a single-site number as a headline result.
- Never describe any output as diagnostic, validated, or clinically approved.
- Keep the CNN baseline current: if the physical model changes, the comparison arm is
  re-run before the new number is reported.
- When a result is worse than the baseline, log it and say so plainly. That is the
  point of having a baseline.
---
