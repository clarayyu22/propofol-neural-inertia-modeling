# Reader test (step 10)

`review=own`, so I did the reading myself, cold, from the 360 px thumbnail before re-reading the
brief.

## What the figure claims, read cold

1. The page is split in two by a heavy black line. The left half is headed "Simulation:
   data-generating model", the right "Analysis: fitted model". Something is being kept apart.
2. Left: a syringe feeds two small curves — one a slow rise and fall, one a spike — which feed a
   three-box compartment diagram and then a box below it.
3. Middle: two framed panels, blue above and red below, each holding a plot of the same shape. The
   red one has a shaded loop; the blue one does not. The red one also has three small wells.
4. A narrow grey strip runs down the right of both, and both panels arrow into it. Being grey and
   shared, it applies to both.
5. Two black arrows cross a gap in the black line. Two red lines run at the line and stop at a
   circle with a slash. Two things get across; two do not.
6. Right: a pair of traces, then a dashed box, then a bold result. Dashed means provisional or
   assumed; solid, earlier, meant real.
7. Far right: two labelled rulers, each with a mark at 1.
8. Two numbered questions close the figure.

## Scored against the brief's key ideas

| Key idea | Conveyed? |
|---|---|
| Research question, hypotheses, workflow, estimation — before any equations | **conveyed** |
| Data-generating model distinguished from the fitted model | **conveyed** — the strongest thing on the page |
| The fit sees only C_1 and BIS, not true C_e or the hypothesis | **conveyed** — the gate and the two stops |
| Same pharmacokinetics under both hypotheses | **partial** — the grey/colour convention carries it, and the bold line says it, but cold I read panel A as "the setup" before I read it as "shared". It only became "shared" once I noticed that the split happens *after* it. |
| Consistent hypothesis colours | **conveyed** |
| The two hypotheses are nested (ΔC_e = 0 recovers H_PK) | **missed cold** — I did not see the small grey note until I looked for it |
| Monitor delay is a common measurement step, not a hypothesis | **conveyed** — grey, shared, both branches enter it |

## False claims or must-not claims implied

- Did I read any curve as a result? **No** — nothing carries a numeric axis value except BIS 93 and
  50, which are scale landmarks, and the rulers are explicitly unmarked except at 1.
- Did I read the figure as saying neural inertia is real? **No** — it ends on questions, and the
  two models are drawn as equals, same size, same template.
- Did I read the bistable window as a measured value? **No** — no number is attached to ΔC_e.
- Did I read the fitted model as a straw man? **No** — but nothing says it is the standard model
  either. *The caption now states it is the conventional published model.*

## Fixes made from this reading

1. **Nesting note was invisible.** `ΔC_e = 0 → H_PK` was grey at 5.6 pt in a corner. Changed to sit
   directly under the red plot in the red hypothesis colour, so it reads as a statement about that
   model rather than a footnote.
2. **"Shared pharmacokinetics" needed one beat longer than it should.** Kept the bold line
   "Identical under both hypotheses" but moved it directly beneath the pharmacokinetic block it
   describes, so the claim touches what it names (P31).
3. No fix needed for anything in the false-claims list.

Not fixed, by choice: the figure is dense on first read. That is inherent to showing a whole study
design in one figure, and the reading order (left to right, fork, rejoin, barrier) held up cold.
