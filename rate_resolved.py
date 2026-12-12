"""Rate-resolved analysis: the data behind Figures 4 and 5.

The pooled sweep in results.py collapses the five ramps into ONE number per
subject (the joint-fit residual R).  That is the right statistic for the
headline test, but it discards the thing the whole project is about: how the
apparent ke0 and the misfit depend on the ramp rate.

Two outputs:

  Figure 4 data -- per-rate ke0_hat / ke0_true, under H_PK, H_PK' and H_NI.
    PRE-REGISTERED SIGN.  A bistable switch contributes a rate-INdependent
    lag in concentration (the loop width is set by the window, not by how fast
    you cross it), whereas the ke0 filter contributes a lag in TIME.  Fitting
    the former with the latter therefore needs a small ke0_hat at slow ramps
    and a larger one at fast ramps: ke0_hat must RISE with ramp rate.
    The null test already shows H_PK itself drifting ~8.6% upward from
    single-gamma misspecification, so the claim is not "H_NI drifts" but
    "H_NI drifts MORE THAN H_PK' does".

  Figure 5 data -- per-rate residual separation sep(rate, window), i.e. which
    region of protocol space actually carries the signal.  If the signal were
    flat across rates, running five ramps would buy nothing over running one
    five times, and the premise of the paper would fail.
"""

import argparse
import json
import time

import numpy as np

import fitting
import neural
import protocol
import results


def ke0_by_rate(protos, hyp, subs, rng, window=None, **kw):
    """median over subjects of ke0_hat / ke0_true, one value per ramp rate."""
    rows = []
    for s in subs:
        ramps = results.generate(hyp, s, protos, rng, window=window, **kw)
        fits = fitting.per_rate_fit(ramps)
        rows.append([f["ke0"] / s["ke0"] for f in fits])
    A = np.array(rows)
    return dict(median=np.median(A, axis=0).tolist(),
                lo=np.percentile(A, 25, axis=0).tolist(),
                hi=np.percentile(A, 75, axis=0).tolist(),
                all=A.tolist(),            # one row per subject, one column per rate
                n=int(A.shape[0]),
                drift=float(np.median(A, axis=0).max()
                            / np.median(A, axis=0).min()))


def resid_by_rate(protos, hyp, subs, rng, window=None, **kw):
    """median per-rate single-ramp residual R, one value per ramp rate."""
    rows = []
    for s in subs:
        ramps = results.generate(hyp, s, protos, rng, window=window, **kw)
        rows.append([f["R"] for f in fitting.per_rate_fit(ramps)])
    return np.median(np.array(rows), axis=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", type=int, default=6)
    ap.add_argument("--windows", type=int, default=6)
    # The (rate x window) separation grid below is a diagnostic: no figure or
    # quoted number depends on it, so it need not carry the Figure 4 sample.
    ap.add_argument("--grid-subjects", type=int, default=None)
    ap.add_argument("--seed", type=int, default=31)
    ap.add_argument("--out", default="rate_resolved.json")
    a = ap.parse_args()
    g_sub = a.subjects if a.grid_subjects is None else a.grid_subjects

    t0 = time.time()
    protos = results.precompute_protocols()
    rates = list(protocol.DOUFAS_RATES)

    # ---------------------------------------------------------- Figure 4
    # One window, fixed at a value the pooled sweep says is detectable,
    # so Figure 4 shows the mechanism at a point where the test fires.
    W4 = 0.20 * neural.CE50
    print("=" * 70)
    print("FIGURE 4: apparent ke0 vs ramp rate")
    print(f"  bistable window for H_NI = {W4:.4f} ug/mL (20% of Ce50),"
          f" {a.subjects} subjects")
    print("=" * 70)
    fig4 = {}
    for hyp in ("H_PK", "H_PKp", "H_NI"):
        rng = np.random.default_rng(a.seed)          # same subjects + noise
        subs = results.make_subjects(a.subjects, rng, variable=True)
        d = ke0_by_rate(protos, hyp, subs, rng,
                        window=(W4 if hyp == "H_NI" else None))
        fig4[hyp] = d
        print(f"  {hyp:6s} ke0_hat/ke0_true by rate: "
              + np.array2string(np.array(d["median"]), precision=3)
              + f"   drift(max/min) = {d['drift']:.4f}")

    excess = fig4["H_NI"]["drift"] / fig4["H_PKp"]["drift"]
    print(f"\n  pre-registered sign: ke0_hat RISES with ramp rate")
    sign_ok = (fig4["H_NI"]["median"][-1] > fig4["H_NI"]["median"][0])
    print(f"    H_NI  first {fig4['H_NI']['median'][0]:.3f} -> "
          f"last {fig4['H_NI']['median'][-1]:.3f}   "
          f"{'as predicted' if sign_ok else 'WRONG SIGN'}")
    print(f"  excess drift of H_NI over H_PK' = {excess:.4f}x")

    # ---------------------------------------------------------- Figure 5
    windows = np.geomspace(0.02 * neural.CE50, 0.40 * neural.CE50, a.windows)
    print("\n" + "=" * 70)
    print(f"DIAGNOSTIC: separation by (ramp rate, window), "
          f"{a.windows} windows x {g_sub} subjects")
    print("=" * 70)
    rng = np.random.default_rng(a.seed + 1)
    subs = results.make_subjects(g_sub, rng, variable=True)
    base = resid_by_rate(protos, "H_PKp", subs, rng)
    print("  H_PK' per-rate residual floor: "
          + np.array2string(base, precision=3))

    grid = []
    for w in windows:
        rng = np.random.default_rng(a.seed + 1)
        subs = results.make_subjects(g_sub, rng, variable=True)
        r = resid_by_rate(protos, "H_NI", subs, rng, window=w)
        grid.append((r - base).tolist())
        print(f"  w={w:6.4f} ({100*w/neural.CE50:5.1f}% Ce50)  sep by rate: "
              + np.array2string(r - base, precision=3))
    G = np.array(grid)

    # Does rate diversity buy anything?  Compare the spread of the signal
    # across rates with its mean: if the ratio is small the five rates are
    # redundant.
    big = G[-1]
    print(f"\n  at the widest window: mean sep {big.mean():.3f} BIS, "
          f"spread (max-min) {big.max()-big.min():.3f} BIS, "
          f"ratio {(big.max()-big.min())/max(big.mean(), 1e-9):.2f}")
    print("  (ratio >> 0 means the five rates are NOT redundant: different")
    print("   ramp rates carry different amounts of the bistability signal.)")

    json.dump(dict(rates=rates, fig4=fig4, W4=float(W4), subjects=a.subjects,
                   grid_subjects=g_sub,
                   excess_drift=float(excess), sign_ok=bool(sign_ok),
                   windows=windows.tolist(),
                   pct_ce50=(100 * windows / neural.CE50).tolist(),
                   base_by_rate=base.tolist(), grid=G.tolist()),
              open(a.out, "w"), indent=1)
    print(f"\n  wrote {a.out}   ({time.time()-t0:.1f} s)")


if __name__ == "__main__":
    main()
