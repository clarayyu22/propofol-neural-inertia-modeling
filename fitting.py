"""Layer 4b: the estimator under test.

The field estimates ke0 by making the concentration-effect relation
single-valued.  Raw enclosed loop area is a DEGENERATE objective: as
ke0_hat -> 0 the modelled Ce_hat barely moves, the loop's x-extent collapses,
and the area -> 0 regardless of hypothesis.  So the objective here is the
residual of the best-fit single-valued Hill curve through (Ce_hat, y), which is
bounded away from its minimum at both extremes of ke0_hat.

Two fits:
  joint_fit     one ke0_hat per subject across ALL five ramps  <- the test
  per_rate_fit  one ke0_hat per ramp                           <- Figure 4
"""

import numpy as np
from scipy.optimize import minimize

import effect
import neural

KE0_BOUNDS = (1e-3, 10.0)


def _predict(c1, dt, ke0_hat, ce50, gamma):
    ce_hat = effect.ce_from_c1(c1, dt, ke0_hat)
    return neural.hill_single(ce_hat, ce50, gamma), ce_hat


def _pooled_rms(theta, ramps):
    """theta = (log ke0_hat, ce50, gamma). Pooled RMS in BIS units."""
    ke0_hat, ce50, gamma = np.exp(theta[0]), theta[1], theta[2]
    if not (KE0_BOUNDS[0] <= ke0_hat <= KE0_BOUNDS[1]):
        return 1e6
    if not (0.2 <= ce50 <= 20.0) or not (0.3 <= gamma <= 12.0):
        return 1e6
    sse, n = 0.0, 0
    for c1, y, dt in ramps:
        yhat, _ = _predict(c1, dt, ke0_hat, ce50, gamma)
        d = y - yhat
        sse += float(d @ d)
        n += len(d)
    return np.sqrt(sse / n)


def joint_fit(ramps, x0=(0.146, neural.CE50, 1.6)):
    """One ke0_hat (+ Ce50, gamma) for all ramps of one subject."""
    theta0 = np.array([np.log(x0[0]), x0[1], x0[2]])
    best = None
    for seed_ke0 in (x0[0], 0.3):
        t0 = theta0.copy()
        t0[0] = np.log(seed_ke0)
        r = minimize(_pooled_rms, t0, args=(ramps,), method="Nelder-Mead",
                     options=dict(xatol=1e-4, fatol=1e-6, maxiter=4000,
                                  maxfev=4000))
        if best is None or r.fun < best.fun:
            best = r
    return dict(ke0=float(np.exp(best.x[0])), ce50=float(best.x[1]),
                gamma=float(best.x[2]), R=float(best.fun))


def per_rate_fit(ramps, **kw):
    return [joint_fit([r], **kw) for r in ramps]


def assert_non_degenerate(ramps, fit, factor=1e-2, tol=1.05):
    """Objective must rise at BOTH ends of ke0_hat, else the slope in Figure 4
    would be an artifact of the objective rather than evidence."""
    lo = _pooled_rms(np.array([np.log(KE0_BOUNDS[0] * 2), fit["ce50"],
                               fit["gamma"]]), ramps)
    hi = _pooled_rms(np.array([np.log(KE0_BOUNDS[1] / 2), fit["ce50"],
                               fit["gamma"]]), ramps)
    assert lo > tol * fit["R"], (
        f"objective degenerate as ke0->0: {lo:.4f} vs min {fit['R']:.4f}")
    assert hi > tol * fit["R"], (
        f"objective degenerate as ke0->inf: {hi:.4f} vs min {fit['R']:.4f}")
    return lo, hi


def _report():
    import protocol
    rng = np.random.default_rng(1)
    dt = 0.05
    ke0_true = 0.146

    ramps = []
    for r in protocol.DOUFAS_RATES:
        run = protocol.run_protocol(r, dt=dt, ke0_true=ke0_true)
        y = neural.hill_asym(run["ce_true"])
        ramps.append((run["c1"], y, dt))

    print("Noiseless recovery of a known ke0 (H_PK generating model):")
    fit = joint_fit(ramps)
    print(f"  true ke0 = {ke0_true:.4f}   fitted = {fit['ke0']:.4f}   "
          f"rel err = {abs(fit['ke0']-ke0_true)/ke0_true*100:.3f}%")
    print(f"  Ce50 {fit['ce50']:.4f} (true {neural.CE50})   "
          f"gamma {fit['gamma']:.4f} (true 1.89/1.47 asym)   R = {fit['R']:.4f}")
    assert abs(fit["ke0"] - ke0_true) / ke0_true < 0.05, "ke0 not recovered"
    print("[ok] ke0 recovered to better than 5% with no noise")

    lo, hi = assert_non_degenerate(ramps, fit)
    print(f"\n[ok] objective non-degenerate: R(ke0->0) = {lo:.3f}, "
          f"R(ke0->inf) = {hi:.3f}, R(min) = {fit['R']:.3f}")

    print(f"\n  (R_min = {fit['R']:.3f} BIS units is the single-gamma "
          f"misspecification floor:")
    print("   the generating curve is Eleveld's asymmetric two-slope sigmoid,")
    print("   the fitted curve is single-gamma. It sits in EVERY hypothesis")
    print("   equally and subtracts out of the H_NI - H_PK' separation.)")

    print("\nAll Layer-4b assertions passed.")


if __name__ == "__main__":
    _report()
