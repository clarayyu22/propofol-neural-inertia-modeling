"""Figures 4 and 5 of the paper: parameter-estimation results.

Every number is read from the simulation output JSON written by
rate_resolved.py and protocol_stats.py. Nothing is re-fitted or re-typed here,
and nothing is digitised from an earlier figure.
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

    rate_resolved.py: median over the virtual subjects (count read from the
    JSON); band = 25th-75th percentile (IQR) over those subjects, and every
    subject-level estimate is stored in fig4[hyp]["all"].  Subjects differ in
    true ke0
    (101% CV) and Ce50 (52% CV), Eleveld inter-individual variability, and
    each carries independent BIS observation noise (SD 8.03).
    """
    d = json.load(open(path))
    rates = np.array(d["rates"])
    w_pct = 100 * d["W4"] / 3.08
    n = d.get("subjects", d["fig4"]["H_NI"].get("n", 6))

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
                 f"median of {n} virtual subjects, band = IQR",
                 fontsize=8.4, color=MID, pad=6)
    fig.tight_layout()
    FS.save(fig, stem)
    return dict(under_pct=under, window_pct=w_pct)


# ====================================================================== Fig 5
def _pick(rows, **kw):
    """The single row of protocol_stats.json matching every given field."""
    hit = [r for r in rows
           if all(r[k] == v for k, v in kw.items())]
    assert len(hit) == 1, (kw, len(hit))
    return hit[0]


def fig5_protocol(stats="protocol_stats.json", stem="fig5_protocol"):
    """Protocol dependence of the fitted k_e0, two panels.

    Both panels read protocol_stats.py's paired design: the same virtual
    subjects under every configuration, every subject-level estimate stored.

    A: ramp (joint fit, five rates) vs bolus at the headline configuration,
       one dot per subject, medians with bootstrap 95% CIs.
    B: within-subject ramp/bolus ratio against bistable window, two doses,
       median over subjects with bootstrap 95% CIs.
    """
    d = json.load(open(stats))
    rows, n = d["rows"], d["subjects"]
    head_dose, head_win = 200.0, 0.20
    nom = dict(tau_n=0.5, sigma=0.2)

    fig, (axB, axC) = plt.subplots(
        1, 2, figsize=(FS.TEXTWIDTH_IN, 2.70),
        gridspec_kw=dict(wspace=0.30, left=0.085, right=0.988,
                         top=0.855, bottom=0.175))

    # ------------------------------------------- A: ramp vs bolus fits
    axB.axhline(1.0, color=INK, ls="--", lw=1.0, zorder=1)
    axB.text(1.56, 1.015, "True value", fontsize=8, ha="right", va="bottom")
    rng = np.random.default_rng(0)
    for hyp, win, col, lab in (
            ("H_PKp", None, ORANGE, "Passive, monitor delay"),
            ("H_NI", head_win, RED, "Bistable, monitor delay")):
        row = _pick(rows, hyp=hyp, dose=head_dose, window=win, **nom)
        r, b = row["ramp_med"], row["bolus_med"]
        for xc, vals, ci in ((0, row["ramp_all"], row["ramp_ci"]),
                             (1, row["bolus_all"], row["bolus_ci"])):
            axB.plot(xc + rng.uniform(-0.11, 0.11, len(vals)), vals, "o",
                     ms=2.6, color=col, alpha=0.30, mec="none", zorder=2)
            axB.plot([xc, xc], ci, "-", color=col, lw=2.6, solid_capstyle="butt",
                     alpha=0.9, zorder=3)
        axB.plot([0, 1], [r, b], "-", color=col, lw=1.8, zorder=3)
        axB.plot([0, 1], [r, b], "o", color=col, ms=7.5, mec="white",
                 mew=1.2, zorder=4, label=lab)
        axB.annotate(f"{r:.2f}", (0, r), textcoords="offset points",
                     xytext=(-13, -2), ha="right", fontsize=8.5, color=col)
        axB.annotate(f"{b:.2f}", (1, b), textcoords="offset points",
                     xytext=(13, -2), ha="left", fontsize=8.5, color=col)
    axB.set_xticks([0, 1])
    axB.set_xticklabels(["Ramp\n(joint fit, 5 rates)", "Bolus\n(single fit)"])
    axB.set_xlim(-0.62, 1.62); axB.set_ylim(0.05, 1.22)
    axB.set_ylabel(r"$\hat{k}_{e0}/k_{e0}^{\mathrm{true}}$")
    axB.set_title(f"{head_dose:.0f} mg bolus,  window {100*head_win:.0f}% of "
                  r"$C_{e50}$" f"\n{n} subjects (dots), median with 95% CI (bar)",
                  fontsize=8.0, color=MID, pad=5, linespacing=1.3)
    axB.legend(loc="lower center", fontsize=7.6, handlelength=1.4,
               bbox_to_anchor=(0.5, -0.02), labelspacing=0.3)
    FS.panel(axB, "A", dx=-0.19, dy=1.10)

    # ------------------------------------------- B: window scan with CIs
    axC.axhline(1.0, color=INK, ls="--", lw=1.0, zorder=1)
    axC.text(42, 1.02, "Identical under both protocols", fontsize=7.6,
             ha="right", va="bottom", color=INK)
    for dose, mark, ls, mfc in ((150.0, "s", (0, (4, 2)), "white"),
                                (200.0, "o", "-", RED)):
        ctl = _pick(rows, hyp="H_PKp", dose=dose, window=None, **nom)
        ni = sorted([r for r in rows if r["hyp"] == "H_NI"
                     and r["dose"] == dose and r["block"] == "window_scan"],
                    key=lambda r: r["window"])
        xs = [0.0] + [100 * r["window"] for r in ni]
        ys = [ctl["ratio_med"]] + [r["ratio_med"] for r in ni]
        cis = [ctl["ratio_ci"]] + [r["ratio_ci"] for r in ni]
        err = np.array([[y - c[0] for y, c in zip(ys, cis)],
                        [c[1] - y for y, c in zip(ys, cis)]])
        axC.errorbar(xs, ys, yerr=err, fmt="none", ecolor=RED, elinewidth=1.1,
                     capsize=2.2, capthick=1.1, alpha=0.75, zorder=3)
        axC.plot(xs, ys, ls=ls, color=RED, lw=1.5, zorder=2)
        axC.plot(xs[1:], ys[1:], marker=mark, ls="none", color=RED, ms=5.4,
                 mfc=mfc, mec=RED, mew=1.3, zorder=4,
                 label=f"Bistable, {dose:.0f} mg bolus")
        axC.plot(xs[0], ys[0], marker=mark, ls="none", color=ORANGE, ms=5.4,
                 mfc=("white" if mfc == "white" else ORANGE), mec=ORANGE,
                 mew=1.3, zorder=5)
    axC.plot([], [], "o", color=ORANGE, ms=5.4, mec=ORANGE, mew=1.3,
             ls="none", label="Passive control, monitor delay")
    axC.set_xticks([0, 5, 10, 20, 30, 40])
    axC.set_xlabel(r"Bistable window (% of $C_{e50}$)")
    axC.set_ylabel(r"$\hat{k}_{e0,\mathrm{ramp}}\,/\,\hat{k}_{e0,\mathrm{bolus}}$")
    axC.set_xlim(-2.5, 44)
    axC.set_title(f"within-subject ratio,  {n} subjects,  median and 95% CI",
                  fontsize=7.6, color=MID, pad=5)
    axC.legend(loc="upper left", fontsize=7.6, handlelength=1.6,
               labelspacing=0.3, borderaxespad=0.2)
    FS.panel(axC, "B", dx=-0.19, dy=1.10)

    FS.save(fig, stem)
    head = _pick(rows, hyp="H_NI", dose=head_dose, window=head_win, **nom)
    ctl = _pick(rows, hyp="H_PKp", dose=head_dose, window=None, **nom)
    return dict(n=n, window_pct=100 * head_win, dose=head_dose,
                ni_ratio=head["ratio_med"], ni_ci=head["ratio_ci"],
                pkp_ratio=ctl["ratio_med"], pkp_ci=ctl["ratio_ci"])


if __name__ == "__main__":
    print("Figure 4"); print(" ", fig4_rate())
    print("Figure 5"); print(" ", fig5_protocol())
