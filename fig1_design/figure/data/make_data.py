"""Compute every curve Figure 1 draws, from the project's own model code.

Figure 1 is a design figure, so its curves are illustrative -- but illustrative
is not the same as invented (P29).  Every shape the figure draws is produced
here by the same modules the results use, so the ramp really is the ramp the
pump can deliver, the bolus really is the 200 mg bolus, the passive curve is
Eleveld's published Hill curve, and the hysteresis loop is the cusp population.

Only the bistable WINDOW is chosen for legibility rather than taken from the
results (the results use 20% of Ce50); it is declared schematic in the caption.

Writes fig1_data.json next to this file.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, PROJ)

import pk          # noqa: E402
import effect      # noqa: E402
import neural      # noqa: E402
import protocol    # noqa: E402


def thin(x, n):
    """Even subsample to at most n points, endpoints kept."""
    x = np.asarray(x, dtype=float)
    if len(x) <= n:
        return x
    idx = np.unique(np.linspace(0, len(x) - 1, n).round().astype(int))
    return x[idx]


def thin_pair(t, y, n):
    t = np.asarray(t, dtype=float)
    y = np.asarray(y, dtype=float)
    idx = np.unique(np.linspace(0, len(t) - 1, n).round().astype(int))
    return t[idx], y[idx]


out = {}

# ---------------------------------------------------------------- protocols
# A mid-range Doufas ramp (0.3 ug/mL/min) and the 200 mg bolus.
ramp = protocol.run_protocol(rate=0.3, dt=0.05)
bolus = protocol.run_bolus(dose_mg=200.0, infuse_min=0.5, dt=0.05)

for name, r in (("ramp", ramp), ("bolus", bolus)):
    t, ce = thin_pair(r["t"], r["ce_true"], 160)
    _, c1 = thin_pair(r["t"], r["c1"], 160)
    out[name] = {
        "t": [round(v, 3) for v in t.tolist()],
        "ce": [round(v, 4) for v in ce.tolist()],
        "c1": [round(v, 4) for v in c1.tolist()],
        "duration": round(float(r["duration"]), 2),
        "peak_ce": round(float(np.max(r["ce_true"])), 3),
        "peak_c1": round(float(np.max(r["c1"])), 3),
    }
out["ramp"]["rate"] = 0.3
out["bolus"]["dose_mg"] = 200.0

# ------------------------------------------------- H_PK static Hill curve
ce_grid = np.linspace(0.0, 6.5, 140)
out["hpk_curve"] = {
    "ce": [round(v, 3) for v in ce_grid.tolist()],
    "bis": [round(v, 3) for v in neural.hill_asym(ce_grid).tolist()],
    "ce50": neural.CE50,
    "e0": neural.BIS_BASELINE,
}

# --------------------------------------- H_NI hysteresis loop under a ramp
# A wide window (60% of Ce50) so the loop is VISIBLE at 40 mm panel width.
# Declared schematic in the caption; the results use 20%.
WINDOW_FIG = 0.60 * neural.CE50
rng = np.random.default_rng(20261211)
# Observed further into washout than the results' 0.8 ug/mL cutoff (down to
# 0.12) purely so the loop CLOSES on the page: same model, longer observation,
# no change to the dynamics.
r = protocol.run_protocol(rate=0.3, dt=0.05, recover_to=0.12, max_tail=240.0)
ce_t = r["ce_true"]
y_ni = neural.h_ni_population(
    ce_t, r["dt"], window=WINDOW_FIG, spread=neural.SWITCH_CV_CAL,
    ce_c=neural.CE_C_CAL, n_units=400, rng=rng,
)
kpk = int(np.argmax(ce_t))
ce_up, y_up = thin_pair(ce_t[: kpk + 1], y_ni[: kpk + 1], 90)
ce_dn, y_dn = thin_pair(ce_t[kpk:], y_ni[kpk:], 90)
out["hni_loop"] = {
    "window": round(float(WINDOW_FIG), 4),
    "window_pct_ce50": round(100.0 * WINDOW_FIG / neural.CE50, 1),
    "induction": {"ce": [round(v, 4) for v in ce_up.tolist()],
                  "bis": [round(v, 3) for v in y_up.tolist()]},
    "recovery": {"ce": [round(v, 4) for v in ce_dn.tolist()],
                 "bis": [round(v, 3) for v in y_dn.tolist()]},
}

# ------------------------------- simulated output traces for one ramp run
# These are what the fitter actually receives: one plasma trace (shared, because
# the PK is identical under both hypotheses) and two BIS traces. Both BIS traces
# carry the SAME monitor lag, so any difference between them is cortical.
tau = neural.bis_delay_minutes()
from scipy.signal import lfilter  # noqa: E402

def monitor(y, dt):
    aa = np.exp(-dt / tau)
    return lfilter([0.0, 1.0 - aa], [1.0, -aa], y - y[0]) + y[0]

rt, rce, rdt = r["t"], r["ce_true"], r["dt"]
bis_pk = monitor(neural.hill_asym(rce), rdt)
bis_ni = monitor(y_ni, rdt)
# Window the trace at the point the bistable BIS has recovered to 85, so the
# panel shows induction and emergence rather than a long flat tail.
back = np.where(bis_ni[int(np.argmin(bis_ni)):] > 85.0)[0]
kstop = int(np.argmin(bis_ni) + back[0] + 1) if len(back) else len(rt)
sl = slice(0, kstop)
rt, bis_pk, bis_ni = rt[sl], bis_pk[sl], bis_ni[sl]
c1w = r["c1"][sl]
ti, c1i = thin_pair(rt, c1w, 150)
_, bpk = thin_pair(rt, bis_pk, 150)
_, bni = thin_pair(rt, bis_ni, 150)
out["series"] = {
    "t": [round(v, 3) for v in ti.tolist()],
    "c1": [round(v, 4) for v in c1i.tolist()],
    "bis_pk": [round(v, 3) for v in bpk.tolist()],
    "bis_ni": [round(v, 3) for v in bni.tolist()],
}

# ------------------------- the plasma view: BIS against C_1 under H_PK
# The user-visible point: plotted against PLASMA concentration a loop appears
# even under the passive model, because the effect site lags the plasma. It is
# therefore not evidence of bistability. Computed from the same ramp run.
kpk_t = int(np.argmax(rce))
c1_all = r["c1"][: len(rt)]
pu_c1, pu_b = thin_pair(c1_all[: kpk_t + 1], bis_pk[: kpk_t + 1], 70)
pd_c1, pd_b = thin_pair(c1_all[kpk_t:], bis_pk[kpk_t:], 70)
out["plasma_loop"] = {
    "induction": {"c1": [round(v, 4) for v in pu_c1.tolist()],
                  "bis": [round(v, 3) for v in pu_b.tolist()]},
    "recovery": {"c1": [round(v, 4) for v in pd_c1.tolist()],
                 "bis": [round(v, 3) for v in pd_b.tolist()]},
    "c1_max": round(float(np.max(c1_all)), 3),
}

# ------------------------------------------------- cusp potential, 3 tilts
# V(s) = s^4/4 - a s^2/2 + u s, the potential of tau_n ds = (-s^3 + a s - u)dt
a = 1.0
s = np.linspace(-1.75, 1.75, 120)
wells = {}
for key, u in (("balanced", 0.0), ("tilted", 0.22), ("collapsed", 0.40)):
    V = s ** 4 / 4.0 - a * s ** 2 / 2.0 + u * s
    wells[key] = {"u": u, "s": [round(v, 4) for v in s.tolist()],
                  "v": [round(v, 5) for v in V.tolist()],
                  "roots": sorted(float(x) for x in
                                  np.roots([-1.0, 0.0, a, -u]).real
                                  if abs(np.imag(x)) < 1e-9)}
out["wells"] = wells
out["u_crit"] = round(float(neural.u_crit(a)), 4)

# ------------------------------------------------------------- constants
out["const"] = {
    "ke0": effect.KE0_POP,
    "tau_ke0": round(1.0 / effect.KE0_POP, 1),
    "ce50": neural.CE50,
    "e0": neural.BIS_BASELINE,
    "gamma_low": neural.GAMMA_LOW,
    "gamma_high": neural.GAMMA_HIGH,
    "bis_delay_s": round(15.0 + float(np.exp(neural.Q6_DELAY * neural.AGE_REF)), 1),
    "V1": pk.V1, "V2": pk.V2, "V3": pk.V3,
    "CL": pk.CL, "Q2": pk.Q2, "Q3": pk.Q3,
    "ramp_rates": list(protocol.DOUFAS_RATES),
    "peak_ce": protocol.PEAK_CE,
    "recover_to": protocol.RECOVER_TO,
}

dest = os.path.join(HERE, "fig1_data.json")
with open(dest, "w") as fh:
    json.dump(out, fh, separators=(",", ":"))

print("wrote", dest)
print("  ramp:  %.1f min, peak Ce %.2f, peak C1 %.2f"
      % (out["ramp"]["duration"], out["ramp"]["peak_ce"], out["ramp"]["peak_c1"]))
print("  bolus: %.1f min, peak Ce %.2f, peak C1 %.2f"
      % (out["bolus"]["duration"], out["bolus"]["peak_ce"], out["bolus"]["peak_c1"]))
print("  H_NI window %.3f ug/mL (%.0f%% of Ce50)"
      % (out["hni_loop"]["window"], out["hni_loop"]["window_pct_ce50"]))
print("  BIS delay %.1f s" % out["const"]["bis_delay_s"])
