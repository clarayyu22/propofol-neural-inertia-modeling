"""Layer 4a: ramp protocols realized by a NON-NEGATIVE infusion schedule.

The Doufas protocol targets a constant rate of rise of EFFECT-SITE
concentration (0.1-0.9 ug/mL/min).  A real pump computes the infusion from the
population model, so Ce is targeted indirectly:

    Ce_target  ->  C1_target = Ce_target + Ce_target' / ke0_pop
               ->  I(t) = V1 (C1' - M11 C1 - M12 C2 - M13 C3),  clamped at I >= 0

The clamp is the whole point.  On the DESCENDING limb the pump can only stop;
it cannot remove drug.  Plasma therefore falls no faster than clearance and
redistribution allow, which is what bounds the achievable ramp rate from above.
"""

import numpy as np
from scipy.linalg import expm

import pk
import effect

DOUFAS_RATES = (0.1, 0.3, 0.5, 0.7, 0.9)   # ug/mL/min, effect-site rise
PEAK_CE = 5.0                               # ug/mL, ~1.6 x Ce50


def triangular_ce_target(rate, dt, peak=PEAK_CE):
    """Up at `rate`, down at `rate`. Returns (t, ce_target)."""
    t_up = peak / rate
    t = np.arange(0.0, 2.0 * t_up + dt, dt)
    ce = np.where(t <= t_up, rate * t, peak - rate * (t - t_up))
    return t, np.maximum(ce, 0.0)


RECOVER_TO = 0.8        # ug/mL: observe until Ce falls this far (0.26 x Ce50)
MAX_TAIL = 60.0         # min: cap on the recovery observation window


def run_protocol(rate, dt=0.05, ke0_pop=effect.KE0_POP, ke0_true=None,
                 peak=PEAK_CE, M=None, recover_to=RECOVER_TO,
                 max_tail=MAX_TAIL):
    """Simulate one ramp with a non-negative infusion schedule.

    The triangular target is followed by a RECOVERY TAIL, observed until Ce
    falls below `recover_to`.  Without it the record ends while Ce is still
    high at the fast rates (3.9 ug/mL at 0.9 ug/mL/min, above Ce50), the
    descending limb never crosses the midpoint, and no hysteresis loop closes
    -- so the fast ramps would carry no loop to detect.  Doufas et al. likewise
    observed recovery after the infusion stopped.

    The tail is not rate-controlled and needs no pump authority: the target is
    simply zero, `want` goes negative, and the clamp holds the infusion at 0.
    The five tails nonetheless differ, because the five ramps leave the deep
    compartment loaded very differently (C3 varies 2.7x at peak).

    Returns dict with t, ce_target, c1, ce_true, infusion, clamped_fraction,
    and max |ce_true - ce_target| on the ASCENDING limb (where the pump has
    authority).
    """
    if M is None:
        M = pk.build_M()
    if ke0_true is None:
        ke0_true = ke0_pop

    t, ce_t = triangular_ce_target(rate, dt, peak)
    n_tail = int(round(max_tail / dt))
    if n_tail > 0:
        t = np.concatenate([t, t[-1] + dt * np.arange(1, n_tail + 1)])
        ce_t = np.concatenate([ce_t, np.zeros(n_tail)])
    n = len(t)

    # plasma target implied by the effect-site target under the POPULATION model
    dce = np.gradient(ce_t, dt)
    c1_t = ce_t + dce / ke0_pop
    c1_t = np.maximum(c1_t, 0.0)

    E = expm(M * dt)
    Minv = np.linalg.solve(M, (E - np.eye(3)))

    C = np.zeros((n, 3))
    I = np.zeros(n)
    for k in range(n - 1):
        want = (c1_t[k + 1] - C[k, 0]) / dt
        drift = M[0] @ C[k]
        I[k] = max(0.0, pk.V1 * (want - drift))
        b = np.array([I[k] / pk.V1, 0.0, 0.0])
        C[k + 1] = E @ C[k] + Minv @ b

    ce_true = effect.ce_from_c1(C[:, 0], dt, ke0_true)

    # Trim the tail at the moment Ce has recovered past `recover_to`, so the
    # record is as short as it can be while still closing the loop.
    kpk = int(np.argmax(ce_true))
    below = np.where(ce_true[kpk:] < recover_to)[0]
    stop = int(kpk + below[0] + 1) if len(below) else n
    sl = slice(0, stop)
    t, ce_t, C, I, ce_true = t[sl], ce_t[sl], C[sl], I[sl], ce_true[sl]

    up = t <= (peak / rate)
    return {
        "rate": rate, "t": t, "dt": dt,
        "ce_target": ce_t, "c1": C[:, 0], "C": C,
        "ce_true": ce_true, "infusion": I,
        "clamped_fraction": float(np.mean(I[:-1] <= 1e-12)),
        "max_dev_up": float(np.max(np.abs(ce_true[up] - ce_t[up]))),
        "duration": float(t[-1]),
        "recovered": bool(len(below) > 0),
        "ce_end": float(ce_true[-1]),
    }


def run_bolus(dose_mg=150.0, infuse_min=0.5, dt=0.05, observe_min=90.0,
              ke0_pop=effect.KE0_POP, ke0_true=None, M=None,
              recover_to=RECOVER_TO):
    """A BOLUS protocol: fixed dose over `infuse_min`, then observe.

    This is the design Schnider et al. used, and the one Doufas et al. could
    not reconcile with their own ramp-derived ke0.  It is not a ramp with a
    large `rate`: at rates above ~2 ug/mL/min the pump can no longer track a
    targeted effect-site ramp at all (max_dev_up exceeds 1 ug/mL), so a fast
    "ramp" is a mislabelled bolus.  Running the real thing keeps the protocol
    honest.

    The point of contrast: a bolus sweeps the effect site through any bistable
    window in seconds, so a hysteresis loop of fixed concentration width costs
    almost no TIME and cannot masquerade as equilibration delay.
    """
    if M is None:
        M = pk.build_M()
    if ke0_true is None:
        ke0_true = ke0_pop

    n = int(round(observe_min / dt)) + 1
    t = np.arange(n) * dt
    rate_mg_min = dose_mg / infuse_min
    I = np.where(t < infuse_min, rate_mg_min, 0.0)

    E = expm(M * dt)
    Minv = np.linalg.solve(M, (E - np.eye(3)))
    C = np.zeros((n, 3))
    for k in range(n - 1):
        b = np.array([I[k] / pk.V1, 0.0, 0.0])
        C[k + 1] = E @ C[k] + Minv @ b

    ce_true = effect.ce_from_c1(C[:, 0], dt, ke0_true)
    kpk = int(np.argmax(ce_true))
    below = np.where(ce_true[kpk:] < recover_to)[0]
    stop = int(kpk + below[0] + 1) if len(below) else n
    sl = slice(0, stop)
    return {
        "rate": np.nan, "t": t[sl], "dt": dt, "ce_target": np.zeros(stop),
        "c1": C[sl, 0], "C": C[sl], "ce_true": ce_true[sl], "infusion": I[sl],
        "clamped_fraction": float(np.mean(I[:stop] <= 1e-12)),
        "max_dev_up": 0.0, "duration": float(t[sl][-1]),
        "recovered": bool(len(below) > 0), "ce_end": float(ce_true[sl][-1]),
        "dose_mg": dose_mg,
        "peak_rate": float(np.max(np.gradient(ce_true[:kpk + 1], dt)))
        if kpk > 1 else np.nan,
    }


def _report():
    M = pk.build_M()
    print(f"Triangular effect-site ramps to {PEAK_CE} ug/mL, "
          f"non-negative infusion, population ke0 = {effect.KE0_POP}\n")
    print(f"{'rate':>6} {'ramp':>7} {'dur(min)':>9} {'peak C1':>9} "
          f"{'peak Ce':>9} {'Ce end':>8} {'clamped':>9} {'maxdev_up':>10}")
    runs = {}
    for r in DOUFAS_RATES:
        run = run_protocol(r, M=M)
        runs[r] = run
        print(f"{r:6.1f} {2*PEAK_CE/r:7.1f} {run['duration']:9.1f} "
              f"{run['c1'].max():9.3f} {run['ce_true'].max():9.3f} "
              f"{run['ce_end']:8.3f} "
              f"{run['clamped_fraction']*100:8.1f}% {run['max_dev_up']:10.4f}")

    print("\nInfusion is clamped at zero for roughly the whole descending limb,")
    print("as it must be: a pump cannot remove drug. The descending limb is")
    print("therefore NOT rate-controlled, which is exactly the achievability")
    print("ceiling the design predicted.")

    for r, run in runs.items():
        assert np.all(run["infusion"] >= -1e-12), "negative infusion"
        assert run["max_dev_up"] < 0.25, (
            f"effect-site target not tracked on the way up at rate {r}: "
            f"{run['max_dev_up']:.3f}")
        assert run["recovered"], (
            f"rate {r}: Ce never fell below {RECOVER_TO} within the "
            f"{MAX_TAIL} min tail (ended at {run['ce_end']:.3f}) -- the "
            "descending limb would not close and no loop could be measured")
    print("\n[ok] infusion non-negative everywhere")
    print("[ok] effect-site target tracked on the ascending limb (all rates)")
    print(f"[ok] Ce recovered below {RECOVER_TO} ug/mL on every ramp, so the "
          "descending\n     limb crosses the midpoint and the loop closes")

    # the five protocols load the deep compartment very differently
    print("\nDeep-compartment loading at peak (C3, ug/mL) -- why the five")
    print("rates are NOT pharmacokinetically equivalent:")
    for r, run in runs.items():
        kpk = int(np.argmax(run["ce_true"]))
        print(f"  rate {r:3.1f}: C3 = {run['C'][kpk, 2]:.4f} "
              f"at t = {run['t'][kpk]:6.1f} min")

    print("\nAll Layer-4a assertions passed.")


if __name__ == "__main__":
    _report()
