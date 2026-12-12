"""The paired contrast: how much of the protocol dependence is bistability?

protocol_stats.py measures, for every configuration, the within-subject ratio
rho = ke0_hat(ramp) / ke0_hat(bolus).  The passive control's rho is NOT 1: the
BIS monitor's 21.1 s lag costs little on a ramp that takes minutes to cross the
responsive concentrations and a great deal on a bolus that crosses them in
seconds, so H_PK' alone gives rho ~ 1.23.  The quantity that isolates
bistability is therefore the contrast against that control, subject by subject,

    q_i = rho_i(H_NI) / rho_i(H_PK', same dose),

which is well defined because every configuration uses the SAME subjects.

Reads protocol_stats.json; refits nothing.  Both the bootstrap seed and the
resample count are fixed here, because two configurations sit close enough to
q = 1 that the interval's lower limit moves with the seed.
"""

import argparse
import json

import numpy as np
from scipy.stats import wilcoxon

BOOT_N, BOOT_SEED = 10000, 5


def boot_median_ci(x, n=BOOT_N, seed=BOOT_SEED, lo=2.5, hi=97.5):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    draws = np.median(rng.choice(x, size=(n, x.size), replace=True), axis=1)
    return float(np.percentile(draws, lo)), float(np.percentile(draws, hi))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", default="protocol_stats.json")
    ap.add_argument("--out", default="protocol_contrast.json")
    a = ap.parse_args()
    d = json.load(open(a.stats))
    rows = d["rows"]

    def pick(**kw):
        hit = [r for r in rows if all(r[k] == v for k, v in kw.items())]
        assert len(hit) == 1, (kw, len(hit))
        return hit[0]

    out = []
    print("=" * 78)
    print("PAIRED CONTRAST  q = rho(H_NI) / rho(H_PK'), same subjects, same dose")
    print(f"bootstrap: {BOOT_N} resamples, seed {BOOT_SEED}; "
          f"{d['subjects']} subjects")
    print("=" * 78)
    print(f"  {'block':<12} {'dose':>5} {'win':>5} {'tau':>5} {'sig':>5} "
          f"{'rho_NI':>7} {'rho_ctl':>8} {'q':>6} {'95% CI':>15} {'p':>9}")
    for r in [x for x in rows if x["hyp"] == "H_NI"]:
        c = pick(hyp="H_PKp", dose=r["dose"], window=None,
                 tau_n=0.5, sigma=0.2)
        q = np.array(r["ratio_all"]) / np.array(c["ratio_all"])
        lo, hi = boot_median_ci(q)
        p = float(wilcoxon(r["ratio_all"], c["ratio_all"]).pvalue)
        out.append(dict(block=r["block"], dose=r["dose"], window=r["window"],
                        tau_n=r["tau_n"], sigma=r["sigma"],
                        rho_ni=r["ratio_med"], rho_ctl=c["ratio_med"],
                        q_med=float(np.median(q)), q_ci=[lo, hi],
                        q_all=q.tolist(), wilcoxon_p=p,
                        excludes_one=bool(lo > 1.0)))
        print(f"  {r['block']:<12} {r['dose']:5.0f} {100*r['window']:4.0f}% "
              f"{r['tau_n']:5.2f} {r['sigma']:5.2f} {r['ratio_med']:7.3f} "
              f"{c['ratio_med']:8.3f} {np.median(q):6.3f} "
              f"[{lo:5.2f},{hi:5.2f}] {p:9.1e}")

    scan = [o for o in out if o["block"] == "window_scan"]
    exc = [o for o in scan if o["excludes_one"]]
    print(f"\n  window/dose grid: q excludes 1 in {len(exc)}/{len(scan)} "
          "configurations")
    for o in scan:
        if not o["excludes_one"]:
            print(f"    borderline: {o['dose']:.0f} mg, "
                  f"{100*o['window']:.0f}% window, q = {o['q_med']:.2f} "
                  f"[{o['q_ci'][0]:.2f}, {o['q_ci'][1]:.2f}]")
    sens = [o for o in out if o["block"] == "sensitivity"]
    print(f"  sensitivity block: q from {min(o['q_med'] for o in sens):.2f} to "
          f"{max(o['q_med'] for o in sens):.2f}, "
          f"max p = {max(o['wilcoxon_p'] for o in sens):.1e}")

    json.dump(dict(boot_n=BOOT_N, boot_seed=BOOT_SEED,
                   subjects=d["subjects"], rows=out), open(a.out, "w"), indent=1)
    print(f"\n  wrote {a.out}")


if __name__ == "__main__":
    main()
