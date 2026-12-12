"""Calibrate the cusp's NOISE level against Eleveld's published Hill slope.

Why this is necessary.  The comparison R_HNI vs R_HPK' is only a test of
HYSTERESIS if the two hypotheses share the same static concentration-response
curve.  They do not automatically: a deterministic (or very-low-noise) cusp
switches abruptly, giving an effectively infinite Hill slope, whereas Eleveld's
measured curve is gradual (gamma 1.89 below Ce50, 1.47 above).  Fitting a Hill
to a step leaves a large residual that has nothing to do with hysteresis -- and
that is exactly the artefact that made the first sweep report a spurious 1%
detection threshold, flat across the whole window range.

The resolution is the mechanism Proekt & Kelz rely on: with enough noise the
system samples both wells, and the BIS monitor's own ~21 s epoch averaging turns
that switching into a GRADED response.  So sigma is not free -- it is pinned by
requiring the simulated static response to have the published slope.

This module finds that sigma.
"""

import numpy as np

import effect
import neural
import protocol

SLOW_RATE = 0.05          # ug/mL/min: slow enough to be near-static
DT = 0.05


def effective_slope(sigma, tau_n=0.5, window=0.001, n_rep=6, seed=0,
                    rate=SLOW_RATE):
    """Fit a single-gamma Hill to the ASCENDING limb of a slow ramp.

    A near-zero bistable window is used so the measured slope reflects noise
    smoothing alone, not hysteresis.
    """
    from scipy.optimize import curve_fit
    run = protocol.run_protocol(rate, dt=DT)
    ce = effect.ce_from_c1(run["c1"], DT, effect.KE0_POP)
    k_pk = int(np.argmax(ce))
    tau_mon = neural.bis_delay_minutes()
    a_mon = np.exp(-DT / tau_mon)
    from scipy.signal import lfilter

    ys = []
    for i in range(n_rep):
        y, _ = neural.h_ni(ce, DT, window, tau_n=tau_n, sigma=sigma,
                           ce_c=neural.CE50,
                           rng=np.random.default_rng(seed + i))
        y = lfilter([0.0, 1.0 - a_mon], [1.0, -a_mon], y - y[0]) + y[0]
        ys.append(y[:k_pk])
    Y = np.mean(ys, axis=0)
    X = ce[:k_pk]

    def f(c, ce50, g):
        return neural.hill_single(c, ce50, g)
    try:
        popt, _ = curve_fit(f, X, Y, p0=[neural.CE50, 2.0],
                            bounds=([0.5, 0.2], [10.0, 60.0]), maxfev=20000)
    except Exception:
        return np.nan, np.nan
    return float(popt[1]), float(popt[0])


def target_slope():
    """One number to match: Eleveld's two slopes, geometric mean."""
    return float(np.sqrt(neural.GAMMA_LOW * neural.GAMMA_HIGH))


def _report():
    tgt = target_slope()
    print(f"Target Hill slope (geometric mean of Eleveld's 1.89 / 1.47): "
          f"{tgt:.3f}\n")
    print(f"{'sigma':>7} {'eff. slope':>12} {'eff. Ce50':>11} "
          f"{'escape@u=0 (min)':>18}")
    rows = []
    for sigma in (0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.3, 1.6):
        g, c50 = effective_slope(sigma)
        te = neural.kramers_escape_time(0.0, 0.5, sigma)
        rows.append((sigma, g))
        print(f"{sigma:7.2f} {g:12.3f} {c50:11.3f} {te:18.3e}")

    good = [(s, g) for s, g in rows if np.isfinite(g)]
    best = min(good, key=lambda r: abs(r[1] - tgt))
    print(f"\nClosest to target: sigma = {best[0]:.2f} "
          f"(slope {best[1]:.3f} vs target {tgt:.3f})")
    print("\nInterpretation: very low sigma gives a near-step response (huge")
    print("slope) that no Hill curve fits, which would masquerade as a")
    print("hysteresis signal. The calibrated sigma makes H_NI's STATIC curve")
    print("match the published one, so the R_HNI - R_HPK' separation isolates")
    print("hysteresis instead of curve shape.")
    return best


if __name__ == "__main__":
    _report()
