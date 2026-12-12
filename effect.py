"""Layer 2: effect-site compartment.

    dCe/dt = ke0 (C1 - Ce)

The effect compartment draws drug from the central compartment but is too small
to return any, so the augmented 4x4 system is BLOCK-TRIANGULAR: the brain adds a
fourth eigenvalue -ke0 and leaves the three body modes untouched.  That is what
lets Layers 1 and 2 be analysed separately, and it is asserted here rather than
assumed.
"""

import numpy as np
from scipy.signal import lfilter

import pk

KE0_POP = 0.146   # min^-1, Eleveld 2018 Table 3 Q2 (arterial)


def augmented(M, ke0):
    """4x4 system for state (C1, C2, C3, Ce)."""
    A = np.zeros((4, 4))
    A[:3, :3] = M
    A[3, 0] = ke0
    A[3, 3] = -ke0
    return A


def assert_block_triangular(M, ke0, tol=1e-10):
    """Spectrum of the augmented system == PK spectrum union {-ke0}."""
    lam_pk, _ = pk.spectrum(M)
    lam_aug = np.sort(np.linalg.eigvals(augmented(M, ke0)).real)
    expected = np.sort(np.concatenate([lam_pk, [-ke0]]))
    err = np.max(np.abs(lam_aug - expected))
    assert err < tol, f"augmented spectrum != PK spectrum + {{-ke0}}: {err:.3e}"
    return lam_aug, expected, err


def ce_from_c1(c1, dt, ke0):
    """Exact zero-order-hold integration of dCe/dt = ke0 (C1 - Ce).

    Uses a first-order IIR filter, which is exact when C1 is held constant over
    each step.  Much faster than a Python loop and used inside the fitter, where
    it is evaluated thousands of times.
    """
    a = np.exp(-ke0 * dt)
    # Ce[n] = a*Ce[n-1] + (1-a)*C1[n-1]
    return lfilter([0.0, 1.0 - a], [1.0, -a], c1)


def _report():
    M = pk.build_M()
    lam_aug, expected, err = assert_block_triangular(M, KE0_POP)
    print("Augmented 4x4 spectrum (1/min):")
    print("  computed:", np.array2string(lam_aug, precision=6))
    print("  expected:", np.array2string(expected, precision=6))
    print(f"[ok] block-triangular: max |diff| = {err:.3e}")
    print(f"     brain adds eigenvalue -ke0 = {-KE0_POP:.6f} "
          f"(tau = {1/KE0_POP:.2f} min) and perturbs no body mode")

    # effect-site filter vs direct integration
    dt = 0.01
    t = np.arange(0.0, 60.0, dt)
    c1 = 3.0 * (1.0 - np.exp(-0.2 * t))
    ce = ce_from_c1(c1, dt, KE0_POP)
    ce_ref = np.zeros_like(ce)
    for k in range(1, len(t)):
        ce_ref[k] = ce_ref[k - 1] + dt * KE0_POP * (c1[k - 1] - ce_ref[k - 1])
    # Euler reference is O(dt); agreement to ~1e-4 confirms the filter
    d = np.max(np.abs(ce - ce_ref))
    print(f"[ok] ZOH filter vs Euler reference: max |diff| = {d:.3e} "
          f"(Euler is O(dt), dt={dt})")
    assert d < 1e-3

    print("\nAll Layer-2 assertions passed.")


if __name__ == "__main__":
    _report()
