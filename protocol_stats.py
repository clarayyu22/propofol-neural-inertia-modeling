"""Subject-level, paired ramp-vs-bolus estimates with uncertainty.

bolus_scan.py established the SIGN of the ramp-to-bolus effect at six
configurations, but stored only the median of 6 subjects per configuration, so
the figure could show no uncertainty and the claim rested on 6 draws.

This module replaces that scan with a paired design:

  * every configuration uses the SAME virtual subjects, so each subject
    contributes a within-subject ratio rho_i = ke0_hat(ramp) / ke0_hat(bolus)
    and the comparison is not confounded by the 101% CV on ke0;
  * every subject-level estimate is stored;
  * the median rho carries a percentile bootstrap 95% CI, and the paired
    Wilcoxon signed-rank test asks whether ramp and bolus estimates differ at
    all.  Reported alongside is the ratio-of-medians, which is the statistic
    the earlier scan quoted.

The grid widens the earlier one in three directions: finer window spacing,
two bolus doses, and a sensitivity block that varies the cusp's relaxation
time tau_n and noise amplitude sigma, neither of which is pinned by data.
"""

import argparse
import json
import os
import time
from multiprocessing import Pool

import numpy as np
from scipy.stats import wilcoxon

import fitting
import neural
import protocol
import results

# Nominal cortical dynamics (as used everywhere else in the project).
TAU_N, SIGMA = 0.5, 0.2

WINDOWS = (0.05, 0.10, 0.20, 0.30, 0.40)   # fraction of Ce50
DOSES = (150.0, 200.0)                     # mg
# (tau_n, sigma) explored at the headline window and dose only.
SENSITIVITY = ((0.25, 0.20), (1.00, 0.20), (0.50, 0.10), (0.50, 0.40))
HEAD_WINDOW, HEAD_DOSE = 0.20, 200.0

_CACHE = {}


def _runs(dose):
    """Protocol waveforms are subject-independent; build them once per process."""
    if "ramp" not in _CACHE:
        _CACHE["ramp"] = [protocol.run_protocol(r, dt=results.DT)
                          for r in protocol.DOUFAS_RATES]
    key = ("bolus", dose)
    if key not in _CACHE:
        _CACHE[key] = protocol.run_bolus(dose_mg=dose, dt=results.DT)
    return _CACHE["ramp"], _CACHE[key]


def _fit(hyp, subj, runs, rng, window, tau_n, sigma):
    """One ke0_hat from a list of protocol runs, as a ratio to the subject's truth.

    Mirrors bolus_limit._fit, with tau_n and sigma exposed.  The five-rate ramp
    arm is a JOINT fit (one ke0_hat across all five runs); the bolus arm is a
    single fit to its one run.
    """
    protos = {i: dict(t=r["t"], c1=r["c1"], dt=r["dt"], clamped=0.0)
              for i, r in enumerate(runs)}
    old = protocol.DOUFAS_RATES
    protocol.DOUFAS_RATES = tuple(protos)
    try:
        sim = results.generate(hyp, subj, protos, rng,
                               window=(window if hyp == "H_NI" else None),
                               tau_n=tau_n, sigma=sigma)
    finally:
        protocol.DOUFAS_RATES = old
    return fitting.joint_fit(sim)["ke0"] / subj["ke0"]


def _task(job):
    """One subject under one configuration, both arms, paired."""
    cfg, i, subj, seed = job
    ramp_runs, bolus_run = _runs(cfg["dose"])
    W = None if cfg["window"] is None else cfg["window"] * neural.CE50
    # Independent streams per arm, but identical subject parameters: the
    # pairing is in the physiology, not in the noise realization.
    r = _fit(cfg["hyp"], subj, ramp_runs, np.random.default_rng([seed, i, 0]),
             W, cfg["tau_n"], cfg["sigma"])
    b = _fit(cfg["hyp"], subj, [bolus_run], np.random.default_rng([seed, i, 1]),
             W, cfg["tau_n"], cfg["sigma"])
    return cfg["key"], i, float(r), float(b)


def _boot_median_ci(x, n=10000, seed=5, lo=2.5, hi=97.5):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    draws = np.median(rng.choice(x, size=(n, x.size), replace=True), axis=1)
    return float(np.percentile(draws, lo)), float(np.percentile(draws, hi))


def build_grid():
    cfgs = []

    def add(hyp, dose, window, tau_n, sigma, block):
        cfgs.append(dict(key=f"{hyp}|{dose:.0f}|{window}|{tau_n}|{sigma}",
                         hyp=hyp, dose=dose, window=window,
                         tau_n=tau_n, sigma=sigma, block=block))

    for dose in DOSES:
        add("H_PKp", dose, None, TAU_N, SIGMA, "control")
        for w in WINDOWS:
            add("H_NI", dose, w, TAU_N, SIGMA, "window_scan")
    for tau_n, sigma in SENSITIVITY:
        add("H_NI", HEAD_DOSE, HEAD_WINDOW, tau_n, sigma, "sensitivity")
    return cfgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", type=int, default=24)
    ap.add_argument("--seed", type=int, default=41)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", default="protocol_stats.json")
    a = ap.parse_args()
    t0 = time.time()

    rng = np.random.default_rng(a.seed)
    subs = results.make_subjects(a.subjects, rng, variable=True)
    cfgs = build_grid()
    jobs = [(c, i, s, a.seed) for c in cfgs for i, s in enumerate(subs)]

    print("=" * 74)
    print("RAMP vs BOLUS: paired, subject-level, with uncertainty")
    print("=" * 74)
    print(f"  {a.subjects} virtual subjects x {len(cfgs)} configurations "
          f"= {len(jobs)} paired fits, {a.workers} workers\n")

    acc = {c["key"]: {} for c in cfgs}
    with Pool(a.workers) as pool:
        for n, (key, i, r, b) in enumerate(
                pool.imap_unordered(_task, jobs, chunksize=1), 1):
            acc[key][i] = (r, b)
            if n % 20 == 0 or n == len(jobs):
                el = time.time() - t0
                print(f"  {n:4d}/{len(jobs)} fits  {el/60:5.1f} min elapsed, "
                      f"{el/n*(len(jobs)-n)/60:5.1f} min left", flush=True)

    rows = []
    for c in cfgs:
        pairs = [acc[c["key"]][i] for i in range(a.subjects)]
        ramp = np.array([p[0] for p in pairs])
        bolus = np.array([p[1] for p in pairs])
        rho = ramp / bolus
        lo, hi = _boot_median_ci(rho)
        try:
            p = float(wilcoxon(ramp, bolus).pvalue)
        except ValueError:            # all differences zero
            p = 1.0
        rows.append(dict(
            **{k: c[k] for k in ("hyp", "dose", "window", "tau_n",
                                 "sigma", "block")},
            n=a.subjects,
            ramp_all=ramp.tolist(), bolus_all=bolus.tolist(),
            ratio_all=rho.tolist(),
            ramp_med=float(np.median(ramp)), bolus_med=float(np.median(bolus)),
            ramp_ci=_boot_median_ci(ramp), bolus_ci=_boot_median_ci(bolus),
            ratio_med=float(np.median(rho)), ratio_ci=[lo, hi],
            ratio_of_medians=float(np.median(ramp) / np.median(bolus)),
            frac_gt1=float(np.mean(rho > 1.0)), wilcoxon_p=p))

    hdr = (f"  {'block':<12} {'hyp':>6} {'dose':>5} {'win':>5} {'tau':>5} "
           f"{'sig':>5} {'ramp':>6} {'bolus':>6} {'rho':>6} "
           f"{'95% CI':>15} {'>1':>5} {'p':>8}")
    print("\n" + hdr)
    for r in rows:
        w = "--" if r["window"] is None else f"{100*r['window']:.0f}%"
        print(f"  {r['block']:<12} {r['hyp']:>6} {r['dose']:5.0f} {w:>5} "
              f"{r['tau_n']:5.2f} {r['sigma']:5.2f} {r['ramp_med']:6.3f} "
              f"{r['bolus_med']:6.3f} {r['ratio_med']:6.3f} "
              f"[{r['ratio_ci'][0]:5.2f},{r['ratio_ci'][1]:5.2f}]"
              f" {100*r['frac_gt1']:4.0f}% {r['wilcoxon_p']:8.1e}")

    ni = [r for r in rows if r["hyp"] == "H_NI"]
    sig = [r for r in ni if r["ratio_ci"][0] > 1.0]
    print(f"\n  H_NI median rho spans {min(r['ratio_med'] for r in ni):.2f} to "
          f"{max(r['ratio_med'] for r in ni):.2f} over {len(ni)} configurations")
    print(f"  CI excludes 1 in {len(sig)}/{len(ni)} of them; "
          f"controls: "
          + ", ".join(f"{r['dose']:.0f} mg rho = {r['ratio_med']:.2f} "
                      f"[{r['ratio_ci'][0]:.2f},{r['ratio_ci'][1]:.2f}]"
                      for r in rows if r["hyp"] == "H_PKp"))

    json.dump(dict(subjects=a.subjects, seed=a.seed, n_units=results.N_UNITS,
                   dt=results.DT, rows=rows), open(a.out, "w"), indent=1)
    print(f"\n  wrote {a.out}   ({(time.time()-t0)/60:.1f} min)")


if __name__ == "__main__":
    main()
