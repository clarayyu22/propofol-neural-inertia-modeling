"""Figure 3: concentration-response hysteresis against plasma and effect site.

Same simulation as the original figures.py:fig2_loops -- ramp rate
0.5 ug/mL/min, bistable window 1.2 ug/mL, 400 cortical units, seed 3, and
NO BIS monitor delay on either trace. The plotted BIS is therefore the
instantaneous cortical response, so every loop shown here is intrinsic to the
model and none of it is measurement-induced.
"""
import numpy as np
import matplotlib.pyplot as plt
import figstyle as FS
from figstyle import BLUE, RED, INK, MID

import protocol, effect, neural

FS.use()

RATE = 0.5          # ug/mL/min
WINDOW = 1.2        # ug/mL  (absolute bistable window)
SEED = 3
DT = 0.05


def _arrow(ax, x, y, frac, color, size=13):
    """Direction-of-travel arrowhead at a fraction along a trajectory."""
    n = len(x)
    i = int(np.clip(frac * n, 1, n - 2))
    ax.annotate("", xy=(x[i + 1], y[i + 1]), xytext=(x[i - 1], y[i - 1]),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0,
                                mutation_scale=size, fc=color, ec=color))


def fig3_hysteresis(stem="fig3_hysteresis"):
    run = protocol.run_protocol(RATE, dt=DT)
    ce = effect.ce_from_c1(run["c1"], DT, effect.KE0_POP)
    c1 = np.asarray(run["c1"])
    rng = np.random.default_rng(SEED)
    y_pk = neural.hill_asym(ce)
    y_ni = neural.h_ni_population(ce, DT, WINDOW, neural.SWITCH_CV_CAL,
                                  sigma=0.2, ce_c=neural.CE_C_CAL,
                                  n_units=400, rng=rng)
    kpk = int(np.argmax(ce))                      # induction | recovery

    fig, ax = plt.subplots(1, 2, figsize=(FS.TEXTWIDTH_IN, 3.05))
    fig.subplots_adjust(left=0.085, right=0.985, top=0.80, bottom=0.155,
                        wspace=0.26)

    for a, x, xl, ttl, letter in [
            (ax[0], c1, r"Plasma concentration $C_1$ ($\mu$g mL$^{-1}$)",
             "Plasma concentration\u2013response", "A"),
            (ax[1], ce, r"True effect-site concentration $C_e$ "
                        r"($\mu$g mL$^{-1}$)",
             "Effect-site concentration\u2013response", "B")]:
        for y, col in ((y_pk, BLUE), (y_ni, RED)):
            a.plot(x[:kpk + 1], y[:kpk + 1], color=col, lw=1.6, zorder=3)
            a.plot(x[kpk:], y[kpk:], color=col, lw=1.5, ls=(0, (4, 2)),
                   zorder=3)
            _arrow(a, x[:kpk + 1], y[:kpk + 1], 0.55, col)
            _arrow(a, x[kpk:], y[kpk:], 0.45, col)
        a.plot(x[0], y_pk[0], "o", ms=6, mfc="white", mec=INK, mew=1.3,
               zorder=6)
        a.plot(x[0], y_ni[0], "o", ms=6, mfc="white", mec=INK, mew=1.3,
               zorder=6)
        a.plot(x[-1], y_pk[-1], "s", ms=6, color=INK, zorder=6)
        a.plot(x[-1], y_ni[-1], "s", ms=6, color=INK, zorder=6)
        a.set_xlabel(xl)
        a.set_title(ttl, fontsize=9, pad=5)
        a.set_ylim(25, 100)
        a.set_yticks([30, 40, 50, 60, 70, 80, 90, 100])
        FS.panel(a, letter, dx=-0.13, dy=1.05)
    ax[0].set_ylabel("BIS")
    ax[1].set_ylabel("BIS")

    h = [plt.Line2D([], [], color=BLUE, lw=1.8),
         plt.Line2D([], [], color=RED, lw=1.8),
         plt.Line2D([], [], color=INK, lw=1.5),
         plt.Line2D([], [], color=INK, lw=1.5, ls=(0, (4, 2))),
         plt.Line2D([], [], color=INK, lw=0, marker="o", ms=6, mfc="white",
                    mec=INK, mew=1.3),
         plt.Line2D([], [], color=INK, lw=0, marker="s", ms=6)]
    lab = ["Passive response", "Bistable response", "Induction", "Recovery",
           "Start", "End"]
    fig.legend(h, lab, loc="upper center", bbox_to_anchor=(0.54, 1.005),
               ncol=6, fontsize=8, handlelength=1.5, columnspacing=1.3,
               handletextpad=0.5)

    FS.save(fig, stem)
    return dict(rate=RATE, window=WINDOW,
                window_pct=100 * WINDOW / neural.CE50,
                monitor_delay=False, ce_end=float(ce[-1]),
                bis_pk_start=float(y_pk[0]), bis_pk_end=float(y_pk[-1]),
                bis_ni_start=float(y_ni[0]), bis_ni_end=float(y_ni[-1]))


if __name__ == "__main__":
    r = fig3_hysteresis()
    for k, v in r.items():
        print(f"  {k:16s} {v}")
