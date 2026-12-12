"""Layer 3: the three competing hypotheses, all on one BIS scale.

H_PK   static asymmetric Hill curve of Ce.  Zero hysteresis in (Ce, y) at any rate.
H_PK'  H_PK plus the BIS monitor's own processing delay, which is part of the
       PUBLISHED Eleveld model: BISdelay(s) = 15 + exp(Q6 * AGE), Q6 = 0.0517,
       giving 21.1 s at age 35.  No bistability anywhere -- this is the floor
       that any claimed neural-inertia signal must clear.
H_NI   stochastic cusp:  tau_n ds = (-s^3 + a s - beta (Ce - Ce_c)) dt + sigma dW
       with s > 0 awake, s < 0 unconscious.

Eleveld et al. 2018 Table 3 (reference individual, arterial):
    Ce50 3.08 ug/mL, BISbaseline 93.0, gamma 1.89 below Ce50 / 1.47 above,
    residual BIS error 8.03, ke0 0.146 min^-1.
"""

import numpy as np
from scipy.signal import lfilter

# --- Eleveld 2018 PD ---------------------------------------------------------
BIS_BASELINE = 93.0          # == E_0; ONE name for the ceiling
CE50 = 3.08                  # ug/mL
GAMMA_LOW = 1.89             # Ce < Ce50
GAMMA_HIGH = 1.47            # Ce >= Ce50
BIS_RESID_SD = 8.03          # per-observation additive SD
Q6_DELAY = 0.0517
AGE_REF = 35.0

# --- calibrated cusp-population constants (see calibrate.py) ----------------
# Chosen so that H_NI's STATIC concentration-response curve reproduces the
# published one (effective Ce50 3.13 vs 3.08; effective Hill slope 1.76 vs the
# 1.667 geometric mean of Eleveld's 1.89/1.47). Without this the comparison
# measures curve shape rather than hysteresis.
CE_C_CAL = 4.1299        # ug/mL, median switch concentration of a unit
SWITCH_CV_CAL = 1.0523   # lognormal CV of switch concentrations across units

# inter-individual variability (Table 3)
CV_KE0 = 1.01                # 101 %
CV_CE50 = 0.523              # 52.3 %


def bis_delay_minutes(age=AGE_REF):
    """Eleveld BIS signal-processing delay, seconds -> minutes."""
    return (15.0 + np.exp(Q6_DELAY * age)) / 60.0


def hill_asym(ce, ce50=CE50, e0=BIS_BASELINE,
              g_low=GAMMA_LOW, g_high=GAMMA_HIGH):
    """Eleveld's asymmetric two-slope sigmoid. This is the GENERATING curve."""
    ce = np.maximum(np.asarray(ce, dtype=float), 0.0)
    g = np.where(ce < ce50, g_low, g_high)
    num = ce ** g
    return e0 * (1.0 - num / (ce50 ** g + num))


def hill_single(ce, ce50, gamma, e0=BIS_BASELINE):
    """Single-gamma Hill curve. This is the FITTED form (misspecified on
    purpose, exactly as the field fits it); the misspecification sits in every
    hypothesis equally and subtracts out of the H_NI - H_PK' separation."""
    ce = np.maximum(np.asarray(ce, dtype=float), 0.0)
    num = ce ** gamma
    return e0 * (1.0 - num / (ce50 ** gamma + num))


def h_pk(ce, ce50=CE50):
    return hill_asym(ce, ce50=ce50)


def h_pk_prime(ce, dt, ce50=CE50, age=AGE_REF):
    """H_PK then a first-order monitor lag of tau = BISdelay."""
    y = hill_asym(ce, ce50=ce50)
    tau = bis_delay_minutes(age)
    a = np.exp(-dt / tau)
    return lfilter([0.0, 1.0 - a], [1.0, -a], y - y[0]) + y[0]


# --- cusp ---------------------------------------------------------------------
def u_crit(a=1.0):
    """Fold location: three fixed points iff |u| < u_c."""
    return 2.0 * (a / 3.0) ** 1.5


def beta_from_window(window, a=1.0):
    """Bistable width in CONCENTRATION units: dCe = (4/beta)(a/3)^{3/2}."""
    return 4.0 * (a / 3.0) ** 1.5 / window


def window_from_beta(beta, a=1.0):
    return 4.0 * (a / 3.0) ** 1.5 / beta


def fixed_points(u, a=1.0):
    """Real roots of -s^3 + a s - u = 0, sorted ascending."""
    r = np.roots([-1.0, 0.0, a, -u])
    r = r[np.abs(r.imag) < 1e-9].real
    return np.sort(r)


def barrier_height(u, a=1.0):
    """Potential barrier between the two wells. U(s) = s^4/4 - a s^2/2 + u s.
    Returns (dU_from_upper, dU_from_lower); 0 when monostable."""
    r = fixed_points(u, a)
    if len(r) < 3:
        return 0.0, 0.0
    s_lo, s_mid, s_hi = r

    def U(s):
        return s ** 4 / 4.0 - a * s ** 2 / 2.0 + u * s
    return U(s_mid) - U(s_hi), U(s_mid) - U(s_lo)


def kramers_escape_time(u, tau_n, sigma, a=1.0):
    """Order-of-magnitude mean escape time from the metastable well (min).

    For ds = -U'(s)/tau_n dt + sigma dW the stationary weight is
    exp(-2 U /(tau_n sigma^2)), so the Arrhenius factor is 2 dU/(tau_n sigma^2).
    Prefactor taken as tau_n (order unity); only the exponent matters here.
    """
    dU_hi, dU_lo = barrier_height(u, a)
    dU = min(dU_hi, dU_lo) if (dU_hi > 0 and dU_lo > 0) else 0.0
    if dU <= 0:
        return 0.0
    expo = 2.0 * dU / (tau_n * sigma ** 2)
    return tau_n * np.exp(min(expo, 700.0))


def g_map(s, s0=0.5, e0=BIS_BASELINE):
    """Observable map for H_NI: same ceiling and floor as H_PK."""
    return e0 * 0.5 * (1.0 + np.tanh(s / s0))


def h_ni_population(ce, dt, window, spread, tau_n=0.5, sigma=0.2, a=1.0,
                    ce_c=CE50, s0=0.5, n_units=25, rng=None, sub_target=0.02):
    """Population of bistable cortical units with heterogeneous switch points.

    A SINGLE cusp cannot separate the two things this project must separate:
    beta sets both the hysteresis width and the steepness of the transition, so
    a narrow bistable window forces a near-vertical concentration-response
    curve that no Hill curve fits.  The residual that produces is curve-shape
    misfit, not hysteresis, and it swamps the measurement.

    BIS is an EEG-derived index integrating activity over cortical territory,
    so the natural fix is also the physical one: many bistable units whose
    switch concentrations are distributed with standard deviation `spread`.
    Then

        spread  ->  steepness of the mean static response   (match to Eleveld)
        window  ->  hysteresis width of each unit           (the signal)

    are independent knobs.  Units are integrated vectorised over `n_units`.
    """
    rng = np.random.default_rng() if rng is None else rng
    beta = beta_from_window(window, a)
    # lognormal: switch concentrations stay positive, and the right skew
    # reproduces the ASYMMETRY Eleveld measured (slope 1.89 below Ce50 vs
    # 1.47 above) without that asymmetry being put in by hand.
    sd_log = np.sqrt(np.log(1.0 + spread ** 2))          # spread == CV
    ce_c_i = ce_c * np.exp(rng.normal(0.0, sd_log, size=n_units)
                           - sd_log ** 2 / 2.0)
    s = np.full(n_units, np.sqrt(a))
    n = len(ce)
    ybar = np.empty(n)
    ybar[0] = float(np.mean(g_map(s, s0=s0)))
    for k in range(1, n):
        u = beta * (ce[k - 1] - ce_c_i)                      # (n_units,)
        s_scale = max(float(np.max(np.abs(s))),
                      float(np.cbrt(np.max(np.abs(u)))) + np.sqrt(a), 1.0)
        rate = (3.0 * s_scale ** 2 + a) / tau_n
        m = int(min(400, max(1, np.ceil(dt * rate / sub_target))))
        h = dt / m
        sq = sigma * np.sqrt(h)
        lim = 4.0 * s_scale
        for _ in range(m):
            s = s + h * (-s ** 3 + a * s - u) / tau_n + sq * rng.normal(
                size=n_units)
            np.clip(s, -lim, lim, out=s)
        ybar[k] = float(np.mean(g_map(s, s0=s0)))
    assert np.all(np.isfinite(ybar)), "cusp population diverged"
    return ybar


def h_ni(ce, dt, window, tau_n=0.5, sigma=0.2, a=1.0, ce_c=CE50,
         s0=0.5, rng=None, s_init=None, sub_target=0.02):
    """Simulate the stochastic cusp driven by Ce(t). Returns (y, s).

    A narrow bistable window means a large beta, which makes the cubic stiff:
    |u| can reach tens, the stable root sits near -|u|^(1/3), and explicit
    Euler at the outer dt overflows.  Each outer step is therefore subdivided
    until the local rate dt_sub * (3 s^2 + a)/tau_n stays below `sub_target`.
    Brownian increments scale as sqrt(dt_sub), so the noise law is unchanged.
    """
    rng = np.random.default_rng() if rng is None else rng
    beta = beta_from_window(window, a)
    n = len(ce)
    s = np.empty(n)
    cur = np.sqrt(a) if s_init is None else s_init      # start awake
    s[0] = cur
    for k in range(1, n):
        u = beta * (ce[k - 1] - ce_c)
        # bound on |s| over this step: the attracting root is ~|u|^(1/3)
        s_scale = max(abs(cur), np.cbrt(abs(u)) + np.sqrt(a), 1.0)
        rate = (3.0 * s_scale ** 2 + a) / tau_n
        m = int(min(2000, max(1, np.ceil(dt * rate / sub_target))))
        h = dt / m
        sq = sigma * np.sqrt(h)
        incs = rng.normal(size=m)
        lim = 4.0 * s_scale
        for j in range(m):
            cur = cur + h * (-cur ** 3 + a * cur - u) / tau_n + sq * incs[j]
            if cur > lim:
                cur = lim
            elif cur < -lim:
                cur = -lim
        s[k] = cur
    assert np.all(np.isfinite(s)), "cusp integration diverged"
    return g_map(s, s0=s0), s


def _report():
    print(f"BIS processing delay at age {AGE_REF:.0f}: "
          f"{bis_delay_minutes()*60:.1f} s = {bis_delay_minutes():.4f} min")
    assert abs(bis_delay_minutes() * 60 - 21.1) < 0.1

    # closed-form folds vs numerics
    a = 1.0
    uc = u_crit(a)
    print(f"\nFold location u_c = 2(a/3)^(3/2) = {uc:.6f}")
    n_in = len(fixed_points(0.99 * uc, a))
    n_out = len(fixed_points(1.01 * uc, a))
    print(f"  roots just inside  (u=0.99 u_c): {n_in}")
    print(f"  roots just outside (u=1.01 u_c): {n_out}")
    assert n_in == 3 and n_out == 1
    print("[ok] saddle-node folds match the closed form")

    # window <-> beta round trip
    for w in (0.05, 0.5, 1.2):
        b = beta_from_window(w, a)
        assert abs(window_from_beta(b, a) - w) < 1e-12
    print("[ok] window <-> beta round trip exact")

    # asymmetric Hill sanity
    print(f"\nAsymmetric Hill: y(0) = {hill_asym(0.0):.2f}, "
          f"y(Ce50) = {hill_asym(CE50):.2f}, y(10) = {hill_asym(10.0):.2f}")
    assert abs(hill_asym(0.0) - BIS_BASELINE) < 1e-9
    assert abs(hill_asym(CE50) - BIS_BASELINE / 2) < 1e-9
    print("[ok] y(0)=BISbaseline, y(Ce50)=BISbaseline/2")

    # g_map shares the ceiling/floor
    print(f"g_map(+inf) = {g_map(50.0):.4f}, g_map(-inf) = {g_map(-50.0):.4f}")
    assert abs(g_map(50.0) - BIS_BASELINE) < 1e-9 and abs(g_map(-50.0)) < 1e-9
    print("[ok] H_NI observable shares H_PK's asymptotes")

    # escape times across the noise levels we will sweep
    print("\nKramers escape time at u = 0 (deepest barrier), tau_n = 0.5 min:")
    for sigma in (0.10, 0.20, 0.35, 0.60):
        te = kramers_escape_time(0.0, 0.5, sigma)
        print(f"  sigma = {sigma:4.2f} -> escape ~ {te:12.3e} min")
    print("  (low-noise regime keeps the loop open; high noise closes it --")
    print("   this is the lower bound on the detectable ramp-rate region)")

    print("\nAll Layer-3 assertions passed.")


if __name__ == "__main__":
    _report()
