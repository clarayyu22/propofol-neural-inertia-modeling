# Retired figure pipeline

Superseded on 2026-12-11. Nothing here is referenced by `paper.tex`.

| File | Was |
|---|---|
| `figures_legacy.py` | the original plotting module for all four figures |
| `fig1_approach.png` | old Figure 1, now Figure 2 (`fig2a_pk.pdf` + `fig2bc_spectral_cortex.pdf`) |
| `fig2_loops.png` | old Figure 2, now Figure 3 (`fig3_hysteresis.pdf`) |
| `fig3_ke0_by_rate.png` | old Figure 3, now Figure 4 (`fig4_rate.pdf`) |
| `fig4_ramp_vs_bolus.png` | old Figure 4, now Figure 5 (`fig5_protocol.pdf`) |

**`paper_long_backup.tex` still points at `figures/<these>.png`.** It will not
compile as written. Either repoint those four `\includegraphics` lines at
`archive/`, or leave the backup as a text-only record.

This whole folder is safe to delete once you are happy with the new figures:

    rm -rf archive
