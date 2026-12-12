# Spec card — Figure 1

**Takeaway (one sentence):** The same propofol pharmacokinetics is simulated under a passive and a
bistable cortex, and the same conventional passive model — blind to which — is fitted to both, so
that the bias in the fitted k_e0 can be measured.

**Size:** 183 × 96 mm, journal format, landscape.

**Hero:** none. The subject is a workflow and two response functions, not an object whose geometry
carries meaning (P25: logic and algorithms should almost never be 3D). The one physical prop, the
infusion pump/syringe, is supporting, drawn flat with the illustrated finish via `D.syringe`.
Route: **flat**.

**Structure:** pipeline with a mid-stream controlled comparison and a knowledge barrier
(`docs/concepts.md`).

## Panels

| Panel | Job (one line) | Position / share |
|---|---|---|
| a | Propofol goes in by two protocols and moves through one shared PK model to the effect site. | left, ~27 % |
| b | The cortex is the only thing that differs: passive vs bistable, then a shared monitor delay. | centre, ~34 % |
| c | One conventional passive model is fitted to both, blind to the truth. | right-centre, ~21 % |
| d | Two ratios are computed, answering two questions. | right, ~18 % |

## Components

| Panel | Component | Label (exact text) | Look | Source |
|---|---|---|---|---|
| a | infusion pump | `Infusion pump` | flat syringe, grey body, pale drug | draw: `D.syringe` |
| a | ramp inset | `Ramp` / `0.1–0.9 µg/mL/min` | small plot, C_e vs time, grey | **compute**: `protocol.run_protocol(0.3)` |
| a | bolus inset | `Bolus` / `200 mg / 30 s` | small plot, same axes as ramp | **compute**: `protocol.run_bolus(200)` |
| a | blood compartment | `Blood` `V_1 6.28 L` | rounded box, neutral grey, heaviest | draw: `L.box` |
| a | lean compartment | `Lean tissue` `V_2 25.5 L` | rounded box, lighter grey | draw: `L.box` |
| a | fat compartment | `Fat` `V_3 273 L` | rounded box, lighter grey | draw: `L.box` |
| a | clearance | `Clearance` `CL 1.79 L/min` | open arrow leaving blood downward | draw: `L.arrow` |
| a | effect site | `Effect site (brain)` `C_e` | rounded box, one-way inlet | draw: `L.box` |
| a | k_e0 link | `k_e0 = 0.146 min⁻¹` `dC_e/dt = k_e0 (C_1 − C_e)` | single arrow blood→effect, no return | draw: `L.arrow` + `L.text` |
| a | shared-PK note | `Identical under both hypotheses` | small rule + text under the PK group | draw |
| b | H_PK plot | `H_PK  Passive` `Single-valued in C_e` | BIS vs C_e, **blue**, one curve, two arrows | **compute**: `neural.hill_asym` |
| b | H_NI plot | `H_NI  Bistable` `Two branches in C_e` | same axes, **red**, two branches + tint | **compute**: `neural.h_ni_population` |
| b | ΔC_e marker | `ΔC_e` | pale red band between the branch midpoints | compute (from the two loops) |
| b | double well | `Awake` `Unconscious` | three small potentials, tilting | **compute**: cusp potential V(s) |
| b | nesting note | `ΔC_e = 0 recovers H_PK` | small text under the red panel | draw |
| b | monitor delay | `BIS monitor delay` `21.1 s, both models` | one grey block both branches enter | draw: `L.box` |
| b | branch captions | `Response depends on current effect-site concentration` / `…on concentration and previous cortical state` | 5 pt, coloured to the branch | draw |
| c | barrier | `Not supplied to the fit` | thin vertical rule, one gate | draw |
| c | blocked inputs | `True C_e` `Which hypothesis` | two items stopped at the barrier, struck | draw |
| c | passed inputs | `C_1(t)` `BIS(t)` | two traces through the gate | draw |
| c | fitter | `Passive PD model (fitted)` | framed box, neutral, dashed outline | draw: `L.frame` |
| c | fitter internals | `k_e0, C_e50, γ` `Nelder–Mead` `min RMSE(BIS)` | three small rows | draw |
| c | output | `k̂_e0` | one arrow out, split blue/red | draw |
| d | gauge 1 | `Estimation bias` `k̂_e0 / k_e0^true` `1 = unbiased` | axis with a marked null at 1 | draw |
| d | gauge 2 | `Protocol dependence` `k̂_e0,ramp / k̂_e0,bolus` `1 = protocol-independent` `needs no true value` | same axis template | draw |
| d | questions | the two questions, verbatim | set apart below a rule | draw |

## Relations

| From | To | Kind | Drawn as |
|---|---|---|---|
| pump | blood | flow | arrow |
| blood | lean | flow (reversible) | double arrow |
| blood | fat | flow (reversible) | double arrow |
| blood | clearance | flow | open arrow out |
| blood | effect site | flow (one-way) | single arrow, labelled k_e0 |
| effect site | H_PK | drives | arrow, splits |
| effect site | H_NI | drives | arrow, splits |
| H_PK | monitor | flow | arrow (blue) |
| H_NI | monitor | flow | arrow (red) |
| monitor | fitter | flow | two arrows through the gate |
| true C_e | fitter | **blocked** | arrow stopped at the barrier |
| fitter | gauge 1 | flow | arrow |
| fitter | gauge 2 | flow | arrow |

## Conventions

- Time and causality run **left to right** throughout (P8).
- **Blue #1f6fb2 = H_PK passive. Red #c0392b = H_NI bistable.** Carried into every curve, arrow,
  label and symbol that belongs to a hypothesis (P15).
- Everything shared by both hypotheses — PK, effect site, monitor delay, fitter, gauges — is
  **neutral grey** (P16). If it is grey, it is identical under both hypotheses. This is the
  figure's single most load-bearing convention, and it carries key idea 4.
- The two concentration–response panels use **one template**: identical axis ranges (C_e 0–6.5,
  BIS 0–93), identical ticks, identical size, identical C_e50 guide. Only the curve differs (P3).
- Solid line = induction, dashed = recovery, wherever both appear.
- A dotted outline means "model being fitted"; a solid outline means "the simulated truth".

## Negative constraints (must not appear)

- No numeric results anywhere (no fitted values, no ratios, no percentages). Those are Figs 2–4.
- No 3D, no perspective, no rendered object.
- No sentence-style or question-style panel headings (P31) — the two research questions are set
  apart at the figure's end as its conclusion, not used as headings.
- No claim that H_NI is true.
- No value printed for ΔC_e (panel B's window is widened for legibility).
- No equation in panel C or D — the equations are the paper's job; this figure precedes them.
  The single relation dC_e/dt = k_e0(C_1 − C_e) in panel A is the one exception (P19: the governing
  relation at the element it describes), because it defines the parameter the whole study estimates.
