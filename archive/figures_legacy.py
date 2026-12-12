"""RETIRED 2026-12-11 -- superseded by the current figure set. Do not run.

This module generated the paper's original four PNG figures. They have been
replaced by vector PDFs built from the modules listed in figures/FIGURES.md:

    fig1_approach.png     -> fig2a_pk.pdf + fig2bc_spectral_cortex.pdf
    fig2_loops.png        -> fig3_hysteresis.pdf      (fig_hysteresis.py)
    fig3_ke0_by_rate.png  -> fig4_rate.pdf            (fig_results.py)
    fig4_ramp_vs_bolus.png-> fig5_protocol.pdf        (fig_results.py)

Kept only so the old figures can be regenerated if a reviewer asks to see
them. Running it writes PNGs into figures/ and would reintroduce the retired
colour scheme. The superseded PNGs themselves sit next to this file.
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import effect
import neural
import pk
import protocol

OUT = "figures"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 150, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
C = {"pk": "#4C78A8", "pkp": "#F58518", "ni": "#E45756", "grey": "#8C8C8C"}


# --------------------------------------------------------------- Figure 1
def fig1_approach():
    """(a) the compartments, (b) the four timescales, (c) the two cortex
    models.  Panel (b) is the whole reason the question is hard: the
    blood-brain lag 1/ke0 sits in the MIDDLE of the body's own timescales,
    so a delay and a switch leave similar fingerprints."""
    fig = plt.figure(figsize=(10.5, 3.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.15, 1.0, 1.0])
    a, b, c = (fig.add_subplot(gs[0]), fig.add_subplot(gs[1]),
               fig.add_subplot(gs[2]))

    # (a) compartment schematic
    boxes = [(0.05, 0.45, "blood\n$V_1$ = 6.28 L"), (0.42, 0.72, "lean\n$V_2$ = 25.5 L"),
             (0.42, 0.18, "fat\n$V_3$ = 273 L"), (0.78, 0.45, "brain\n(effect site)")]
    for x, y, lab in boxes:
        a.add_patch(plt.Rectangle((x, y - 0.11), 0.19, 0.22, fc="#EEF3F8",
                                  ec=C["pk"], lw=1.2))
        a.text(x + 0.095, y, lab, ha="center", va="center", fontsize=7)
    for x0, y0, x1, y1, two in [(0.24, 0.50, 0.42, 0.69, True),
                                (0.24, 0.40, 0.42, 0.21, True),
                                (0.24, 0.45, 0.78, 0.45, False)]:
        a.annotate("", xy=(x1, y1), xytext=(x0, y0),
                   arrowprops=dict(arrowstyle="<->" if two else "->",
                                   color=C["grey"], lw=1.1))
    a.annotate("", xy=(0.145, 0.22), xytext=(0.145, 0.34),
               arrowprops=dict(arrowstyle="->", color=C["ni"], lw=1.3))
    a.text(0.145, 0.15, "clearance", ha="center", fontsize=7, color=C["ni"])
    a.text(0.50, 0.50, "$k_{e0}$", fontsize=8, color=C["grey"])
    a.set_xlim(0, 1.05); a.set_ylim(0, 1); a.axis("off")
    a.set_title("(a)  Four compartments", fontsize=9, loc="left")

    # (b) the four timescales
    lam, _ = pk.spectrum(pk.build_M())
    taus = [1 / abs(l) for l in lam]
    names = ["fast\n(blood$\\leftrightarrow$lean)", "mid", "slow\n(fat)"]
    cols = [C["pk"], C["pkp"], C["ni"]]
    b.barh(range(3), taus, color=cols, height=0.6)
    for i, t in enumerate(taus):
        b.text(t * 1.25, i, f"{t:.1f} min", va="center", fontsize=7)
    b.axvline(1 / effect.KE0_POP, color="k", ls="--", lw=1.4)
    b.text(1 / effect.KE0_POP * 1.1, 2.62,
           f"blood$\\rightarrow$brain lag\n$1/k_{{e0}}$ = {1/effect.KE0_POP:.1f} min",
           fontsize=7, va="top")
    b.set_yticks(range(3)); b.set_yticklabels(names, fontsize=7)
    b.set_xscale("log"); b.set_xlim(0.5, 4e3)
    b.set_ylim(-0.6, 3.3)
    b.set_xlabel("time constant $1/|\\lambda_i|$ (min)")
    b.set_title("(b)  Three PK modes, plus the brain lag", fontsize=9,
                loc="left")

    # (c) the two cortex models
    s = np.linspace(-1.9, 1.9, 400)
    for u, col, lab in [(-0.3, C["pk"], "low $C_e$"),
                        (0.0, C["grey"], "at the switch"),
                        (0.3, C["ni"], "high $C_e$")]:
        c.plot(s, s ** 4 / 4 - s ** 2 / 2 + u * s, color=col, lw=1.6,
               label=lab)
    c.set_xlabel("cortical state $s$"); c.set_ylabel("potential $U(s)$")
    c.set_title("(c)  H_NI: two valleys, hence memory", fontsize=9, loc="left")
    c.legend(fontsize=6.5, frameon=False, loc="upper center")
    c.set_ylim(-0.95, 2.2)
    for xx, txt in [(1.15, "AWAKE"), (-1.15, "ASLEEP")]:
        c.annotate(txt, xy=(xx, -0.60), xytext=(xx, -0.88), ha="center",
                   fontsize=7, color=C["grey"],
                   arrowprops=dict(arrowstyle="->", color=C["grey"], lw=0.9))
    fig.tight_layout(); fig.savefig(f"{OUT}/fig1_approach.png"); plt.close(fig)


# --------------------------------------------------------------- Figure 2
def fig2_loops():
    """Result 1: against plasma BOTH models loop, so a loop is not evidence
    of anything.  Against the TRUE effect site only the switch loops."""
    dt = 0.05
    run = protocol.run_protocol(0.5, dt=dt)
    ce = effect.ce_from_c1(run["c1"], dt, effect.KE0_POP)
    rng = np.random.default_rng(3)
    y_pk = neural.hill_asym(ce)
    y_ni = neural.h_ni_population(ce, dt, 1.2, neural.SWITCH_CV_CAL,
                                  sigma=0.2, ce_c=neural.CE_C_CAL,
                                  n_units=400, rng=rng)
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.3))
    for a, x, xl in [(ax[0], run["c1"], "plasma $C_1$ ($\\mu$g/mL)"),
                     (ax[1], ce, "true effect site $C_e$ ($\\mu$g/mL)")]:
        a.plot(x, y_pk, color=C["pk"], lw=1.5, label="H_PK (no switch)")
        a.plot(x, y_ni, color=C["ni"], lw=1.3, alpha=0.85,
               label="H_NI (bistable switch)")
        a.set_xlabel(xl); a.set_ylabel("BIS")
        a.legend(fontsize=7, frameon=False)
    ax[0].set_title("What a clinician measures:\nboth models loop",
                    fontsize=9)
    ax[1].set_title("What is actually happening:\nonly the switch loops",
                    fontsize=9)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig2_loops.png"); plt.close(fig)


# --------------------------------------------------------------- Figure 3
def fig3_ke0_by_rate(path="rate_resolved.json"):
    """Result 2: the switch moves the LEVEL of the fitted ke0 by ~2x and
    leaves its dependence on ramp rate nearly flat."""
    d = json.load(open(path))
    rates = np.array(d["rates"])
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    for hyp, col, lab in [("H_PK", C["pk"], "H_PK (no lag, no switch)"),
                          ("H_PKp", C["pkp"], "H_PK' (+21.1 s monitor lag)"),
                          ("H_NI", C["ni"], "H_NI (+bistable switch)")]:
        f = d["fig4"][hyp]
        ax.fill_between(rates, f["lo"], f["hi"], color=col, alpha=0.15, lw=0)
        ax.plot(rates, f["median"], "o-", color=col, lw=1.8, ms=4,
                label=f"{lab}  (drift {f['drift']:.2f}$\\times$)")
    ax.axhline(1.0, color="k", lw=0.9, ls="--")
    ax.text(0.92, 1.02, "true $k_{e0}$", fontsize=7, ha="right")
    ax.annotate("", xy=(0.17, 0.47), xytext=(0.17, 0.92),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.1))
    ax.text(0.20, 0.70, "$\\sim$2$\\times$ shift\nin LEVEL", fontsize=7.5)
    ax.set_xlabel("ramp rate ($\\mu$g/mL/min)")
    ax.set_ylabel("fitted $\\hat{k}_{e0}$ / true $k_{e0}$")
    ax.set_ylim(0, 1.25)
    ax.set_title("A hidden switch shifts $k_{e0}$ by $\\sim$2$\\times$,\n"
                 "but barely changes its slope with ramp rate", fontsize=9)
    ax.legend(fontsize=6.8, frameon=False, loc="lower left")
    fig.tight_layout(); fig.savefig(f"{OUT}/fig3_ke0_by_rate.png")
    plt.close(fig)


# --------------------------------------------------------------- Figure 4
def fig4_ramp_vs_bolus(lim="bolus_limit.json", scan="bolus_scan.json"):
    """Result 3: a falsifiable prediction, tested against published numbers,
    and falsified -- bistability biases the BOLUS more, not the ramps."""
    d = json.load(open(lim))
    fig, ax = plt.subplots(1, 2, figsize=(8.8, 3.5),
                           gridspec_kw=dict(width_ratios=[1, 1.15]))

    a = ax[0]
    for i, hyp in enumerate(["H_PKp", "H_NI"]):
        col = C["pkp"] if hyp == "H_PKp" else C["ni"]
        r, b_ = d["results"][hyp]["ramp"], d["results"][hyp]["bolus"]
        a.plot([i - 0.14, i + 0.14], [r, b_], "-", color=col, lw=1.6)
        a.plot(i - 0.14, r, "o", color=col, ms=8)
        a.plot(i + 0.14, b_, "s", color=col, ms=8, mfc="white", mew=1.6)
        a.annotate(f"{r:.2f}", (i - 0.14, r), textcoords="offset points",
                   xytext=(0, 9), ha="center", fontsize=7)
        a.annotate(f"{b_:.2f}", (i + 0.14, b_), textcoords="offset points",
                   xytext=(0, -14), ha="center", fontsize=7)
    a.axhline(1.0, color="k", ls="--", lw=0.9)
    a.set_xticks([0, 1])
    a.set_xticklabels(["H_PK'\n(no switch)", "H_NI\n(bistable switch)"],
                      fontsize=8)
    a.set_xlim(-0.45, 1.45); a.set_ylim(0, 1.2)
    a.set_ylabel("fitted $\\hat{k}_{e0}$ / true $k_{e0}$")
    a.plot([], [], "o", color=C["grey"], label="ramps (5 rates)")
    a.plot([], [], "s", color=C["grey"], mfc="white", label="bolus")
    a.legend(fontsize=7, frameon=False, loc="lower left")
    a.set_title("Bistability biases the BOLUS more", fontsize=9)

    b = ax[1]
    rows = json.load(open(scan))
    ni = [x for x in rows if x["hyp"] == "H_NI"]
    pkr = [x for x in rows if x["hyp"] == "H_PKp"]
    xs = np.arange(len(ni))
    b.bar(xs, [x["ratio"] for x in ni], color=C["ni"], width=0.62)
    b.set_xticks(xs)
    b.set_xticklabels([f"{x['dose']:.0f} mg\n{100*x['window']:.0f}% $C_{{e50}}$"
                       for x in ni], fontsize=6.5)
    b.axhline(1.0, color="k", lw=0.9)
    for x in pkr:
        b.axhline(x["ratio"], color=C["pkp"], ls=":", lw=1.2)
    b.axhline(float(d["observed"]), color=C["pk"], ls="--", lw=1.8)
    b.text(len(ni) - 0.5, float(d["observed"]) + 0.10,
           f"OBSERVED Doufas/Schnider = {d['observed']:.2f}",
           fontsize=7, color=C["pk"], ha="right",
           bbox=dict(fc="white", ec="none", pad=1.5))
    b.text(len(ni) - 0.5, pkr[0]["ratio"] + 0.05, "H_PK' control",
           fontsize=6.5, color=C["pkp"], ha="right")
    b.set_ylabel("ramp-derived / bolus-derived $\\hat{k}_{e0}$")
    b.set_ylim(0, 2.1)
    b.set_title("Every simulated configuration lands above 1;\n"
                "the real discrepancy is at 0.37", fontsize=9)
    fig.tight_layout(); fig.savefig(f"{OUT}/fig4_ramp_vs_bolus.png")
    plt.close(fig)


if __name__ == "__main__":
    fig1_approach(); print("fig1_approach.png")
    fig2_loops(); print("fig2_loops.png")
    if os.path.exists("rate_resolved.json"):
        fig3_ke0_by_rate(); print("fig3_ke0_by_rate.png")
    if os.path.exists("bolus_limit.json"):
        fig4_ramp_vs_bolus(); print("fig4_ramp_vs_bolus.png")
    print(f"-> {OUT}/")
