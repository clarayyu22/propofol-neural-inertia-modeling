// Draft B — concept 4: two worlds, divided. A barrier runs the full height of the figure and
// separates the simulation (what is true) from the analysis (what the investigator may use).
import * as D from '../engine/bio.js';
import * as P from './parts.js';

export const figure = { width: 183, height: 100, name: 'fig1_design_b', format: 'journal', illustrate: true };

const K = P.K, W = P.W;
const UP = (s) => s.toUpperCase();

export default async function draw(F, L) {
  const data = await (await fetch('/figure/data/fig1_data.json')).json();
  const root = F.root;

  // ---- the two worlds -------------------------------------------------------------------
  const BX = L.mm(112);                       // the barrier
  const TOP = L.mm(4), BOT = L.mm(84);
  L.rect(root, L.mm(1), TOP, L.mm(110), BOT - TOP, { r: 3, fill: '#FAFBFC', stroke: '#DFE3E7', width: W.hair });
  L.rect(root, L.mm(114), TOP, L.mm(68), BOT - TOP, { r: 3, fill: '#FFFFFF', stroke: '#DFE3E7', width: W.hair });
  L.text(root, L.mm(4), TOP + 7, 'Simulation: data-generating model', { anchor: 'start', valign: 'middle', size: 6.6, weight: 'bold', color: K.ink });
  L.text(root, L.mm(117), TOP + 7, 'Analysis: fitted model', { anchor: 'start', valign: 'middle', size: 6.6, weight: 'bold', color: K.ink });

  const a = F.panel('a', { x: 2, y: 9, w: 38, h: 72, labelFormat: UP });
  const b = F.panel('b', { x: 41, y: 9, w: 69, h: 72, labelFormat: UP });
  const cc = F.panel('c', { x: 115, y: 9, w: 38, h: 72, labelFormat: UP });
  const dd = F.panel('d', { x: 153.5, y: 9, w: 28, h: 72, labelFormat: UP });

  // ================= panel a =================
  D.syringe(a, [34, 20], 180, 30, { level: 0.62, color: K.drug, stroke: K.body, F, name: 'pump' });
  L.text(a, 17, 30, 'Infusion pump', { anchor: 'middle', valign: 'top', size: 5, color: K.body });
  P.protocolInset(a, 52, 8, 46, 17, data.ramp, { title: 'Ramp', sub: '0.1–0.9 µg/mL/min', tmax: 50 });
  P.protocolInset(a, 52, 42, 46, 17, data.bolus, { title: 'Bolus', sub: '200 mg / 30 s', tmax: 50 });
  L.arrow(a, [36, 20], [48, 17], { head: 2.4, width: W.thin, stroke: K.body });
  L.arrow(a, [36, 22], [48, 50], { head: 2.4, width: W.thin, stroke: K.body, bend: 0.14 });
  L.bracket(a, [52, 68], [98, 68], { side: 'bottom', depth: 3, stroke: K.mid, width: W.thin });
  L.arrow(a, [75, 73], [75, 84], { head: 2.8, width: W.normal, stroke: K.ink });

  L.rect(a, 2, 84, 104, 104, { r: 2.5, fill: '#FFFFFF', stroke: K.shellLine, width: W.hair });
  L.text(a, 54, 88, 'Three-compartment PK', { anchor: 'middle', valign: 'top', size: 5.4, weight: 'bold', color: K.ink });
  L.box(a, 5, 102, 27, 16, 'Lean', { fill: K.shell, stroke: K.mid, size: 5, color: K.body, F, name: 'lean' });
  L.box(a, 40, 102, 27, 16, 'Blood', { fill: '#FFFFFF', stroke: K.ink, width: W.normal, size: 5.2, color: K.ink, F, name: 'blood' });
  L.box(a, 75, 102, 27, 16, 'Fat', { fill: K.shell, stroke: K.mid, size: 5, color: K.body, F, name: 'fat' });
  L.text(a, 18, 120, '25.5 L', { anchor: 'middle', valign: 'top', size: 4.5, color: K.mid });
  L.text(a, 53, 120, '6.28 L', { anchor: 'middle', valign: 'top', size: 4.5, color: K.mid });
  L.text(a, 88, 120, '273 L', { anchor: 'middle', valign: 'top', size: 4.5, color: K.mid });
  L.arrow(a, [38, 108], [34, 108], { both: true, head: 2.3, width: W.thin, stroke: K.body });
  L.arrow(a, [69, 108], [73, 108], { both: true, head: 2.3, width: W.thin, stroke: K.body });
  L.arrow(a, [45, 118], [34, 133], { head: 2.5, width: W.thin, stroke: K.body });
  L.text(a, 30, 135, 'Clearance', { anchor: 'middle', valign: 'top', size: 4.6, color: K.body });
  L.text(a, 30, 141, '1.79 L/min', { anchor: 'middle', valign: 'top', size: 4.4, color: K.mid });

  L.arrow(a, [62, 118], [62, 152], { head: 2.8, width: W.normal, stroke: K.ink });
  L.text(a, 66, 127, '*k*_{e0} = 0.146 min^{−1}', { anchor: 'start', valign: 'middle', size: 4.9, color: K.ink });
  L.text(a, 66, 134, 'true value', { anchor: 'start', valign: 'middle', size: 4.4, color: K.mid });
  L.box(a, 48, 152, 29, 16, 'Effect site', { fill: '#FFFFFF', stroke: K.ink, width: W.normal, size: 5, color: K.ink, F, name: 'effect' });
  L.text(a, 62, 170, 'brain, *C*_{e}', { anchor: 'middle', valign: 'top', size: 4.6, color: K.mid });
  L.text(a, 54, 180, 'd*C*_{e}/d*t* = *k*_{e0}(*C*_{1} − *C*_{e})', { anchor: 'middle', valign: 'top', size: 5, color: K.ink });

  L.text(a, 54, 196, 'Identical under both hypotheses', { anchor: 'middle', valign: 'top', size: 5.2, weight: 'bold', color: K.body });

  // ================= panel b =================
  const BARX = 164;
  L.rect(b, 2, 4, BARX - 8, 80, { r: 2.5, fill: '#FFFFFF', stroke: K.pkMid, width: W.hair });
  L.text(b, 8, 8, '{' + K.pk + '|**H**_{**PK**}  **Passive**}', { anchor: 'start', valign: 'top', size: 5.8 });
  const fp = P.passivePlot(b, 28, 26, 64, 42, data.hpk_curve, { xlabel: '*C*_{e}  (µg/mL)', xlabelGap: 12 });
  L.text(b, fp.X(1.1), fp.Y(80) - 2, 'induction', { anchor: 'middle', valign: 'bottom', size: 4.5, color: K.pk });
  L.text(b, fp.X(4.7), fp.Y(24) + 2, 'recovery', { anchor: 'middle', valign: 'top', size: 4.5, color: K.pkMid });
  L.text(b, 102, 28, 'One curve: induction\nand recovery coincide.', { anchor: 'start', valign: 'top', size: 5, color: K.ink, lineGap: 1.4 });
  L.text(b, 102, 50, 'Response depends on\ncurrent effect-site\nconcentration.', { anchor: 'start', valign: 'top', size: 5, color: K.pk, lineGap: 1.4 });

  L.rect(b, 2, 92, BARX - 8, 92, { r: 2.5, fill: '#FFFFFF', stroke: K.niMid, width: W.hair });
  L.text(b, 8, 96, '{' + K.ni + '|**H**_{**NI**}  **Bistable**}', { anchor: 'start', valign: 'top', size: 5.8 });
  const bp = P.bistablePlot(b, 28, 114, 64, 42, data.hni_loop, { xlabel: '*C*_{e}  (µg/mL)', xlabelGap: 12 });
  const f2 = bp.f, yl = f2.Y(50);
  L.arrow(b, [f2.X(1.62), yl], [f2.X(4.14), yl], { both: true, head: 2.2, width: W.thin, stroke: K.ni });
  L.text(b, f2.X(2.9), yl - 2.4, 'Δ*C*_{e}', { anchor: 'middle', valign: 'bottom', size: 5, color: K.ni, halo: true });
  L.text(b, f2.X(1.25), f2.Y(78), 'recovery', { anchor: 'middle', valign: 'middle', size: 4.5, color: K.ni, halo: true });
  L.text(b, f2.X(4.9), f2.Y(70), 'induction', { anchor: 'middle', valign: 'middle', size: 4.5, color: K.ni, halo: true });
  L.text(b, 102, 96, 'Two branches: the cortex\nkeeps its previous state.', { anchor: 'start', valign: 'top', size: 5, color: K.ink, lineGap: 1.4 });
  P.wells(b, 102, 120, 50, 22, data.wells);
  L.text(b, 102, 152, 'Response depends on\nconcentration and\nprevious cortical state.', { anchor: 'start', valign: 'top', size: 5, color: K.ni, lineGap: 1.4 });
  L.text(b, 8, 176, 'Δ*C*_{e} = 0 recovers **H**_{**PK**}', { anchor: 'start', valign: 'top', size: 4.8, color: K.mid });

  L.rect(b, BARX, 4, 20, 180, { r: 2.5, fill: K.shell, stroke: K.shellLine, width: W.hair });
  const tb = L.text(b, 0, 0, 'BIS monitor delay', { anchor: 'middle', valign: 'middle', size: 5.4, color: K.ink });
  tb.setAttribute('transform', `translate(${BARX + 7} 94) rotate(-90)`);
  const tb2 = L.text(b, 0, 0, '21.1 s, both models', { anchor: 'middle', valign: 'middle', size: 4.6, color: K.mid });
  tb2.setAttribute('transform', `translate(${BARX + 15.5} 94) rotate(-90)`);
  L.arrow(b, [BARX - 6, 44], [BARX - 1, 44], { head: 2.6, width: W.normal, stroke: K.pk });
  L.arrow(b, [BARX - 6, 138], [BARX - 1, 138], { head: 2.6, width: W.normal, stroke: K.ni });

  // ================= the barrier =================
  const gy0 = L.mm(34), gy1 = L.mm(46);
  L.line(root, [BX, TOP + 4], [BX, gy0], { stroke: K.ink, width: 1.1 });
  L.line(root, [BX, gy1], [BX, BOT - 4], { stroke: K.ink, width: 1.1 });
  // what passes: the two observable signals
  L.text(root, BX + 1.5, gy0 + 3, '*C*_{1}(*t*)', { anchor: 'start', valign: 'middle', size: 5.2, color: K.body });
  L.text(root, BX + 1.5, gy1 - 3, 'BIS(*t*)', { anchor: 'start', valign: 'middle', size: 5.2, color: K.body });
  L.arrow(root, [BX - 8, gy0 + 3], [BX + 0.5, gy0 + 3], { head: 2.6, width: W.normal, stroke: K.body });
  L.arrow(root, [BX - 8, gy1 - 3], [BX + 0.5, gy1 - 3], { head: 2.6, width: W.normal, stroke: K.body });
  // what is stopped
  for (const [yy, s] of [[L.mm(55), 'true *C*_{e}'], [L.mm(62), 'which hypothesis']]) {
    L.line(root, [BX - 16, yy], [BX - 2.5, yy], { stroke: K.ni, width: W.thin });
    L.circle(root, BX - 2.5, yy, 1.5, { fill: 'none', stroke: K.ni, width: W.thin });
    L.line(root, [BX - 3.6, yy - 1.1], [BX - 1.4, yy + 1.1], { stroke: K.ni, width: W.thin });
    L.text(root, BX - 18, yy, s, { anchor: 'end', valign: 'middle', size: 4.8, color: K.ni });
  }
  L.text(root, BX - 18, L.mm(68), 'never seen by the fit', { anchor: 'end', valign: 'middle', size: 4.8, weight: 'bold', color: K.ni });

  // ================= panel c =================
  L.text(cc, 54, 4, 'Simulated data', { anchor: 'middle', valign: 'top', size: 5.4, weight: 'bold', color: K.ink });
  P.traces(cc, 12, 20, 86, 38, data.series, data.series.bis_pk, data.series.bis_ni);
  L.arrow(cc, [54, 70], [54, 86], { head: 2.8, width: W.normal, stroke: K.ink });

  L.frame(cc, 6, 86, 96, 72, { title: 'Passive PD model (fitted)', dash: '2 1.5', stroke: K.mid, titleSize: 5.4 });
  L.text(cc, 54, 94, 'd*C*_{e}/d*t* = *k*_{e0}(*C*_{1} − *C*_{e})', { anchor: 'middle', valign: 'top', size: 5, color: K.body });
  L.text(cc, 54, 104, 'BIS = Hill(*C*_{e}; *C*_{e50}, γ)', { anchor: 'middle', valign: 'top', size: 5, color: K.body });
  L.line(cc, [18, 118], [90, 118], { stroke: K.faint, width: W.hair });
  L.text(cc, 54, 122, 'Nelder–Mead', { anchor: 'middle', valign: 'top', size: 5, color: K.ink });
  L.text(cc, 54, 132, 'min RMSE(BIS)', { anchor: 'middle', valign: 'top', size: 5, color: K.ink });
  L.text(cc, 54, 144, 'free: *k*_{e0}, *C*_{e50}, γ', { anchor: 'middle', valign: 'top', size: 5, color: K.ink });
  L.arrow(cc, [54, 158], [54, 170], { head: 2.8, width: W.normal, stroke: K.ink });
  L.text(cc, 54, 172, 'estimate  *k̂*_{e0}', { anchor: 'middle', valign: 'top', size: 6, weight: 'bold', color: K.ink });

  // ================= panel d =================
  L.text(dd, 4, 10, 'Estimation bias', { anchor: 'start', valign: 'top', size: 5.4, weight: 'bold', color: K.ink });
  L.text(dd, 4, 19, 'fitted against known truth', { anchor: 'start', valign: 'top', size: 4.6, color: K.mid });
  L.text(dd, 37, 32, '*k̂*_{e0} / *k*_{e0}^{true}', { anchor: 'middle', valign: 'top', size: 6, color: K.ink });
  P.gauge(dd, 7, 52, 60, { nullLabel: '1' });
  L.text(dd, 37, 62, '1 = unbiased', { anchor: 'middle', valign: 'top', size: 4.8, color: K.mid });

  L.line(dd, [4, 86], [70, 86], { stroke: K.light, width: W.hair });

  L.text(dd, 4, 100, 'Protocol dependence', { anchor: 'start', valign: 'top', size: 5.4, weight: 'bold', color: K.ink });
  L.text(dd, 4, 109, 'fitted against fitted', { anchor: 'start', valign: 'top', size: 4.6, color: K.mid });
  L.text(dd, 37, 122, '*k̂*_{e0,ramp} / *k̂*_{e0,bolus}', { anchor: 'middle', valign: 'top', size: 6, color: K.ink });
  P.gauge(dd, 7, 146, 60, { nullLabel: '1' });
  L.text(dd, 37, 156, '1 = protocol-independent', { anchor: 'middle', valign: 'top', size: 4.8, color: K.mid });
  L.text(dd, 37, 168, 'needs no true value', { anchor: 'middle', valign: 'top', size: 4.8, weight: 'bold', color: K.body });

  // ================= footer =================
  const fy = L.mm(88);
  L.text(root, L.mm(4), fy + 3, '1', { anchor: 'start', valign: 'middle', size: 6.2, weight: 'bold', color: K.mid });
  L.text(root, L.mm(9), fy + 3, 'Does ignoring neural bistability bias conventional pharmacodynamic parameter estimates?', { anchor: 'start', valign: 'middle', size: 6.4, color: K.ink });
  L.text(root, L.mm(4), fy + 14, '2', { anchor: 'start', valign: 'middle', size: 6.2, weight: 'bold', color: K.mid });
  L.text(root, L.mm(9), fy + 14, 'Can changing the administration protocol help detect this bias?', { anchor: 'start', valign: 'middle', size: 6.4, color: K.ink });

  for (const [f, t] of [['pump.tip', 'blood.top'], ['blood.bottom', 'effect.top'], ['blood.right', 'fat.left'], ['blood.left', 'lean.right']]) {
    F.relate(f, t, 'flow'); F.drew(f, t, 'flow');
  }
}
