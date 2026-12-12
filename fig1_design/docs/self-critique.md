# Self-critique (step 9)

Written before fixing anything, against the rubric in `reference/style.md` §4 and P1–P31.

## Faithfulness pass (P28) — every count, polarity, direction, order and connection

Checked against `docs/facts.md`, which is checked against the project's own code.

| Claim the drawing makes | Source | Verdict |
|---|---|---|
| Three body compartments: blood, lean tissue, fat | `pk.py` | correct |
| V_1 6.28, V_2 25.5, V_3 273 L | `pk.py` | correct |
| Clearance leaves **blood only** | `pk.py` `build_M` (CL appears only in row 0) | correct — one arrow, from blood |
| Lean and fat exchange with blood, **not with each other** | `build_M` has zeros at (1,2) and (2,1) | correct — no lean–fat arrow drawn |
| Exchange is bidirectional | Q_2, Q_3 both directions | correct — double-headed arrows |
| Effect site draws from blood and returns nothing | `effect.py` docstring, A[3,0]=ke0, A[0,3]=0 | correct — single-headed arrow, no return |
| true k_e0 = 0.146 min⁻¹ | `effect.py KE0_POP` | correct |
| Ramp rises then falls, peak 5 µg/mL | `protocol.triangular_ce_target` | correct — curve is computed, not drawn |
| Bolus spikes then decays | `protocol.run_bolus` | correct — computed |
| H_PK is single-valued in C_e | `neural.hill_asym` | correct — one curve, both arrows on it |
| H_PK shows a loop against **plasma** C_1 | computed from the same run | correct — and this is the point of the inset |
| H_NI has two branches in C_e | `neural.h_ni_population` | correct — computed loop |
| Three potentials, the third past the fold | u = 0, 0.22, 0.40 vs u_c = 0.3849 | correct — the third has one minimum only |
| BIS monitor delay 21.1 s, applied to both | `neural.bis_delay_minutes`, PAPER L142 | correct — one grey element, both branches |
| Fitter is blind to true C_e and to the hypothesis | PAPER L150, L165 | correct — both stopped at the barrier |
| Free parameters k_e0, C_e50, γ | PAPER L150 | correct |
| Nelder–Mead minimising BIS RMSE | PAPER L150 | correct |
| Metric 1 = k̂/k_true, metric 2 = ramp/bolus | PAPER L150, L203 | correct |

**No count, direction or connection contradicts the source.** Three places where the drawing is
deliberately less specific than the model, each declared in the caption:

1. **Compartment boxes are not drawn to scale.** Fat is 43× the volume of blood; the boxes are
   equal. This is the standard convention for compartment diagrams, and scaling them would make
   blood illegible. Caption says the boxes are not to scale.
2. **ΔC_e on the red plot marks the induction–recovery separation of the population**, which is
   wider than the intrinsic bistable window of a single cortical unit that the symbol denotes in
   the text. Caption states this.
3. **The bistable window drawn is 60 % of C_e50, not the 20 % used in the results.** Chosen so the
   loop is visible at 24 mm panel width. Caption states this and says the panel is schematic.

## Problems found, and what I did

1. **C_1(t) appears to leave the BIS-monitor bar.** The two output arrows started level with, and
   partly inside, the grey "BIS monitor delay" strip, which could be read as the monitor delaying
   plasma concentration as well as BIS. It does not — the delay is applied to BIS only.
   *Fixed* by starting both arrows clear of the strip; *and* the caption now says the delay applies
   to BIS only. **Residual risk accepted:** a fully unambiguous fix needs a separate routed path
   for C_1 from the pharmacokinetic block, which would add a long line across the figure and cost
   more in clarity than it buys. Recorded here so the next revision can reconsider.
2. **Text was below the 5 pt floor** in eight labels (gate FAIL). Fixed: nothing is now under 5 pt,
   median label 5.6 pt.
3. **Captions overflowed their boxes** in the red branch. Fixed by wrapping to two lines.
4. **The blocked items sat inside panel B**, implying they were outputs of the cortex rather than
   of the simulation as a whole. Fixed: they now sit in the band below panel B, level with nothing
   else, and run to the barrier.
5. **Volume labels collided with the clearance and k_e0 arrows.** Fixed by moving each volume
   inside its own compartment box, which also removed three floating labels (P31).
6. **Panel-letter collisions** (the B read as a P in draft B). Fixed by insetting every panel's
   artwork.
7. **The figure explained too much in labels.** Cut: "fitted against known truth", "fitted against
   fitted", "One curve: induction and recovery coincide", "Two branches: the cortex keeps its
   previous state", "true value", "free:". Word count 196 → 195 after adding the plasma inset's
   labels, i.e. the cuts paid for new content rather than reducing the total.

## Rubric (1–5)

| Criterion | Score | Note |
|---|---|---|
| Reads at final size | 4 | Median label 5.6 pt. Legible at 183 mm and inside the journal's 5–7 pt house range, but below the 11.3 pt the gate measures on published Fig. 1s. See "known deviations". |
| Takeaway | 5 | The barrier carries it: same simulation, one blind fit. |
| Faithful | 5 | Table above; every curve computed from the project's own modules. |
| Correct | 5 | Directions, counts and the bifurcation all check out. |
| Links | 5 | Blue/red carried into every curve, arrow, label and symbol; grey marks everything shared. |
| Economy | 3 | 0.90 words/cm², above the 0.20–0.45 calibration. Four of the long labels are the user's own requested text, kept verbatim. See below. |
| Craft | 4 | Alignment and weights consistent. The bottom band of the left region is sparse. |

## Known deviations from the gate, and why

- **Panel letters A–D, not a–d.** The user asked for A–D. Deliberate.
- **Four "caption-like" labels.** Two are the branch captions the user specified verbatim
  ("Response depends on current effect-site concentration." / "…on concentration and previous
  cortical state."); two are the research questions the user asked the figure to end on. All four
  are requested content, so they stay on the figure rather than moving to the caption.
- **Word density above calibration.** This figure carries a whole study design — administration,
  pharmacokinetics, two competing cortical models, a blinded fit and two metrics. The calibration
  comes from single-mechanism schematics. Everything that was genuinely explanation has been moved
  to `docs/caption.md`; what remains names things.
- **Label size below the published median.** The alternative the gate suggests, drawing at 120 or
  136 mm, would not hold four panels of this content. Within 183 mm the choice is smaller type or
  fewer panels, and the panels are the user's specification.
