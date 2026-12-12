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

**The manuscript is [`paper.pdf`](paper.pdf)** (7 pages, source in `paper.tex`).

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
  $k_{e0}$ by 49–56%** across the five ramp rates — well beyond monitor delay alone, which on its
  own leaves recovery at 80–93% of truth (95–100% when the fit includes it).
- Varying the ramp rate does *not* separate the mechanisms: estimates vary by 1.14× with
  bistability and 1.16× without.
- **Changing the protocol does.** The ramp-to-bolus ratio of fitted $k_{e0}$ is 1.54 under
  bistability against 1.09 under the passive model, and stays above 1 across six
  configurations (windows 5–40% of $C_{e50}$, two bolus doses), ranging 1.18–1.87. This
  comparison needs two fits, not knowledge of the truth.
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
| `bolus_limit.py`, `bolus_scan.py` | ramp versus bolus, and the robustness of its sign → `bolus_limit.json`, `bolus_scan.json` |
| `ext_sweep.py` | detection threshold below 1% of $C_{e50}$ → `results_ext.json` |
| `figstyle.py`, `fig_*.py` | the shared palette and the matplotlib figures |
| `fig1_design/`, `fig2a_pk/` | the two code-drawn schematics, with their design notes |
| `figures/` | every rendered figure as PDF, SVG and PNG; `FIGURES.md` records the provenance of each number |
| `archive/` | the retired figure pipeline, superseded 2026-12-11 |
| `*.log` | stored console output of the runs that produced the JSONs |

`PAPER.md` is the long-form working draft; `paper.tex` is the submitted manuscript, and
`paper_9page_backup.tex` / `paper_long_backup.tex` are its earlier, longer revisions.

## Reproducing

Needs Python 3.12 with NumPy, SciPy and Matplotlib (developed against 2.2.6 / 1.15.3 / 3.11.0).

```sh
python3 results.py          # primary experiment + window sweep  -> results.json
python3 rate_resolved.py    # per-rate analysis                  -> rate_resolved.json
python3 bolus_limit.py      # ramp vs bolus at one configuration -> bolus_limit.json
python3 bolus_scan.py       # six configurations                 -> bolus_scan.json
```

Each accepts `--subjects`, `--seed` and `--out`; `results.py` also takes `--windows`,
`--tau-n` and `--sigma`. Defaults are the values behind the numbers in the paper.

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

The manuscript needs only `figures/` beside it, and compiles with any modern TeX engine
(`pdflatex paper.tex`, or `tectonic paper.tex`). References are typeset inline — no BibTeX
step.

## Not in this repository

- `sources/` — PDFs of the papers this work builds on. They are the publishers' to
  distribute, not mine; the full citations are in the manuscript's reference list.
- `schematic-figure/` — a checkout of the figure toolchain above, with its own history.
