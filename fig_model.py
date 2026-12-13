"""Figure 2, panels B and C: spectral characterization and cortical dynamics.

Panel B eigenvalues come from pk.build_M(); panel C equilibria come from
neural.fixed_points(). Nothing here is drawn freehand.

Panel B is the decay curves only; the separate logarithmic timescale strip was
dropped as redundant and its time constants moved into the legend.
"""
import numpy as np
import matplotlib.pyplot as plt
import figstyle as FS
from figstyle import BLUE, ORANGE, RED, PURPLE, GREYBL, INK, MID, FAINT

import pk, effect, neural

FS.use()

PKMODE = ["#9FB4C7", "#6E8FAB", "#3E617F"]   # neutral blue-greys, fast->slow
MODE_NAMES = ["Fast PK mode", "Intermediate PK mode", "Slow PK mode"]


def _equilibria(u, a=1.0):
    """Real roots of dU/ds = s^3 - a s + u, split into stable and unstable."""
    r = neural.fixed_points(u, a)
    st = [float(x) for x in r if 3 * x * x - a > 0]
    un = [float(x) for x in r if 3 * x * x - a <= 0]
    return st, un


def fig2_spectral_cortex(stem="fig2bc_spectral_cortex", window_frac=0.20):
    # ---------------------------------------------------------- panel B data
    lam, _ = pk.spectrum(pk.build_M())
    taus = sorted(1.0 / abs(np.asarray(lam, dtype=float)))
    tau_e = 1.0 / effect.KE0_POP

    # ---------------------------------------------------------- panel C data
    a = 1.0
    W = window_frac * neural.CE50
    beta = neural.beta_from_window(W, a)
    ce_c = neural.CE_C_CAL
    uc = neural.u_crit(a)
    ce_lo, ce_hi = ce_c - uc / beta, ce_c + uc / beta      # saddle-nodes
    shots = [(3.70, "conscious only"),
             (ce_c, "both stable"),
             (4.60, "unconscious only")]

    # ---------------------------------------------------------------- layout
    fig = plt.figure(figsize=(FS.TEXTWIDTH_IN, 3.05))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.08],
                          height_ratios=[0.74, 1.26],
                          hspace=0.62, wspace=0.30,
                          left=0.085, right=0.988, top=0.885, bottom=0.125)
    axD = fig.add_subplot(gs[:, 0])          # B: normalized decay modes
    gsc = gs[0, 1].subgridspec(1, 3, wspace=0.16)
    axL = [fig.add_subplot(gsc[i]) for i in range(3)]   # C top: landscapes
    axF = fig.add_subplot(gs[1, 1])          # C bottom: bifurcation

    # =================================================================== B
    t = np.geomspace(0.05, 2000, 600)
    for tau, c, nm in zip(taus, PKMODE, MODE_NAMES):
        axD.plot(t, np.exp(-t / tau), color=c, lw=1.6,
                 label=rf"{nm},  $\tau$ = {tau:.1f} min")
    axD.plot(t, np.exp(-t / tau_e), color=PURPLE, lw=1.8, ls=(0, (5, 2)),
             label=rf"Effect site,  $1/k_{{e0}}$ = {tau_e:.1f} min")
    axD.set_xscale("log"); axD.set_xlim(0.05, 2000); axD.set_ylim(-0.02, 1.04)
    axD.set_xlabel("Time (min, log scale)", labelpad=2)
    axD.set_ylabel("Normalized mode amplitude", labelpad=3)
    axD.text(0.97, 0.96, r"$e^{-t/\tau_i},\ \ \tau_i = -1/\lambda_i$",
             transform=axD.transAxes, ha="right", va="top", fontsize=8.5,
             color=INK)
    axD.legend(loc="lower left", fontsize=7.0, handlelength=1.5,
               labelspacing=0.26, borderaxespad=0.1,
               frameon=True, facecolor="white", edgecolor="none",
               framealpha=0.88, borderpad=0.25)
    # 10.4pt here renders at 10.5pt, matching panel A, which the JS
    # toolchain draws at 10.66pt on a slightly wider canvas.
    FS.panel(axD, "B", dx=-0.13, dy=1.01, size=10.4)

    # ============================================================== C (top)
    s = np.linspace(-1.55, 1.55, 500)
    curves = []
    for ce, _ in shots:
        u = beta * (ce - ce_c)
        curves.append(s ** 4 / 4 - a * s ** 2 / 2 + u * s)
    ylo = min(c.min() for c in curves) - 0.15
    yhi = max(c.max() for c in curves) + 0.15
    for k, (ax, (ce, lab)) in enumerate(zip(axL, shots)):
        u = beta * (ce - ce_c)
        U = curves[k]
        ax.plot(s, U, color=RED, lw=1.5)
        st, un = _equilibria(u, a)
        for x in st:
            ax.plot([x], [x ** 4 / 4 - a * x ** 2 / 2 + u * x], "o", ms=5.5,
                    color=RED, mec=RED, zorder=4)
        for x in un:
            ax.plot([x], [x ** 4 / 4 - a * x ** 2 / 2 + u * x], "o", ms=5.5,
                    mfc="white", mec=RED, mew=1.3, zorder=4)
        ax.set_xlim(-1.62, 1.62); ax.set_ylim(ylo, yhi)
        ax.set_xticks([-1, 0, 1])
        ax.tick_params(axis="x", pad=1.5)
        ax.set_title(f"$C_e$ = {ce:.2f}\n{lab}", fontsize=7.4, pad=4,
                     color=INK, linespacing=1.3)
        if k:
            ax.set_yticklabels([])
        else:
            ax.set_ylabel("$U(s)$", labelpad=2)
    bb0 = axL[0].get_position(); bb2 = axL[2].get_position()
    fig.text((bb0.x0 + bb2.x1) / 2, bb0.y0 - 0.088,
             r"cortical state $s$      ($s<0$ unconscious,  "
             r"$s>0$ conscious)",
             ha="center", va="top", fontsize=7.4, color=INK)
    FS.panel(axL[0], "C", dx=-0.24, dy=1.34, size=10.4)

    # ============================================================== C (bottom)
    sb = np.linspace(-1.62, 1.62, 2000)
    ce_b = ce_c + (sb - sb ** 3) / beta
    thr = 1.0 / np.sqrt(3.0)
    up, dn, mid = sb >= thr, sb <= -thr, np.abs(sb) < thr
    axF.axvspan(ce_lo, ce_hi, color=RED, alpha=0.10, lw=0, zorder=1)
    axF.plot(ce_b[up], sb[up], color=RED, lw=1.8, zorder=3,
             label="Stable branch")
    axF.plot(ce_b[dn], sb[dn], color=RED, lw=1.8, zorder=3)
    axF.plot(ce_b[mid], sb[mid], color=RED, lw=1.5, ls=(0, (4, 2)), zorder=3,
             label="Unstable branch")

    def _on(branch, ce_target):
        m = branch & np.isfinite(ce_b)
        i = int(np.argmin(np.abs(ce_b[m] - ce_target)))
        return float(ce_b[m][i]), float(sb[m][i])

    # direction of travel, drawn on the branches themselves
    p1, p2 = _on(up, 3.35), _on(up, 3.70)
    axF.annotate("", xy=p2, xytext=p1,
                 arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.6,
                                 mutation_scale=13))
    axF.text(p1[0] - 0.06, p1[1] + 0.10, "induction", fontsize=7.6, color=RED,
             ha="right", va="bottom")
    q1, q2 = _on(dn, 4.80), _on(dn, 4.45)
    axF.annotate("", xy=q2, xytext=q1,
                 arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.6,
                                 mutation_scale=13))
    axF.text(q1[0] + 0.06, q1[1] - 0.10, "recovery", fontsize=7.6, color=RED,
             ha="left", va="top")
    # the two jumps
    jump = 2.0 / np.sqrt(3.0)
    axF.annotate("", xy=(ce_hi, -jump), xytext=(ce_hi, thr - 0.06),
                 arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.3,
                                 mutation_scale=11, ls=":"))
    axF.annotate("", xy=(ce_lo, jump), xytext=(ce_lo, -thr + 0.06),
                 arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.3,
                                 mutation_scale=11, ls=":"))
    for x, y, dyy in ((ce_hi, thr, 14), (ce_lo, -thr, -21)):
        axF.plot([x], [y], "o", ms=6, mfc="white", mec=INK, mew=1.4, zorder=5)
        axF.annotate("saddle-node", xy=(x, y), xytext=(13, dyy),
                     textcoords="offset points", fontsize=7.2, color=INK,
                     ha="left", arrowprops=dict(arrowstyle="-", color=INK,
                                                lw=0.7))
    axF.annotate("", xy=(ce_lo, 0.0), xytext=(ce_hi, 0.0),
                 arrowprops=dict(arrowstyle="<->", color=INK, lw=1.0))
    axF.text((ce_lo + ce_hi) / 2, 0.09, r"$\Delta C_e$", fontsize=9,
             ha="center", va="bottom", color=INK)
    axF.set_xlim(ce_c - 1.30, ce_c + 1.30); axF.set_ylim(-1.75, 1.75)
    axF.set_xlabel(r"Effect-site concentration $C_e$ ($\mu$g mL$^{-1}$)")
    axF.set_ylabel("Equilibrium cortical state $s^*$")
    axF.legend(loc="lower left", fontsize=7.2, handlelength=1.7,
               labelspacing=0.28, borderaxespad=0.3)

    FS.save(fig, stem)
    return dict(taus=[float(x) for x in taus], tau_e=float(tau_e),
                window=float(W), beta=float(beta),
                ce_lo=float(ce_lo), ce_hi=float(ce_hi))


if __name__ == "__main__":
    print(fig2_spectral_cortex())
