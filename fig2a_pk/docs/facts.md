# Facts for Figure 2A — propofol pharmacokinetic model

Every value is read from the project's own modules. Nothing is estimated.

| Quantity | Value | Source |
|---|---|---|
| Central (blood) volume $V_1$ | 6.28 L | `pk.py` V1, Eleveld 2018 reference individual |
| Lean tissue volume $V_2$ | 25.5 L | `pk.py` V2 |
| Fat volume $V_3$ | 273 L | `pk.py` V3 |
| Clearance $CL$ | 1.79 L/min | `pk.py` CL, from the central compartment only |
| Inter-compartment flow $Q_2$ | 1.83 L/min | `pk.py` Q2, Eleveld corrigendum (abstract printed 1.75) |
| Inter-compartment flow $Q_3$ | 1.11 L/min | `pk.py` Q3 |
| Effect-site rate constant $k_{e0}$ | 0.146 min^-1 | `effect.py` KE0_POP |
| Effect-site equation | dCe/dt = ke0 (C1 - Ce) | `effect.py` ce_from_c1 |

## Structure, from the matrix in `pk.build_M()`

M = [[-(CL+Q2+Q3)/V1, Q2/V1, Q3/V1], [Q2/V2, -Q2/V2, 0], [Q3/V3, 0, -Q3/V3]]

- Blood exchanges with lean tissue and with fat: two bidirectional arrows.
- Lean and fat do not exchange with each other: M[1][2] = M[2][1] = 0, so no arrow between them.
- Clearance leaves blood only: the -CL/V1 term appears in row 1 alone, so one outward arrow from blood.
- Infusion enters blood only: the forcing term is I(t)/V1 * e_1, so one inward arrow to blood.
- The effect site is not a row of M. It draws from C1 and returns nothing, so its arrow is one-way
  and is drawn dashed, outside the box that encloses the mass-balance model.

## Declared simplifications
- Volumes are fitted model parameters, not anatomical volumes; the drawn compartments are not to scale.
- The tissue illustrations are generic (skeletal muscle fibres, adipocytes); they identify the
  compartment, they are not histological drawings of any specimen.
