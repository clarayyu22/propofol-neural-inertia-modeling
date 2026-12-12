"""Layer 1: three-compartment propofol pharmacokinetics in CONCENTRATION coordinates.

Everything here is deterministic and self-checking. The point of this module is
not to produce a number but to establish the structural facts the rest of the
project leans on:

  1. The system matrix M is self-adjoint under the volume-weighted inner product
     <x,y>_V = sum_i x_i y_i V_i.  Hence real negative spectrum, V-orthogonal
     eigenvectors, and modal weights that are genuine orthogonal projections.
  2. Post-infusion decay is C_1(t) = sum_i w_i exp(lambda_i t), with the weights
     w_i(T) set by infusion duration T.  That is the modal account of the
     context-sensitive decrement curve.
  3. 1/|lambda_slow| is a DIAGNOSTIC marker, not a constraint: it records how far
     from quasi-static every clinically achievable ramp is.

Parameters: Eleveld et al., Br J Anaesth 2018;120:942-59, reference individual
(35 y, 70 kg, 170 cm, male, arterial sampling, no concomitant anaesthetics).
Q2 = 1.83 L/min is the CORRIGENDUM value for the reference individual, not the
Table 2 model parameter 1.75.
"""

import numpy as np

# --- Eleveld 2018 reference individual, PK -----------------------------------
V1, V2, V3 = 6.28, 25.5, 273.0          # litres
CL = 1.79                                # L/min
Q2 = 1.83                                # L/min  <- corrigendum (NOT 1.75)
Q3 = 1.11                                # L/min
Q2_TABLE2 = 1.75                         # model parameter, kept for the check

V = np.array([V1, V2, V3])


def build_M(v1=V1, v2=V2, v3=V3, cl=CL, q2=Q2, q3=Q3):
    """System matrix in concentration coordinates: dC/dt = M C + (I/V1) e_1."""
    return np.array([
        [-(cl + q2 + q3) / v1,  q2 / v1,  q3 / v1],
        [          q2 / v2,    -q2 / v2,      0.0],
        [          q3 / v3,         0.0, -q3 / v3],
    ])


def assert_self_adjoint(M, v=V, tol=1e-12):
    """w_i M_ij == w_j M_ji with w = V, and D M D^-1 symmetric, D = diag(sqrt(V))."""
    for i in range(3):
        for j in range(3):
            lhs, rhs = v[i] * M[i, j], v[j] * M[j, i]
            assert abs(lhs - rhs) <= tol * max(1.0, abs(lhs)), (
                f"self-adjointness fails at ({i},{j}): {lhs!r} != {rhs!r}")
    D = np.diag(np.sqrt(v))
    S = D @ M @ np.linalg.inv(D)
    asym = np.max(np.abs(S - S.T))
    assert asym <= 1e-12, f"symmetrized matrix not symmetric: {asym:.3e}"
    return S


def spectrum(M):
    """Eigenvalues/vectors, sorted fast -> slow. Asserts real and negative."""
    w, Vec = np.linalg.eig(M)
    assert np.max(np.abs(w.imag)) < 1e-12, f"complex spectrum: {w}"
    w = w.real
    Vec = Vec.real
    assert np.all(w < 0), f"non-negative eigenvalue: {w}"
    order = np.argsort(w)                      # most negative (fastest) first
    return w[order], Vec[:, order]


def v_inner(x, y, v=V):
    return float(np.sum(x * y * v))


def simulate(M, inflow_rate, t_grid, c0=None):
    """Forward-Euler-free: exact matrix exponential stepping on a uniform grid.

    inflow_rate: callable t -> infusion rate (mg/min), entering compartment 1.
    Returns array (len(t_grid), 3) of concentrations (mg/L == ug/mL).
    """
    from scipy.linalg import expm
    dt = t_grid[1] - t_grid[0]
    E = expm(M * dt)
    # zero-order hold on the input over each step
    Minv_term = np.linalg.solve(M, (E - np.eye(3)))
    C = np.zeros((len(t_grid), 3))
    if c0 is not None:
        C[0] = c0
    for k in range(1, len(t_grid)):
        b = np.array([inflow_rate(t_grid[k - 1]) / V1, 0.0, 0.0])
        C[k] = E @ C[k - 1] + Minv_term @ b
    return C


def modal_weights(M, state):
    """Project a concentration state onto the eigenbasis -> weights w_i.

    Because M is V-self-adjoint the eigenvectors are V-orthogonal, so the
    projection is an honest orthogonal projection and Parseval holds.
    """
    lam, Vec = spectrum(M)
    w = np.empty(3)
    for i in range(3):
        e = Vec[:, i]
        w[i] = v_inner(state, e) / v_inner(e, e)
    return lam, Vec, w


def _report():
    M = build_M()
    print("M (concentration coordinates), 1/min:")
    print(np.array2string(M, precision=6, suppress_small=False))

    assert_self_adjoint(M)
    print("\n[ok] V-weighted self-adjointness: w_i M_ij == w_j M_ji with w = V")
    print("[ok] diag(sqrt(V)) symmetrizes M")

    # corrigendum check
    assert abs(Q2 - 1.83) < 1e-12
    print(f"[ok] reference-individual Q2 = {Q2} L/min "
          f"(Table 2 model parameter {Q2_TABLE2}; ratio {Q2/Q2_TABLE2:.4f})")

    lam, Vec = spectrum(M)
    print("\nEigenvalues (1/min) and time constants:")
    for i, l in enumerate(lam):
        print(f"  lambda_{i+1} = {l: .6f}   tau = {1/abs(l):10.2f} min "
              f"= {1/abs(l)/60:7.2f} h")

    slow = lam[np.argmin(np.abs(lam))]
    print(f"\nlambda_slow = {slow:.6f} /min  ->  1/|lambda_slow| = "
          f"{1/abs(slow):.1f} min = {1/abs(slow)/60:.2f} h")
    print("  (DIAGNOSTIC marker only: the duration a ramp would need to count as")
    print("   quasi-static. Doufas ramps reach LOR in 5-29 min, so none are")
    print("   quasi-static -- and the joint multi-rate fit does not require it.)")

    # V-orthogonality of eigenvectors
    print("\nV-orthogonality of eigenvectors (should be ~0 off-diagonal):")
    G = np.array([[v_inner(Vec[:, i], Vec[:, j]) for j in range(3)]
                  for i in range(3)])
    Gn = G / np.sqrt(np.outer(np.diag(G), np.diag(G)))
    print(np.array2string(Gn, precision=9, suppress_small=True))
    offdiag = np.max(np.abs(Gn - np.eye(3)))
    assert offdiag < 1e-10, f"eigenvectors not V-orthogonal: {offdiag:.3e}"
    print(f"[ok] max off-diagonal = {offdiag:.2e}")

    # --- modal reconstruction check: free decay from an arbitrary state ------
    rng = np.random.default_rng(0)
    c0 = np.abs(rng.normal(size=3)) * np.array([3.0, 2.0, 0.5])
    t = np.linspace(0.0, 120.0, 4001)
    num = simulate(M, lambda _t: 0.0, t, c0=c0)

    lam3, Vec3, w = modal_weights(M, c0)
    modal_C1 = sum(w[i] * Vec3[0, i] * np.exp(lam3[i] * t) for i in range(3))
    err = np.max(np.abs(modal_C1 - num[:, 0]))
    print(f"\n[ok] modal reconstruction vs numerical integration: "
          f"max |diff| = {err:.3e} mg/L")
    assert err < 1e-8, "modal reconstruction disagrees with integration"

    # --- w_i(T): the modal account of context-sensitive decrement -----------
    print("\nModal weights at infusion cessation, by infusion duration T")
    print("(constant 10 mg/min infusion; weights normalized to sum |w| = 1)")
    print(f"{'T (min)':>9} {'w_fast':>10} {'w_mid':>10} {'w_slow':>10}"
          f" {'C1 (ug/mL)':>12}")
    for T in (1.0, 5.0, 15.0, 60.0, 240.0, 600.0):
        tt = np.linspace(0.0, T, max(2, int(T * 20) + 1))
        Ci = simulate(M, lambda _t: 10.0, tt)
        state = Ci[-1]
        _, _, wT = modal_weights(M, state)
        wn = wT / np.sum(np.abs(wT))
        print(f"{T:9.1f} {wn[0]:10.4f} {wn[1]:10.4f} {wn[2]:10.4f}"
              f" {state[0]:12.4f}")
    print("\n  Fast-mode share falls and slow-mode share rises with infusion")
    print("  duration: the state rotates through the eigenbasis. That rotation")
    print("  IS the context-sensitive decrement curve.")

    # --- mass balance -------------------------------------------------------
    T = 30.0
    tt = np.linspace(0.0, T, 60001)
    Ci = simulate(M, lambda _t: 10.0, tt)
    amounts = Ci * V
    given = 10.0 * T
    eliminated = np.trapezoid(CL * Ci[:, 0], tt)
    remaining = amounts[-1].sum()
    rel = abs(given - eliminated - remaining) / given
    print(f"\nMass balance over {T:.0f} min at 10 mg/min:")
    print(f"  given {given:.4f} mg | eliminated {eliminated:.4f} mg"
          f" | remaining {remaining:.4f} mg | rel. error {rel:.2e}")
    assert rel < 1e-5, "mass balance violated"
    print("[ok] mass balance")

    print("\nAll Layer-1 assertions passed.")


if __name__ == "__main__":
    _report()
