# Brief — Figure 1, Study design and computational workflow

**Mode:** design (a research note + manuscript + code; no reference figure consulted; the project's
existing `figures/fig1_approach.png` was NOT inherited — the user asked for a *new* Figure 1, and a
new design starts from the brief alone. Colour key is newly set here and must then propagate to the
other figures of the paper.)

**Format:** `figure.format = 'journal'`. Double column, **width 183 mm**. Landscape.

**Reader:** anaesthesiology / clinical pharmacology readers and computational-modelling readers.
Both must get it: the first know BIS, propofol, TCI and k_e0 but not stochastic bistability; the
second know dynamical systems but not what BIS is.

## The one sentence a reader must take away

> We simulate the same propofol pharmacokinetics under two different cortical response models —
> passive and bistable — then fit the *same conventional passive model* to both, and ask what the
> fitted k_e0 gets wrong.

## Key ideas (the user's own criteria first, verbatim)

1. "communicate the research question, competing biological hypotheses, simulation workflow, and
   parameter estimation strategy before introducing the mathematical equations" (verbatim)
2. "Clearly distinguish the data-generating model from the fitted model." (verbatim)
3. "The fitting model receives only plasma concentration and BIS, not the true effect-site
   concentration or the identity of the cortical hypothesis." (verbatim)
4. "Emphasize that the same pharmacokinetic parameters are used under both cortical hypotheses."
   (verbatim)
5. "Preserve consistent hypothesis colors throughout the paper." (verbatim) — H_PK blue, H_NI red.
6. The two hypotheses are **nested**: ΔC_e = 0 recovers H_PK exactly. The branches must look like
   one template with one thing changed (P3), not two unrelated models.
7. The BIS monitor delay is a **measurement** step common to both branches — it is controlled for,
   not a hypothesis.

## Claims the figure must NOT imply

- That any curve on the figure is a result, a fit, or measured data. Every curve here is conceptual.
  (The paper's real numbers live in Figs 2–4.) P29.
- That the bistable model is the true one, or that neural inertia is established in humans. The
  manuscript is explicit: "Although our results do not establish whether neural inertia occurs in
  humans". The figure poses questions; it must not answer them.
- That ΔC_e has the specific value used in the results (20 % of C_e50). Panel B is schematic; the
  window is drawn to be *visible*, not to scale. Caption says so.
- That the fitted model is a straw man: it is the standard, published, conventional PD model.
- That plasma hysteresis alone distinguishes the hypotheses — it does not. Both show it.

## Scope

This figure carries **design**, not results. It ends on the two research questions. The ratio
metrics in panel D are drawn as *definitions* (what we compute), with no values on them —
the values are Figs 3 and 4. Parameter values, the Eleveld provenance and the "illustrative"
disclaimers go in `docs/caption.md`, not on the figure.

## Style

No style named by the user beyond "Nature-style: clean, flat, vector, restrained". Chosen look:
flat 2D line-and-tint schematic, neutral grey infrastructure with exactly two saturated hues
carrying the hypotheses (P15, P16). No 3D: there is no physical hero whose geometry matters — the
subject is a workflow and two response functions (P25: "pure logic, circuits and algorithms should
almost never be 3D"). The one object with real physical form, the syringe/pump, is a supporting
prop, drawn flat with the illustrated finish.

Rationale for the colour choice: blue/red is what the user asked for and what the rest of the
paper will use. Blue (#0072B2, Wong) and red (#C0392B) are distinguishable for deuteranopes
and separate in greyscale by value (blue darker), which matters because the two branches are
otherwise identical by construction.
