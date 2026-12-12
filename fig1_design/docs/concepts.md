# Structure and concepts

## Structure (the skeleton, named before any concept)

**Pipeline with a controlled comparison embedded mid-stream, and a knowledge barrier across it.**

Not a plain pipeline: the heart of the study is that two cases enter the *same* downstream
machinery. So the skeleton is one spine (administration → PK → effect site) that **forks** into two
branches differing in exactly one thing (the cortex), **rejoins** at a shared measurement step, and
then passes through a **barrier** into an analysis stage that cannot see which branch it came from.
The barrier is the study design. Everything else serves it.

Why this and not the alternatives: a plain left-to-right pipeline (P8) loses the controlled
comparison; a pure matched-pair grid (P3) would duplicate the shared fitter and so imply that the
two hypotheses get different analyses, which is the opposite of the method.

Link between the branches: one template, one changed thing (P3). Both concentration-response
panels use identical axes, identical ranges, identical tick positions and identical C_e50 marker.
Only the curve topology differs (single-valued vs two-branch loop). The red panel is literally the
blue panel with the loop opened.

---

## Concept 1 — "Four columns, fork and rejoin"

Panels A B C D as four columns across 183 mm. A: syringe/pump + two protocol insets feeding one
3-compartment PK block + effect site. B: forks into a blue row and a red row, each a C_e–BIS plot,
rejoining into a shared grey "BIS monitor delay" element. C: one fitter box with a blinding gate on
its input. D: two ratio definitions + the two questions.

5-second takeaway: good — the fork and rejoin read instantly.
True to the physics: yes.
Draws the state, not just the parts (P1): yes — the signal's state is drawn on the path as insets
(C_e(t) shapes, the response curves, the simulated traces).
Mapping / controlled comparison (P2, P3): the comparison is explicit; the abstraction–realisation
mapping is weaker (no equation-to-object pairing beyond labels).
Explains or impresses (P4): explains. Correct for a Fig. 1.
**Risk:** four equal columns at 183 mm gives ~44 mm each; panel B must hold two plots *and* a double
well, so B will be cramped unless it is given more width than its neighbours.

## Concept 2 — "Two-lane highway"

Two full-width horizontal lanes, blue above and red below, each running administration → cortex →
fit → evaluate, sharing only a PK header.

5-second takeaway: strong.
**Fatal flaw:** it duplicates the fitter and the evaluation per lane, which asserts that each
hypothesis gets its own analysis. The method is the exact opposite — one fitter, blind to the
branch. It contradicts key ideas 2 and 3. Also doubles the ink for no added information.
**Rejected.**

## Concept 3 — "Hub and spokes"

PK at the centre, hypotheses as wings, fitter below, questions around the rim.

Compact, but there is no reading order, and the process is strictly sequential (P8). A reader cannot
tell where to start. **Rejected.**

## Concept 4 — "Two worlds, divided"

The figure is split into two visibly distinct regions by a vertical barrier running its full height:
a left region, **"Simulation: data-generating model"** (panels A and B, ~60 % of the width), and a
right region, **"Analysis: fitted model"** (panels C and D, ~40 %). The barrier is drawn as a real
object — a wall with one gate in it — and the things that do *not* get through (true C_e, the
identity of the hypothesis) are drawn arriving at the wall and stopping, while C_1(t) and BIS(t)
pass through the gate.

5-second takeaway: very strong, and it is the *right* takeaway — the whole study is "the analyst
cannot see which world generated the data".
True to the physics: yes.
P1 state drawn: yes, same as concept 1.
P2/P3: the controlled comparison survives inside the left region; the barrier adds the
truth-vs-inference mapping that concept 1 lacks.
P4: explains.
P10 (group by function, named for its role): the two named regions are exactly this.
**Risk:** the barrier is a strong device and could read as decoration if drawn heavily; it must be
quiet (a thin rule + a gate), not a cartoon brick wall.

---

## Decision

Take **Concept 1** and **Concept 4** to full drafts (`figure_a.js`, `figure_b.js`) and choose
between them at print size (step 6). They differ in the one thing worth testing: whether the
truth/analysis split should be a *structural division of the page* (4) or just another step in the
chain (1). Concepts 2 and 3 are rejected above and not drafted.

Both drafts share: the panel-B template, the colour key, the protocol insets, and the panel-D
content. Those are built in `figure/parts.js` so the two drafts differ only in composition.
