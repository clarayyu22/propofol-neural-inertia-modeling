# Figure set — provenance and verification

Regenerate everything with:

```
python3 fig_model.py        # Figure 2, panels B and C
python3 fig_hysteresis.py   # Figure 3
python3 fig_results.py      # Figures 4 and 5
node ~/.claude/skills/schematic-figure/foundation/tools/render.mjs --root fig1_design --fig fig1_design/figure/figure.js
node ~/.claude/skills/schematic-figure/foundation/tools/render.mjs --root fig2a_pk   --fig fig2a_pk/figure/figure.js
```

`figstyle.py` holds the shared palette and typography; import it before any plotting.

## Colour key, fixed across the paper

| Meaning | Colour |
|---|---|
| Passive response H_PK, no monitor delay | blue `#0072B2` |
| Passive response H_PK', with monitor delay | orange `#E69F00` |
| Bistable response H_NI, with monitor delay | red `#C0392B` |
| Effect-site concentration / effect site | purple `#7B3FA0` |
| Shared pharmacokinetic components | grey-blue `#5B7C99` |

## What each figure is built from

| Figure | File | Source of every number | Tool |
|---|---|---|---|
| 1 | `fig1_design.pdf` | `fig1_design/figure/data/make_data.py`, which imports `pk`, `effect`, `neural`, `protocol` | schematic-figure |
| 2A | `fig2a_pk.pdf` | `pk.py`, `effect.py` constants; structure read off `pk.build_M()` | schematic-figure |
| 2B, 2C | `fig2bc_spectral_cortex.pdf` | `pk.spectrum(pk.build_M())`; `neural.fixed_points`, `neural.u_crit`, `neural.beta_from_window` | matplotlib |
| 3 | `fig3_hysteresis.pdf` | live simulation: `protocol.run_protocol(0.5)`, `neural.hill_asym`, `neural.h_ni_population` | matplotlib |
| 4 | `fig4_rate.pdf` | `rate_resolved.json` | matplotlib |
| 5 | `fig5_protocol.pdf` | `protocol_stats.json` | matplotlib |

All PDFs embed TrueType fonts (`pdf.fonttype = 42`) and keep text selectable. SVGs are kept for
the editable schematics and for every plot.

## Simulation conditions, stated so captions can cite them

| Figure | Condition |
|---|---|
| 3 | ramp 0.5 ug/mL/min; bistable window 1.2 ug/mL = **39% of Ce50**; 400 units; seed 3; **no monitor delay on either trace** |
| 4 | five ramp rates; window 20% of Ce50; median over **24** virtual subjects, band = IQR over those subjects; every subject-level estimate stored in `fig4[hyp]["all"]` |
| 5A | 200 mg bolus; window 20% of Ce50; **24** virtual subjects, dots; each ramp value is one **joint fit across all five rates**, not a mean of five fits; bars are percentile bootstrap 95% CIs of the median (10^4 resamples) |
| 5B | windows 5, 10, 20, 30, 40% of Ce50 and the passive control at 0%; doses 150 and 200 mg; **within-subject** ramp/bolus ratio, median over the same 24 subjects, bootstrap 95% CIs |

What varies between virtual subjects: true `ke0` (101% CV) and `Ce50` (52% CV), lognormal, Eleveld
inter-individual variability (`results.make_subjects`), plus independent BIS observation noise
(SD 8.03) and the stochastic cortical-unit simulation.

## Revision of 2026-12-11 (manuscript shortened to ~7 pages)

| Figure | Change |
|---|---|
| 1 | redrawn as a compact horizontal overview, 168 x 57 mm (was 183 x 100 mm): five stages A-E. Detailed PK parameters, potential landscapes, the plasma-hysteresis inset and the fitting equations were removed; the previous version is kept at `fig1_design/figure/_versions/2/` |
| 2B | the logarithmic timescale strip was dropped as redundant; the time constants now appear in the decay-curve legend. Figure height 4.25 -> 3.05 in |
| 3 | unchanged data; figure height 3.25 -> 3.05 in |
| 4 | unchanged data; redrawn at 3.96 x 2.85 in so it places 1:1 at `0.60\textwidth` |
| 5 | the concentration-profile panel A was removed; the remaining two panels are now A and B, side by side |

The manuscript is set at 10 pt with 0.95 in margins, so `\textwidth` = 168 mm and every figure
PDF is placed 1:1 at the width it was drawn for.

## Verification of every number quoted in the text

Checked against the stored simulation output on 2026-12-11; rechecked after the revision.

| Claim in the paper | Stored value | Verdict |
|---|---|---|
| H_PK recovers 95-100% of true ke0 | 95.2-99.7% | ok |
| H_PK' recovers 80-93% | 79.5-92.5% | ok (rounds to 80-93) |
| H_NI gives 44-51% at a 20% window | 44.4-50.7% | ok |
| abstract: underestimates by 49-56% | 49.3-55.6% | ok |
| drift 1.14x (H_NI) and 1.16x (H_PK') | 1.1412 / 1.1625 | ok |
| H_PK' ramp/bolus = 1.09 | 1.0877 | ok |
| H_NI ramp 52%, bolus 34%, ratio 1.54 | 52.4 / 34.0 / 1.5427 | ok |
| six configurations give 1.18-1.87 | 1.175-1.868 over 6 | ok |
| Doufas/Schnider = 0.37 | 0.3696 | ok |
| three PK time constants 1.3, 23, 406 min | 1.276, 23.223, 405.649 | ok |
| 1/ke0 = 6.8 min | 6.849 | ok |

### Two claims corrected during the revision

1. **Estimator validation.** The manuscript said the passive fit recovered the true `ke0`
   "within 1.2%". `results.json["null"]` gives median ratios of 0.9839-0.9883, i.e. within
   **1.7%**, with a spread across the five ramp rates of 0.44% (the "less than 0.5%" claim is
   correct). The text now reads 1.7% and quotes the 98.4-98.8% range.

2. **Exact equivalence at zero bistability.** The manuscript said "ΔCe = 0 recovers H_PK
   exactly". It does not. Two reasons, both in the code: (a) `neural.h_ni_population` builds its
   static concentration-response from a lognormal distribution of switch concentrations
   (`CE_C_CAL` 4.1299, `SWITCH_CV_CAL` 1.0523) calibrated to *approximate* Eleveld's sigmoid, not
   to reproduce it; re-running the static fit at a near-zero window gives an effective Ce50 of
   2.71-2.97 and an effective Hill slope of 1.81-2.16 over four seeds, against Eleveld's 3.08 and
   a geometric-mean slope of 1.667. (The docstring in `neural.py` records 3.13 and 1.76 for this
   calibration; neither the ramp rate, seed nor unit count used for those numbers is recorded, so
   the difference could not be resolved.) (b) `results.py` measures a finite-unit artefact floor
   `R_HNI0 - R_HPKp` = **+0.098 BIS** at a vanishing window, which is why the window -> 0 limit of
   H_NI, not H_PK', is the null in every comparison. The Methods now say this.

3. **Shared PK vs subject-specific variation.** `results.precompute_protocols` computes `C1(t)`
   once from the population model and `results.make_subjects` varies only `ke0` and `Ce50`. The
   PK parameters are therefore identical across subjects and hypotheses; the Methods now state
   this explicitly instead of leaving it to the Figure 4 caption.

### One claim that is reproducible only up to the random seed

The sentence "the induction threshold shifts from 3.04 to 3.58 ug/mL while the recovery threshold
remains near 2.03-2.11" is **not** reproducible to the digit, because the bistable population is
stochastic and no seed was recorded for that analysis. Re-running at a 20% window with seed 3 gives
induction 3.14 -> 3.70 and recovery 2.09-2.19. The pattern the sentence reports -- induction climbs
with ramp rate, recovery is nearly invariant -- reproduces exactly, and the offset (about
0.1 ug/mL) is within run-to-run variation. **Recommendation:** fix and record a seed for this
analysis, then re-quote the numbers, or state them to one decimal place.

## Revision of 2026-12-12 (Figure 5 evidence strengthened)

`protocol_stats.py` replaces `bolus_scan.py` as the source of Figure 5. The earlier scan
stored only the median of 6 subjects per configuration, so the figure could carry no
uncertainty. The new design is paired: one set of 24 virtual subjects runs through every
configuration, both arms, and every subject-level estimate is stored.

| Figure | Change |
|---|---|
| 4 | same experiment, `--subjects 6` -> `24`; subject-level estimates now stored; size unchanged, and the panel title now reads its own n from the JSON |
| 5A | 8 -> 24 subjects; medians now carry bootstrap 95% CIs |
| 5B | 6 -> 24 subjects; the plotted quantity is now the **within-subject** ratio, not a ratio of medians; windows 5/20/40% -> 5/10/20/30/40%; error bars added; height 2.85 -> 2.70 in |
| 3 | unchanged data; height 3.05 -> 2.78 in, to keep the manuscript at 7 pages |

Grid: 2 doses x 5 windows (H_NI) + 2 passive controls + 4 (tau_n, sigma) sensitivity
configurations = 16, at 24 subjects = 384 paired fits, ~68 min on 6 workers.
Statistics: percentile bootstrap (10^4 resamples) on the median, paired Wilcoxon signed-rank
on ramp vs bolus. Logs: `protocol_stats.log`, `rr24.log`.

`protocol_contrast.py` reads that JSON and refits nothing: it forms the per-subject contrast
q = rho(H_NI) / rho(H_PK') against the dose-matched passive control and writes
`protocol_contrast.json`. Its bootstrap seed and resample count are fixed in the file,
because two configurations sit close enough to q = 1 that the interval's lower limit moves
with the seed; the quoted "nine of ten" is that script's output, and the borderline
configuration (200 mg, 40% window, q = 1.20 [1.00, 1.45]) is named in its log.

### What the larger sample changed

| Quantity | 6-8 subjects | 24 subjects |
|---|---|---|
| passive control ramp/bolus ratio | 1.09 | **1.23** [1.20, 1.34] |
| H_NI ramp/bolus ratio, 20% window, 200 mg | 1.54 | **1.69** [1.48, 1.77] |
| H_NI range over the window/dose grid | 1.18-1.87 (6 configs) | 1.54-1.97 (10 configs) |
| H_PK recovery of true ke0 across rates | 95-100% | 98-99% |
| H_PK' recovery (monitor delay in data, not in fit) | 80-93% | 83-93% |
| H_NI recovery | 44-51% | 44-51% |
| rate drift, H_NI / H_PK' | 1.14x / 1.16x | 1.16x / 1.12x |

The substantive change is the first row. With 8 subjects the passive control looked close to
1, which supported reading any protocol dependence as evidence of bistability. With 24 it is
**1.23 with a CI that excludes 1** (paired Wilcoxon p = 1.2e-7): the 21.1 s monitor delay by
itself biases the bolus estimate more than the ramp estimate, because the bolus crosses the
responsive concentration range in seconds and the ramp takes minutes. The bistability claim
therefore had to be restated as a comparison against that control rather than against 1, and
the manuscript now does so, both in Results and in the Discussion.

The sensitivity block is new: at the 20% window and 200 mg, tau_n from 0.25 to 1.0 min and
sigma from 0.1 to 0.4 give ratios 1.55-1.81, all above the control at p < 1e-3. Neither
parameter is constrained by published data, which is why they were varied.

`bolus_limit.py` and `bolus_scan.py` are kept: they are the original single-point check and
its six-configuration sign test, and `bolus_limit.json` / `bolus_scan.json` still hold their
output. No figure or quoted number depends on them now.
