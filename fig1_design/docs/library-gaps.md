# Library gaps

Parts drawn by hand in `figure/parts.js` because no library part fitted.

| Part | Why the library did not cover it |
|---|---|
| `frame` / `tickY` / `tickX` | `L.plot` draws arrowed axes and has no tick labels or axis-guide lines. These panels need an L-shaped axis with named ticks at BIS 93 and 50 and a dashed *C*ₑ₅₀ guide, and the same template must be reused exactly across two panels for the controlled comparison, so a thin local wrapper was the right call. |
| `passivePlot`, `bistablePlot`, `plasmaPlot` | Concentration–response curves with a shaded hysteresis region between two branches, and direction chevrons placed at a given fraction along a path. `L.plot` has no fill-between and no on-path arrowheads. |
| `wells` | A row of cusp potentials at increasing tilt, with the state ball sitting in the surviving minimum and falling once the fold is passed. `reference/lib-bio.md` lists "an energy landscape drawn over a track" as not yet in the library. **This is the clearest candidate for promotion**: a bistable-landscape part with a tilt parameter would serve any paper on hysteresis, criticality or cell-fate decisions. |
| `protocolInset`, `traces` | Small unlabelled time-series strips sharing one x-axis, with one trace per hypothesis. Close to `L.plot` but needed a shared time axis across two stacked strips. |
| `gauge` | A ratio axis with a marked null and no data on it. Nothing in the library draws "here is the metric and its null value" without also plotting a value, which this figure must not do. |
| `chevronOn` | Places `L.chevron` at a fraction along an arbitrary polyline. `L.beamPath` does this for beams only. A general "arrowhead at fraction t of this path" helper would be widely useful. |
