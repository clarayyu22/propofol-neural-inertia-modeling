# Modeling the effects of neural inertia on propofol pharmacodynamics

Does cortical bistability bias conventional pharmacodynamic estimates of the propofol
effect-site equilibration rate constant $k_{e0}$ — and can the drug administration
protocol reveal that bias?

Patients lose consciousness at a higher propofol concentration than the one at which they
recover. A conventional PK/PD model explains that hysteresis entirely by the delay between
plasma and brain, absorbed into a hypothetical effect-site compartment equilibrating at
rate $k_{e0}$. An alternative is **neural inertia**: the cortex itself is bistable, so
conscious and unconscious states are both stable over a range of effect-site
concentrations. Goodness of fit cannot separate the two. This project simulates both,
fits the *same* conventional passive model to each, and measures what the misspecification
costs.

Clara Yu, December 2026. Everything here is simulation; no patient data is
involved.

This repository holds the simulation code, the stored results and the figures. The
manuscript itself is kept outside it (see below).

## What the simulation does

Shared across both hypotheses: three-compartment propofol pharmacokinetics for the
Eleveld et al. (2018) reference individual (35 y, 70 kg), an effect-site compartment with
true $k_{e0} = 0.146~\mathrm{min}^{-1}$, and the BIS monitor's own 21.1 s processing delay.
Only the cortex differs.

| | Cortical response |
|---|---|
| **H_PK** | asymmetric Hill curve of $C_e$ — single-valued, no intrinsic hysteresis |
| **H_PK′** | the same, plus the BIS monitor delay — the floor any inertia claim must clear |
| **H_NI** | a population of stochastic cusp units, $\tau_n\,\dot s = -s^3 + as - \beta(C_e - C_{e,c}) + \sigma\xi$ — bistable, with an intrinsic window $\Delta C_e$ |

Both generate plasma concentration and BIS time series under two protocols: five
effect-site **ramps** (0.1–0.9 µg mL⁻¹ min⁻¹, realized by a non-negative pump schedule, so
recovery is governed by redistribution and clearance) and a 200 mg **bolus**. A
conventional passive PD model is then fitted to each dataset by Nelder–Mead, blind to the
true $C_e$ and to which hypothesis produced the data.

## Key results

- Both models produce hysteresis against **plasma** concentration; only the bistable model
  produces it against **effect-site** concentration. Since $C_e$ cannot be measured,
  observed plasma hysteresis alone cannot identify the mechanism.
- Fitting the passive model to bistable data (window 20% of $C_{e50}$) **underestimates
  $k_{e0}$ by 49–56%** across the five ramp rates, in 24 virtual subjects — well beyond
  monitor delay alone, which on its own leaves recovery at 83–93% of truth (98–99% when the
  delay is absent from the data too).
- Varying the ramp rate does *not* separate the mechanisms: estimates vary by 1.16× with
  bistability and 1.12× without.
- **The passive model is itself protocol-dependent.** Its ramp-to-bolus ratio of fitted
  $k_{e0}$ is 1.23 (95% CI 1.20–1.34): the 21 s BIS monitor delay costs little on a ramp
  that takes minutes to cross the responsive concentrations and a great deal on a bolus that
  crosses them in seconds. Protocol dependence alone is therefore not evidence of
  bistability.
- **Bistability adds to it.** At a 20% window the ratio is 1.69 (1.48–1.77; paired Wilcoxon
  p = 5×10⁻⁶), a further factor of 1.36 (1.07–1.42) over the passive control compared
  subject by subject. It holds across ten window × dose combinations (1.54–1.97, every
  interval above the control's) and across τ_n from 0.25 to 1.0 min and σ from 0.1 to 0.4
  (1.55–1.81). The comparison needs two fits, not knowledge of the truth.
- It does **not** explain the published Doufas (0.17 min⁻¹) versus Schnider
  (0.456 min⁻¹) discrepancy: their ratio of 0.37 is opposite in direction to every
  simulated ramp-to-bolus ratio.

## Layout

The simulation is built in layers, each self-checking — run any module directly
(`python3 pk.py`) to print its own verification report.

| File | Layer |
|---|---|
| `pk.py` | three-compartment PK; proves the system matrix is self-adjoint under the volume-weighted inner product, giving a real negative spectrum and orthogonal modal weights |
| `effect.py` | effect-site compartment; the augmented 4×4 system is block-triangular, so the brain adds one eigenvalue and leaves the body modes untouched |
| `neural.py` | the three cortical hypotheses on one BIS scale, with Eleveld's published PD parameters |
| `protocol.py` | ramp protocols realized by a clamped, non-negative infusion schedule |
| `fitting.py` | the estimator under test — joint five-rate and per-rate fits |
| `calibrate.py` | pins the cusp's noise amplitude against Eleveld's published Hill slope |
| `results.py` | the primary experiment and the window sweep → `results.json` |
| `rate_resolved.py` | per-rate estimates and misfit → `rate_resolved.json` |
| `protocol_stats.py` | the paired ramp-vs-bolus experiment behind Figure 5: one set of 24 subjects through every configuration, subject-level estimates, bootstrap CIs and paired Wilcoxon tests → `protocol_stats.json` |
| `protocol_contrast.py` | the contrast that isolates bistability from the monitor delay: per-subject ρ(H_NI)/ρ(H_PK′) against the dose-matched passive control → `protocol_contrast.json` |
| `bolus_limit.py`, `bolus_scan.py` | the original single-point ramp-vs-bolus check and its six-configuration sign test, superseded by `protocol_stats.py` but kept → `bolus_limit.json`, `bolus_scan.json` |
| `ext_sweep.py` | detection threshold below 1% of $C_{e50}$ → `results_ext.json` |
| `figstyle.py`, `fig_*.py` | the shared palette and the matplotlib figures |
| `fig1_design/`, `fig2a_pk/` | the two code-drawn schematics, with their design notes |
| `figures/` | every rendered figure as PDF, SVG and PNG; `FIGURES.md` records the provenance of each number |
| `archive/` | the retired figure pipeline, superseded 2026-12-11 |
| `*.log` | stored console output of the runs that produced the JSONs |

## Reproducing

Needs Python 3.12 with NumPy, SciPy and Matplotlib (developed against 2.2.6 / 1.15.3 / 3.11.0).

```sh
python3 results.py                            # primary experiment + window sweep
python3 rate_resolved.py --subjects 24 --grid-subjects 6   # Figure 4
python3 protocol_stats.py --subjects 24 --workers 6        # Figure 5  (~70 min)
python3 protocol_contrast.py                               # paired contrast, no refitting
```

Each accepts `--subjects`, `--seed` and `--out`; `results.py` also takes `--windows`,
`--tau-n` and `--sigma`, and `protocol_stats.py` takes `--workers`. The flags above are the
ones behind the numbers in the paper; bare defaults are smaller and faster. `protocol_stats.py`
is the slow one — 384 paired Nelder–Mead fits, each simulating 400 stochastic cortical units
— so it parallelizes over subjects and configurations. Console output of the runs behind the
paper is kept in `protocol_stats.log` and `rr24.log`.

Figures 2B–C, 3, 4 and 5 regenerate from those JSONs (and, for Figures 2–3, directly from
the modules):

```sh
python3 fig_model.py        # Figure 2, panels B and C
python3 fig_hysteresis.py   # Figure 3
python3 fig_results.py      # Figures 4 and 5
```

Figure 1 and Figure 2A are drawn in JavaScript and rendered through headless Chromium by
the external [`schematic-figure`](https://github.com/lgwrightlab/schematic-figure) toolchain,
which is **not** vendored here:

```sh
node ~/.claude/skills/schematic-figure/foundation/tools/render.mjs --root fig1_design
node ~/.claude/skills/schematic-figure/foundation/tools/render.mjs --root fig2a_pk
```

`figures/` is what the manuscript consumes; every figure is regenerated by the commands
above, so the numbers in it can be traced back to the stored JSON.

## Not in this repository

- `sources/` — PDFs of the papers this work builds on. They are the publishers' to
  distribute, not mine; the full citations are in the manuscript's reference list.
- `schematic-figure/` — a checkout of the figure toolchain above, with its own history.
- the manuscript (`paper.tex`, `paper.pdf`) and its LaTeX support files — drafted
  elsewhere, so that this repository stays the record of the simulations rather than a
  second, drifting copy of the paper.
