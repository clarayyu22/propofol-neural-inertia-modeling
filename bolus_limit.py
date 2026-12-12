"""Does a bistable switch explain the Doufas/Schnider ke0 discrepancy?

THE OBSERVATION (real data, not simulated).  Doufas et al. (2004) fitted
ke0 = 0.17/min to five propofol RAMPS.  Schnider et al. fitted ke0 = 0.46/min
to BOLUS data.  Doufas wrote: "We are unable to explain the discrepancy
between the value of ke0 (0.17 min-1) and tpeak (2.7 min) in this study and
the ke0 (0.46 min-1) and tpeak (1.7 min) reported by Schnider et al."
Ratio: 0.17/0.46 = 0.37.

THE PREDICTION.  A hysteresis loop of fixed width dCe in CONCENTRATION costs a
lag of dCe/(dCe/dt) in TIME.  On a slow ramp that is minutes -- comparable to
1/ke0 = 6.9 min -- so a ke0-only fit must shrink ke0 to absorb it.  A bolus
sweeps the same window in seconds, so the loop costs almost no time and the
fitted ke0 stays near the truth.  A bistable switch therefore predicts
ramp-derived ke0 < bolus-derived ke0, with no such gap when the brain is a
passive first-order filter.

THE TEST.  Fit ke0 to simulated ramp data and to simulated bolus data from the
SAME virtual subjects, under H_PK' (no switch) and H_NI (switch).  H_PK' is
the control: it must show no ramp/bolus gap.  If H_NI reproduces ~0.37, the
twenty-year-old discrepancy has a mechanistic explanation.
"""

import argparse
import json

import numpy as np

import fitting
import neural
import protocol
import results

DOUFAS_RAMP_KE0 = 0.17      # min^-1, Doufas et al. 2004, five ramps
SCHNIDER_BOLUS_KE0 = 0.46   # min^-1, Schnider et al., bolus
OBSERVED_RATIO = DOUFAS_RAMP_KE0 / SCHNIDER_BOLUS_KE0


def _fit(hyp, subj, runs, rng, window):
    """Fit one ke0_hat to a list of protocol runs from one subject."""
    protos = {i: dict(t=r["t"], c1=r["c1"], dt=r["dt"], clamped=0.0)
              for i, r in enumerate(runs)}
    old = protocol.DOUFAS_RATES
    protocol.DOUFAS_RATES = tuple(protos)
    try:
        ramps = results.generate(hyp, subj, protos, rng,
                                 window=(window if hyp == "H_NI" else None))
    finally:
        protocol.DOUFAS_RATES = old
    return fitting.joint_fit(ramps)["ke0"] / subj["ke0"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", type=int, default=8)
    ap.add_argument("--seed", type=int, default=41)
    ap.add_argument("--window", type=float, default=0.20,
                    help="bistable window as a fraction of Ce50")
    ap.add_argument("--dose", type=float, default=200.0)
    ap.add_argument("--out", default="bolus_limit.json")
    a = ap.parse_args()
    W = a.window * neural.CE50

    ramp_runs = [protocol.run_protocol(r, dt=results.DT)
                 for r in protocol.DOUFAS_RATES]
    bolus_run = protocol.run_bolus(dose_mg=a.dose, dt=results.DT)

    print("=" * 72)
    print("RAMP vs BOLUS: can a bistable switch explain Doufas vs Schnider?")
    print("=" * 72)
    print(f"  bistable window = {W:.4f} ug/mL ({100*a.window:.0f}% of Ce50)")
    print(f"  ramps : {len(ramp_runs)} rates {protocol.DOUFAS_RATES} "
          f"ug/mL/min, peak dCe/dt <= {max(protocol.DOUFAS_RATES):.1f}")
    print(f"  bolus : {a.dose:.0f} mg over 0.5 min, peak dCe/dt = "
          f"{bolus_run['peak_rate']:.2f} ug/mL/min, peak Ce = "
          f"{bolus_run['ce_true'].max():.2f}")
    print(f"  time to cross the window: ramps "
          f"{W/max(protocol.DOUFAS_RATES):.2f}-{W/min(protocol.DOUFAS_RATES):.2f}"
          f" min, bolus {W/bolus_run['peak_rate']:.2f} min")
    print(f"  (1/ke0 = {1/0.146:.2f} min)\n")

    print(f"  {'hypothesis':<12} {'ramps':>9} {'bolus':>9} "
          f"{'ramp/bolus':>12}")
    out = {}
    for hyp in ("H_PKp", "H_NI"):
        rng = np.random.default_rng(a.seed)
        subs = results.make_subjects(a.subjects, rng, variable=True)
        rr = [_fit(hyp, s, ramp_runs, rng, W) for s in subs]
        rng = np.random.default_rng(a.seed)
        subs = results.make_subjects(a.subjects, rng, variable=True)
        bb = [_fit(hyp, s, [bolus_run], rng, W) for s in subs]
        mr, mb = float(np.median(rr)), float(np.median(bb))
        out[hyp] = dict(ramp=mr, bolus=mb, ratio=mr / mb,
                        ramp_all=rr, bolus_all=bb)
        print(f"  {hyp:<12} {mr:9.3f} {mb:9.3f} {mr/mb:12.3f}")

    print(f"\n  control  H_PK' ramp/bolus = {out['H_PKp']['ratio']:.3f}  "
          "(no switch: should be near 1)")
    print(f"  test     H_NI  ramp/bolus = {out['H_NI']['ratio']:.3f}")
    print(f"  OBSERVED Doufas/Schnider  = {OBSERVED_RATIO:.3f}  "
          f"({DOUFAS_RAMP_KE0}/{SCHNIDER_BOLUS_KE0}, unexplained since 2004)")

    json.dump(dict(window=W, dose=a.dose, observed=OBSERVED_RATIO,
                   results=out), open(a.out, "w"), indent=1)
    print(f"\n  wrote {a.out}")


if __name__ == "__main__":
    main()
