"""Robustness of the ramp-vs-bolus SIGN across window size and bolus dose.

bolus_limit.py found, at one window and one dose, that a bistable switch
biases the BOLUS-derived ke0 more than the ramp-derived one -- the opposite
of the Doufas/Schnider pattern.  A sign claim needs more than one point.
"""
import json
import numpy as np
import bolus_limit as BL
import neural, protocol, results

SUBJ, SEED = 6, 41
WINDOWS = (0.05, 0.20, 0.40)
DOSES = (150.0, 200.0)

ramp_runs = [protocol.run_protocol(r, dt=results.DT)
             for r in protocol.DOUFAS_RATES]

def med(hyp, runs, window):
    rng = np.random.default_rng(SEED)
    subs = results.make_subjects(SUBJ, rng, variable=True)
    return float(np.median([BL._fit(hyp, s, runs, rng, window) for s in subs]))

print(f"{'dose':>6} {'window':>8} {'hyp':>6} {'ramps':>8} {'bolus':>8} "
      f"{'ramp/bolus':>11}")
rows = []
for dose in DOSES:
    brun = protocol.run_bolus(dose_mg=dose, dt=results.DT)
    r_pkp, b_pkp = med("H_PKp", ramp_runs, None), med("H_PKp", [brun], None)
    print(f"{dose:6.0f} {'--':>8} {'H_PKp':>6} {r_pkp:8.3f} {b_pkp:8.3f} "
          f"{r_pkp/b_pkp:11.3f}")
    rows.append(dict(dose=dose, window=None, hyp="H_PKp", ramp=r_pkp,
                     bolus=b_pkp, ratio=r_pkp/b_pkp))
    for wf in WINDOWS:
        W = wf * neural.CE50
        r, b = med("H_NI", ramp_runs, W), med("H_NI", [brun], W)
        print(f"{dose:6.0f} {100*wf:7.0f}% {'H_NI':>6} {r:8.3f} {b:8.3f} "
              f"{r/b:11.3f}")
        rows.append(dict(dose=dose, window=wf, hyp="H_NI", ramp=r, bolus=b,
                         ratio=r/b))

ni = [x for x in rows if x["hyp"] == "H_NI"]
print(f"\n  H_NI ramp/bolus ranges {min(x['ratio'] for x in ni):.3f} to "
      f"{max(x['ratio'] for x in ni):.3f} over {len(ni)} configurations")
print(f"  all > 1? {all(x['ratio'] > 1 for x in ni)}   "
      f"(>1 means bolus biased MORE than ramps)")
print(f"  observed Doufas/Schnider = {BL.OBSERVED_RATIO:.3f} (<1)")
json.dump(rows, open("bolus_scan.json", "w"), indent=1)
