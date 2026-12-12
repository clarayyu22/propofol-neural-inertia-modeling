"""Locate the detection threshold below 1% of Ce50."""
import json, numpy as np, results, neural
protos = results.precompute_protocols()
windows = np.geomspace(0.0005 * neural.CE50, 0.04 * neural.CE50, 8)
sw = results.sweep(protos, windows, n_sub=8, tau_n=0.5, sigma=0.2, seed=23)
print(f"R_HPK' floor = {sw['R_HPKp']:.4f} +/- {sw['se_HPKp']:.4f}, "
      f"delta = {sw['delta']:.4f}")
print(f"{'window':>9} {'% Ce50':>8} {'R_HNI':>9} {'sep':>9} {'detect?':>8}")
for c in sw["curve"]:
    print(f"{c['window']:9.5f} {c['pct_ce50']:8.3f} {c['R']:9.4f} "
          f"{c['sep']:9.4f} {'YES' if c['sep']>sw['delta'] else 'no':>8}")
t = sw["threshold"]
print(f"\nthreshold = {t if t is None else f'{t:.5f} ug/mL ({100*t/neural.CE50:.3f}% of Ce50)'}")
json.dump(sw, open("results_ext.json", "w"), indent=1)
