# Facts — every number and label on Figure 1, with its source

Sources are files in this project. `PAPER` = `paper.tex`. Line references are to the code as of
2026-12-11.

## Pharmacokinetics (panel A)

| Item | Value | Source |
|---|---|---|
| Model | three-compartment, Eleveld et al. 2018 reference individual (35 y, 70 kg, 170 cm, male, arterial) | `pk.py` docstring |
| Compartment 1 | blood / central, V_1 = 6.28 L | `pk.py` `V1` |
| Compartment 2 | lean tissue, V_2 = 25.5 L | `pk.py` `V2` |
| Compartment 3 | fat, V_3 = 273 L | `pk.py` `V3` |
| Clearance | CL = 1.79 L/min, from blood only | `pk.py` `CL` |
| Exchange | Q_2 = 1.83 L/min (corrigendum value, not 1.75), Q_3 = 1.11 L/min | `pk.py` `Q2`, `Q3` |
| Drug | propofol, intravenous | PAPER L45 |

**Drawn on the figure:** "Blood", "Lean tissue", "Fat", "Clearance", "V_1 6.28 L", "V_2 25.5 L",
"V_3 273 L", "CL 1.79 L/min". Q_2 and Q_3 are drawn as the exchange arrows but their values are
NOT labelled (they would crowd the panel; they are in the caption).

## Effect site (panel A)

| Item | Value | Source |
|---|---|---|
| Relation | dC_e/dt = k_e0 (C_1 − C_e) | `effect.py` docstring; PAPER eq. L112 |
| True k_e0 | 0.146 min^-1 | `effect.py` `KE0_POP`; PAPER L112 |
| Time constant | 1/k_e0 = 6.9 min | PAPER L118 ("6.9 min") |
| One-way | effect compartment draws from central, returns nothing | `effect.py` docstring |
| C_1 | plasma (central) concentration | `pk.py` |
| C_e | effect-site concentration | `effect.py` |

**Drawn:** "Effect site (brain)", "dC_e/dt = k_e0 (C_1 − C_e)", "k_e0 = 0.146 min^−1",
"true value", "C_1 plasma", "C_e effect site".

## Protocols (panel A)

| Item | Value | Source |
|---|---|---|
| Ramp | target constant rate of rise of C_e, triangular up then down | `protocol.py` docstring, `triangular_ce_target` |
| Ramp rates | 0.1, 0.3, 0.5, 0.7, 0.9 µg/mL/min (five) | `protocol.py` `DOUFAS_RATES`; PAPER L148 |
| Ramp peak | C_e = 5.0 µg/mL | `protocol.py` `PEAK_CE` |
| Ramp realisation | non-negative infusion schedule, pump clamped at I ≥ 0 | `protocol.py` docstring |
| Observed until | C_e < 0.8 µg/mL | `protocol.py` `RECOVER_TO`; PAPER L148 |
| Bolus | 200 mg over 30 s | PAPER L148; `bolus_limit.py` `--dose` default 200.0 |

**Drawn:** "Ramp", "0.1–0.9 µg/mL/min", "Bolus", "200 mg / 30 s", "Infusion pump", and the axis
labels "C_e" and "Time" on the two protocol insets. The insets' curve *shapes* are schematic
(triangular ramp; spike-and-decay bolus) and are labelled as schematic in the caption.

## Pharmacodynamics — passive, H_PK (panel B, blue)

| Item | Value | Source |
|---|---|---|
| Form | asymmetric two-slope Hill curve of C_e | `neural.py` `hill_asym` |
| C_e50 | 3.08 µg/mL | `neural.py` `CE50`; PAPER L124 |
| Slopes γ | 1.89 below C_e50, 1.47 above | `neural.py` `GAMMA_LOW`, `GAMMA_HIGH`; PAPER L125 |
| BIS baseline (awake) | 93.0 | `neural.py` `BIS_BASELINE`; PAPER L125 |
| BIS awake / deep | ≈93 awake, ≤40 deep anaesthesia | PAPER L47 |
| Single-valued | one concentration always gives one response | PAPER L125–126 |

**Drawn:** "H_PK  Passive", "Single-valued in C_e", "BIS", "C_e", "93", "50", "C_e50", "Induction",
"Recovery", "Response depends on current effect-site concentration".
The blue curve IS computed from `hill_asym` with the published parameters — not sketched (P29).

## Pharmacodynamics — bistable, H_NI (panel B, red)

| Item | Value | Source |
|---|---|---|
| Model | stochastic cusp, τ_n ds = (−s³ + a s − β(C_e − C_c)) dt + σ dW | `neural.py` docstring; PAPER L133–135 |
| State sign | s > 0 awake, s < 0 unconscious | `neural.py` docstring |
| Bistable while | \|u\| < u_c = 2(a/3)^{3/2} | PAPER L140 |
| Window | ΔC_e = (4/β)(a/3)^{3/2} | PAPER L141–142 |
| Nesting | ΔC_e = 0 recovers H_PK exactly | PAPER L142 |
| Units | 400 cortical units, lognormal switching thresholds, averaged | PAPER L142 |
| Calibration | spread calibrated to match the Eleveld concentration–response slope | PAPER L142; `neural.py` `CE_C_CAL`, `SWITCH_CV_CAL` |

**Drawn:** "H_NI  Bistable", "Two branches in C_e", "ΔC_e", "Induction", "Recovery", "Awake",
"Unconscious", "ΔC_e = 0 recovers H_PK",
"Response depends on concentration and previous cortical state".
The double-well inset is the cusp potential V(s) = s⁴/4 − a s²/2 + u s, drawn at three tilts; it is
a textbook functional form drawn as such (P29 "when not"), and the caption says it is illustrative.
**No numeric value of ΔC_e is drawn** — panel B's window is widened for visibility and labelled
schematic in the caption. (The results used 20 % of C_e50; that is Figs 3–4, not here.)

## Measurement (panel B, shared)

| Item | Value | Source |
|---|---|---|
| BIS monitor delay | 15 + exp(0.0517 × age) seconds | `neural.py` `bis_delay_minutes`, `Q6_DELAY`; PAPER L142 |
| At age 35 | 21.1 s | PAPER L142; `neural.py` `AGE_REF` |
| Applied to | both hypotheses identically | PAPER L142 ("Including this delay in both models controls for delays introduced by the measurement process") |

**Drawn:** "BIS monitor delay", "21.1 s, both models".

## Fitting (panel C)

| Item | Value | Source |
|---|---|---|
| Fitted model | the conventional passive PD model | PAPER L150 |
| Inputs | simulated plasma concentration and BIS | PAPER L150 |
| Free parameters | k_e0, C_e50, γ | PAPER L150 |
| Objective | minimise root-mean-square BIS error | PAPER L150 |
| Optimiser | Nelder–Mead | PAPER L150 |
| Withheld | true C_e is not measurable; its estimate depends on k_e0 | PAPER L165 |
| Validation | recovers true k_e0 within 1.2 % on noiseless passive data | PAPER L152 |

**Drawn:** "Passive PD model (fitted)", "C_1(t)", "BIS(t)", "Nelder–Mead", "min RMSE(BIS)",
"k_e0, C_e50, γ", "k̂_e0", "True C_e", "Which hypothesis", "not supplied".

## Evaluation (panel D)

| Item | Value | Source |
|---|---|---|
| Q1 metric | k̂_e0 / k_e0^true | PAPER L150 ("ratio of the fitted to the true k_e0") |
| Q2 metric | k̂_e0,ramp / k̂_e0,bolus | PAPER L203 |
| Q2 needs no truth | the ratio of two fits requires no known true value | PAPER L205 ("without requiring knowledge of the true k_e0") |
| Question 1 | does ignoring bistability bias the estimates | PAPER L38, L55 |
| Question 2 | can the protocol reveal it | PAPER L38, L55 |

**Drawn:** "Estimation bias", "k̂_e0 / k_e0^true", "1 = unbiased", "Protocol dependence",
"k̂_e0,ramp / k̂_e0,bolus", "1 = protocol-independent", "needs no true value",
"Does ignoring neural bistability bias conventional pharmacodynamic parameter estimates?",
"Can changing the administration protocol help detect this bias?"

**No numeric results are drawn in panel D.** The gauges show the definition and the null value (1),
not the findings. Findings are Figs 3 and 4.

## Region headings

"Simulation: data-generating model" and "Analysis: fitted model" — noun phrases (P31). Source: the
method as described in PAPER L59 and L150.

## Invented / chosen, not from a source

- The *visual* width of ΔC_e in panel B (chosen for legibility, not to scale) — caption says so.
- The shapes of the two protocol insets (qualitatively right: triangular ramp, spike-and-decay
  bolus) — these ARE computed from the project's own `pk.py` + `protocol.py`, see
  `figure/data/README.md`, so they are not invented after all.
- The syringe/pump drawing (a generic infusion pump, library part `D.syringe`).
- Colours: #0072B2 blue for H_PK, #C0392B red for H_NI. A choice, newly set by this figure.


---

## Every string that appears on the figure

The final gate checks this list against the render. Each entry is sourced above.

- "Simulation: data-generating model"
- "Analysis: fitted model"
- "A"
- "Infusion pump"
- "Ramp"
- "0.1–0.9 µg/mL/min"
- "Bolus"
- "200 mg / 30 s"
- "Three-compartment PK"
- "Lean25.5 L"
- "Blood6.28 L"
- "Fat273 L"
- "Clearance"
- "1.79 L/min"
- "true ke0"
- "0.146 min−1"
- "Effect site"
- "brain, Ce"
- "dCe/dt = ke0(C1 − Ce)"
- "Identical under both hypotheses"
- "B"
- "HPK  Passive"
- "Single-valued in Ce"
- "effect site Ce"
- "BIS"
- "93"
- "50"
- "Ce50"
- "induction"
- "recovery"
- "plasma C1"
- "a loop appears"
- "Response depends on current effect-site concentration."
- "HNI  Bistable"
- "Two branches in Ce"
- "ΔCe"
- "increasing drug ⟶"
- "awake well vanishes"
- "Response depends on concentrationand previous cortical state."
- "ΔCe = 0 → HPK"
- "BIS monitor delay"
- "21.1 s, both models"
- "C"
- "Simulated data"
- "C1(t)  plasma"
- "BIS(t)"
- "Time"
- "Passive PD model (fitted)"
- "assumes no bistability"
- "receives"
- "C1(t),   BIS(t)"
- "not given"
- "true Ce,  the hypothesis"
- "dCe/dt = k̂e0(C1 − Ce)"
- "BIS = Hill(Ce; Ĉe50, γ̂)"
- "Nelder–Mead, min RMSE(BIS)"
- "estimate  k̂e0"
- "D"
- "Estimation bias"
- "k̂e0 / ke0true"
- "1"
- "under"
- "over"
- "1 = unbiased"
- "needs the true value"
- "Protocol dependence"
- "k̂e0,ramp / k̂e0,bolus"
- "ramp lower"
- "ramp higher"
- "1 = protocol-independent"
- "needs no true value"
- "C1(t)"
