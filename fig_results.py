"""Figures 4 and 5 of the paper: parameter-estimation results.

Every number is read from the simulation output JSON written by
rate_resolved.py, bolus_limit.py and bolus_scan.py. Nothing is re-fitted or
re-typed here, and nothing is digitised from an earlier figure.
"""
import json
import numpy as np
import matplotlib.pyplot as plt
import figstyle as FS
from figstyle import BLUE, ORANGE, RED, PURPLE, GREYBL, INK, MID, FAINT

FS.use()


# ====================================================================== Fig 4
def fig4_rate(path="rate_resolved.json", stem="fig4_rate"):
    """Fitted k_e0 against ramp rate, three simulation conditions.

    rate_resolved.py: median over 6 virtual subjects; band = 25th-75th
    percentile (IQR) over those subjects. Subjects differ in true ke0
    (101% CV) and Ce50 (52% CV), Eleveld inter-individual variability, and
    each carries independent BIS observation noise (SD 8.03).
    """
    d = json.load(open(path))
    rates = np.array(d["rates"])
    w_pct = 100 * d["W4"] / 3.08

    fig, ax = plt.subplots(figsize=(FS.TEXTWIDTH_IN * 0.60, 2.85))
    ax.axhline(1.0, color=INK, ls="--", lw=1.0, zorder=1)
    ax.text(rates[-1], 1.015, "True parameter value", fontsize=8.5,
            ha="right", va="bottom", color=INK)

    for hyp in ("H_PK", "H_PKp", "H_NI"):
        f, col = d["fig4"][hyp], FS.HYP[hyp]
        ax.fill_between(rates, f["lo"], f["hi"], color=col, alpha=0.16, lw=0,
                        zorder=2)
        ax.plot(rates, f["median"], "o-", color=col, lw=1.8, ms=5.5,
                mec="white", mew=0.8, label=FS.HYP_LABEL[hyp], zorder=3)

    ni = np.array(d["fig4"]["H_NI"]["median"])
    under = 100 * (1 - ni.mean())
    ax.annotate(f"bistability underestimates\n$k_{{e0}}$ by $\\approx${under:.0f}%",
                xy=(0.3, ni[1]), xytext=(0.32, 0.68),
                fontsize=8.5, color=RED, ha="center",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.0,
                                shrinkA=2, shrinkB=4))

    ax.set_xlabel(r"Effect-site ramp rate ($\mu$g mL$^{-1}$ min$^{-1}$)")
    ax.set_ylabel(r"Normalized fitted rate  $\hat{k}_{e0}/k_{e0}^{\mathrm{true}}$")
    ax.set_xticks(rates)
    ax.set_ylim(0, 1.22)
    ax.set_xlim(0.04, 0.96)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.01, -0.02), fontsize=8,
              handlelength=1.8, labelspacing=0.35)
    ax.set_title(f"bistable window {w_pct:.0f}% of " r"$C_{e50}$;  "
                 "median of 6 virtual subjects, band = IQR",
                 fontsize=8.4, color=MID, pad=6)
    fig.tight_layout()
    FS.save(fig, stem)
    return dict(under_pct=under, window_pct=w_pct)


# ====================================================================== Fig 5
def fig5_protocol(lim="bolus_limit.json", scan="bolus_scan.json",
                  stem="fig5_protocol"):
    """Protocol dependence of the fitted k_e0, two panels.

    A: bolus_limit.json -- per-subject joint ramp fit vs bolus fit, 8 subjects.
    B: bolus_scan.json  -- ramp/bolus ratio against bistable window, 2 doses,
       median over 6 subjects (no replicate-level values stored).
    """
    d = json.load(open(lim))
    rows = json.load(open(scan))
    w_pct = 100 * d["window"] / 3.08

    fig, (axB, axC) = plt.subplots(
        1, 2, figsize=(FS.TEXTWIDTH_IN, 2.85),
        gridspec_kw=dict(wspace=0.30, left=0.085, right=0.988,
                         top=0.855, bottom=0.175))

    # ------------------------------------------- A: ramp vs bolus fits
    axB.axhline(1.0, color=INK, ls="--", lw=1.0, zorder=1)
    axB.text(1.56, 1.015, "True value", fontsize=8, ha="right", va="bottom")
    rng = np.random.default_rng(0)
    for hyp, col, lab in (("H_PKp", ORANGE, "Passive, monitor delay"),
                          ("H_NI", RED, "Bistable, monitor delay")):
        r, b = d["results"][hyp]["ramp"], d["results"][hyp]["bolus"]
        for xc, vals in ((0, d["results"][hyp]["ramp_all"]),
                         (1, d["results"][hyp]["bolus_all"])):
            axB.plot(xc + rng.uniform(-0.09, 0.09, len(vals)), vals, "o",
                     ms=3.0, color=col, alpha=0.35, mec="none", zorder=2)
        axB.plot([0, 1], [r, b], "-", color=col, lw=1.8, zorder=3)
        axB.plot([0, 1], [r, b], "o", color=col, ms=7.5, mec="white",
                 mew=1.2, zorder=4, label=lab)
        axB.annotate(f"{r:.2f}", (0, r), textcoords="offset points",
                     xytext=(-11, -2), ha="right", fontsize=8.5, color=col)
        axB.annotate(f"{b:.2f}", (1, b), textcoords="offset points",
                     xytext=(11, -2), ha="left", fontsize=8.5, color=col)
    axB.set_xticks([0, 1])
    axB.set_xticklabels(["Ramp\n(joint fit, 5 rates)", "Bolus\n(single fit)"])
    axB.set_xlim(-0.62, 1.62); axB.set_ylim(0.15, 1.18)
    axB.set_ylabel(r"$\hat{k}_{e0}/k_{e0}^{\mathrm{true}}$")
    axB.set_title(f"{d['dose']:.0f} mg bolus,  window {w_pct:.0f}% of "
                  r"$C_{e50}$" "\nmedian of 8 subjects (dots)",
                  fontsize=8.0, color=MID, pad=5, linespacing=1.3)
    axB.legend(loc="lower center", fontsize=7.6, handlelength=1.4,
               bbox_to_anchor=(0.5, -0.02), labelspacing=0.3)
    FS.panel(axB, "A", dx=-0.19, dy=1.10)

    # ------------------------------------------- B: robustness scan
    axC.axhline(1.0, color=INK, ls="--", lw=1.0, zorder=1)
    axC.text(42, 1.02, "Identical under both protocols", fontsize=7.6,
             ha="right", va="bottom", color=INK)
    for dose, mark, ls, mfc in ((150.0, "s", (0, (4, 2)), "white"),
                                (200.0, "o", "-", RED)):
        ctl = [x for x in rows if x["dose"] == dose and x["hyp"] == "H_PKp"][0]
        ni = sorted([x for x in rows if x["dose"] == dose
                     and x["hyp"] == "H_NI"], key=lambda x: x["window"])
        xs = [0.0] + [100 * x["window"] for x in ni]
        ys = [ctl["ratio"]] + [x["ratio"] for x in ni]
        axC.plot(xs, ys, ls=ls, color=RED, lw=1.5, zorder=2)
        axC.plot(xs[1:], ys[1:], marker=mark, ls="none", color=RED, ms=6,
                 mfc=mfc, mec=RED, mew=1.3, zorder=4,
                 label=f"Bistable, {dose:.0f} mg bolus")
        axC.plot(xs[0], ys[0], marker=mark, ls="none", color=ORANGE, ms=6,
                 mfc=("white" if mfc == "white" else ORANGE), mec=ORANGE,
                 mew=1.3, zorder=5)
    axC.plot([], [], "o", color=ORANGE, ms=6, mec=ORANGE, mew=1.3,
             ls="none", label="Passive control (0% window)")
    axC.set_xticks([0, 5, 20, 40])
    axC.set_xlabel(r"Bistable window (% of $C_{e50}$)")
    axC.set_ylabel(r"$\hat{k}_{e0,\mathrm{ramp}}\,/\,\hat{k}_{e0,\mathrm{bolus}}$")
    axC.set_xlim(-2.5, 44); axC.set_ylim(0.93, 2.02)
    axC.legend(loc="upper left", fontsize=7.6, handlelength=1.6,
               labelspacing=0.3, borderaxespad=0.2)
    axC.set_title("median of 6 virtual subjects", fontsize=8.0, color=MID,
                  pad=5)
    FS.panel(axC, "B", dx=-0.19, dy=1.10)

    FS.save(fig, stem)
    return dict(window_pct=w_pct, dose=d["dose"])


if __name__ == "__main__":
    print("Figure 4"); print(" ", fig4_rate())
    print("Figure 5"); print(" ", fig5_protocol())
