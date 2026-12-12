// Draft A — concept 1: four columns, fork and rejoin. The truth/analysis split is one more
// step in the chain rather than a division of the page.
import * as D from '../engine/bio.js';
import * as P from './parts.js';

export const figure = { width: 183, height: 100, name: 'fig1_design_a', format: 'journal', illustrate: true };

const K = P.K, W = P.W;
const UP = (s) => s.toUpperCase();

export default async function draw(F, L) {
  const data = await (await fetch('/figure/data/fig1_data.json')).json();

  const a = F.panel('a', { x: 1.5, y: 5, w: 44, h: 77, labelFormat: UP });
  const b = F.panel('b', { x: 46.5, y: 5, w: 65, h: 77, labelFormat: UP });
  const cc = F.panel('c', { x: 112.5, y: 5, w: 40, h: 77, labelFormat: UP });
  const dd = F.panel('d', { x: 153, y: 5, w: 28.5, h: 77, labelFormat: UP });

  // ================= panel a : administration and shared pharmacokinetics =================
  D.syringe(a, [40, 24], 180, 34, { level: 0.62, color: K.drug, stroke: K.body, F, name: 'pump' });
  L.text(a, 20, 36, 'Infusion pump', { anchor: 'middle', valign: 'top', size: 5, color: K.body });

  P.protocolInset(a, 58, 10, 54, 20, data.ramp, { title: 'Ramp', sub: '0.1–0.9 µg/mL/min', tmax: 50 });
  P.protocolInset(a, 58, 48, 54, 20, data.bolus, { title: 'Bolus', sub: '200 mg / 30 s', tmax: 50 });
  L.text(a, 55, 20, '*C*_{e}', { anchor: 'end', valign: 'middle', size: 4.8, color: K.mid });
  L.text(a, 55, 58, '*C*_{e}', { anchor: 'end', valign: 'middle', size: 4.8, color: K.mid });
  L.arrow(a, [42, 24], [54, 24], { head: 2.6, width: W.thin, stroke: K.body });
  L.arrow(a, [42, 24], [52, 58], { head: 2.6, width: W.thin, stroke: K.body, bend: 0.18 });

  L.bracket(a, [58, 78], [112, 78], { side: 'bottom', depth: 3, stroke: K.mid, width: W.thin });
  L.arrow(a, [85, 83], [85, 94], { head: 2.8, width: W.normal, stroke: K.ink });

  // shared PK shell
  L.rect(a, 2, 94, 120, 112, { r: 2.5, fill: K.shell, stroke: K.shellLine, width: W.hair });
  L.text(a, 62, 98, 'Three-compartment pharmacokinetics', { anchor: 'middle', valign: 'top', size: 5.4, weight: 'bold', color: K.ink });

  L.box(a, 6, 112, 30, 17, 'Lean tissue', { fill: '#FFFFFF', stroke: K.mid, size: 5, color: K.body, F, name: 'lean' });
  L.box(a, 47, 112, 30, 17, 'Blood', { fill: '#FFFFFF', stroke: K.ink, width: W.normal, size: 5.4, color: K.ink, F, name: 'blood' });
  L.box(a, 88, 112, 30, 17, 'Fat', { fill: '#FFFFFF', stroke: K.mid, size: 5, color: K.body, F, name: 'fat' });
  L.text(a, 21, 131, '*V*_{2} 25.5 L', { anchor: 'middle', valign: 'top', size: 4.5, color: K.mid });
  L.text(a, 62, 131, '*V*_{1} 6.28 L', { anchor: 'middle', valign: 'top', size: 4.5, color: K.mid });
  L.text(a, 103, 131, '*V*_{3} 273 L', { anchor: 'middle', valign: 'top', size: 4.5, color: K.mid });

  L.arrow(a, [45, 118], [38, 118], { both: true, head: 2.4, width: W.thin, stroke: K.body });
  L.arrow(a, [79, 118], [86, 118], { both: true, head: 2.4, width: W.thin, stroke: K.body });

  // clearance leaves blood only
  L.arrow(a, [52, 129], [40, 146], { head: 2.6, width: W.thin, stroke: K.body });
  L.text(a, 37, 148, 'Clearance', { anchor: 'middle', valign: 'top', size: 4.8, color: K.body });
  L.text(a, 37, 155, '1.79 L/min', { anchor: 'middle', valign: 'top', size: 4.5, color: K.mid });

  // one-way link to the effect site
  L.arrow(a, [72, 129], [72, 164], { head: 2.8, width: W.normal, stroke: K.ink });
  L.text(a, 76, 139, '*k*_{e0} = 0.146 min^{−1}', { anchor: 'start', valign: 'middle', size: 5, color: K.ink });
  L.text(a, 76, 147, 'true value', { anchor: 'start', valign: 'middle', size: 4.5, color: K.mid });
  L.box(a, 57, 164, 30, 17, 'Effect site', { fill: '#FFFFFF', stroke: K.ink, width: W.normal, size: 5.2, color: K.ink, F, name: 'effect' });
  L.text(a, 72, 183, 'brain, *C*_{e}', { anchor: 'middle', valign: 'top', size: 4.8, color: K.mid });
  L.text(a, 62, 193, 'd*C*_{e}/d*t* = *k*_{e0}(*C*_{1} − *C*_{e})', { anchor: 'middle', valign: 'top', size: 5.2, color: K.ink });

  L.line(a, [8, 211], [116, 211], { stroke: K.light, width: W.hair });
  L.text(a, 62, 214, 'Identical under both hypotheses', { anchor: 'middle', valign: 'top', size: 5.2, weight: 'bold', color: K.body });

  // ================= panel b : the two cortical models =================
  const BW = 184, BARX = 158;
  // upper branch, blue
  L.rect(b, 2, 6, BARX - 8, 80, { r: 2.5, fill: '#FFFFFF', stroke: K.pkMid, width: W.hair });
  L.text(b, 8, 10, '{' + K.pk + '|**H**_{**PK**}  **Passive**}', { anchor: 'start', valign: 'top', size: 5.8 });
  const fp = P.passivePlot(b, 28, 26, 66, 44, data.hpk_curve, { xlabel: '*C*_{e}  (µg/mL)' });
  L.text(b, fp.X(1.1), fp.Y(80) - 2, 'induction', { anchor: 'middle', valign: 'bottom', size: 4.5, color: K.pk });
  L.text(b, fp.X(4.6), fp.Y(26) + 2, 'recovery', { anchor: 'middle', valign: 'top', size: 4.5, color: K.pkMid });
  L.text(b, 104, 30, 'One curve: induction\nand recovery coincide.', { anchor: 'start', valign: 'top', size: 5, color: K.ink, lineGap: 1.4 });
  L.text(b, 104, 52, 'Response depends on\ncurrent effect-site\nconcentration.', { anchor: 'start', valign: 'top', size: 5, color: K.pk, lineGap: 1.4 });

  // lower branch, red
  L.rect(b, 2, 94, BARX - 8, 92, { r: 2.5, fill: '#FFFFFF', stroke: K.niMid, width: W.hair });
  L.text(b, 8, 98, '{' + K.ni + '|**H**_{**NI**}  **Bistable**}', { anchor: 'start', valign: 'top', size: 5.8 });
  const bp = P.bistablePlot(b, 28, 114, 66, 44, data.hni_loop, { xlabel: '*C*_{e}  (µg/mL)' });
  // the hysteresis width at BIS 50
  const f2 = bp.f, yl = f2.Y(50);
  L.arrow(b, [f2.X(1.62), yl], [f2.X(4.14), yl], { both: true, head: 2.2, width: W.thin, stroke: K.ni });
  L.text(b, f2.X(2.9), yl - 2.4, 'Δ*C*_{e}', { anchor: 'middle', valign: 'bottom', size: 5, color: K.ni, halo: true });
  L.text(b, f2.X(1.3), f2.Y(78), 'recovery', { anchor: 'middle', valign: 'middle', size: 4.5, color: K.ni, halo: true });
  L.text(b, f2.X(4.9), f2.Y(70), 'induction', { anchor: 'middle', valign: 'middle', size: 4.5, color: K.ni, halo: true });

  L.text(b, 104, 100, 'Two branches: the cortex\nkeeps its previous state.', { anchor: 'start', valign: 'top', size: 5, color: K.ink, lineGap: 1.4 });
  P.wells(b, 104, 122, 46, 22, data.wells);
  L.text(b, 104, 152, 'Response depends on\nconcentration and\nprevious cortical state.', { anchor: 'start', valign: 'top', size: 5, color: K.ni, lineGap: 1.4 });
  L.text(b, 8, 176, 'Δ*C*_{e} = 0 recovers **H**_{**PK**}', { anchor: 'start', valign: 'top', size: 4.8, color: K.mid });

  // the shared measurement step: one vertical bar both branches pass through
  L.rect(b, BARX, 6, 22, 180, { r: 2.5, fill: K.shell, stroke: K.shellLine, width: W.hair });
  const tb = L.text(b, 0, 0, 'BIS monitor delay', { anchor: 'middle', valign: 'middle', size: 5.4, color: K.ink });
  tb.setAttribute('transform', `translate(${BARX + 8} 96) rotate(-90)`);
  const tb2 = L.text(b, 0, 0, '21.1 s, both models', { anchor: 'middle', valign: 'middle', size: 4.6, color: K.mid });
  tb2.setAttribute('transform', `translate(${BARX + 17} 96) rotate(-90)`);
  L.arrow(b, [BARX - 6, 46], [BARX - 1, 46], { head: 2.6, width: W.normal, stroke: K.pk });
  L.arrow(b, [BARX - 6, 140], [BARX - 1, 140], { head: 2.6, width: W.normal, stroke: K.ni });

  // ================= panel c : the fitted model =================
  L.text(cc, 56, 6, 'Simulated data', { anchor: 'middle', valign: 'top', size: 5.6, weight: 'bold', color: K.ink });
  P.traces(cc, 12, 22, 90, 42, data.series, data.series.bis_pk, data.series.bis_ni);

  L.text(cc, 10, 80, 'Not supplied to the fit', { anchor: 'start', valign: 'top', size: 4.8, color: K.mid });
  ['true *C*_{e}', 'which hypothesis'].forEach((s, i) => {
    const yy = 89 + i * 8.5;
    L.text(cc, 16, yy, s, { anchor: 'start', valign: 'top', size: 4.8, color: K.mid });
    L.line(cc, [14, yy + 2.8], [62, yy + 2.8], { stroke: K.ni, width: W.thin });
  });
  L.arrow(cc, [90, 68], [90, 112], { head: 2.8, width: W.normal, stroke: K.ink });

  L.frame(cc, 8, 112, 96, 66, { title: 'Passive PD model (fitted)', dash: '2 1.5', stroke: K.mid, titleSize: 5.4 });
  L.text(cc, 56, 120, 'd*C*_{e}/d*t* = *k*_{e0}(*C*_{1} − *C*_{e})', { anchor: 'middle', valign: 'top', size: 5, color: K.body });
  L.text(cc, 56, 130, 'BIS = Hill(*C*_{e}; *C*_{e50}, γ)', { anchor: 'middle', valign: 'top', size: 5, color: K.body });
  L.line(cc, [20, 144], [92, 144], { stroke: K.faint, width: W.hair });
  L.text(cc, 56, 148, 'Nelder–Mead, min RMSE(BIS)', { anchor: 'middle', valign: 'top', size: 5, color: K.ink });
  L.text(cc, 56, 160, 'free: *k*_{e0}, *C*_{e50}, γ', { anchor: 'middle', valign: 'top', size: 5, color: K.ink });
  L.arrow(cc, [56, 178], [56, 190], { head: 2.8, width: W.normal, stroke: K.ink });
  L.text(cc, 56, 192, 'estimate  *k̂*_{e0}', { anchor: 'middle', valign: 'top', size: 6, weight: 'bold', color: K.ink });

  // ================= panel d : the two evaluations =================
  L.text(dd, 6, 14, 'Estimation bias', { anchor: 'start', valign: 'top', size: 5.4, weight: 'bold', color: K.ink });
  L.text(dd, 6, 24, 'fitted against known truth', { anchor: 'start', valign: 'top', size: 4.6, color: K.mid });
  L.text(dd, 38, 40, '*k̂*_{e0} / *k*_{e0}^{true}', { anchor: 'middle', valign: 'top', size: 6, color: K.ink });
  P.gauge(dd, 8, 62, 60, { nullLabel: '1' });
  L.text(dd, 38, 72, '1 = unbiased', { anchor: 'middle', valign: 'top', size: 4.8, color: K.mid });

  L.line(dd, [6, 96], [70, 96], { stroke: K.light, width: W.hair });

  L.text(dd, 6, 112, 'Protocol dependence', { anchor: 'start', valign: 'top', size: 5.4, weight: 'bold', color: K.ink });
  L.text(dd, 6, 122, 'fitted against fitted', { anchor: 'start', valign: 'top', size: 4.6, color: K.mid });
  L.text(dd, 38, 138, '*k̂*_{e0,ramp} / *k̂*_{e0,bolus}', { anchor: 'middle', valign: 'top', size: 6, color: K.ink });
  P.gauge(dd, 8, 160, 60, { nullLabel: '1' });
  L.text(dd, 38, 170, '1 = protocol-independent', { anchor: 'middle', valign: 'top', size: 4.8, color: K.mid });
  L.text(dd, 38, 180, 'needs no true value', { anchor: 'middle', valign: 'top', size: 4.8, weight: 'bold', color: K.body });

  // ================= footer : the two questions =================
  const root = F.root;
  const fy = L.mm(86);
  L.line(root, [L.mm(2), fy], [L.mm(181), fy], { stroke: K.light, width: W.thin });
  L.text(root, L.mm(4), fy + 8, '1', { anchor: 'start', valign: 'middle', size: 6.2, weight: 'bold', color: K.mid });
  L.text(root, L.mm(9), fy + 8, 'Does ignoring neural bistability bias conventional pharmacodynamic parameter estimates?', { anchor: 'start', valign: 'middle', size: 6.4, color: K.ink });
  L.text(root, L.mm(4), fy + 19, '2', { anchor: 'start', valign: 'middle', size: 6.2, weight: 'bold', color: K.mid });
  L.text(root, L.mm(9), fy + 19, 'Can changing the administration protocol help detect this bias?', { anchor: 'start', valign: 'middle', size: 6.4, color: K.ink });

  // ---- declared relations (drawn as custom art) ----
  for (const [f, t] of [['pump.tip', 'blood.top'], ['blood.bottom', 'effect.top'], ['blood.right', 'fat.left'], ['blood.left', 'lean.right']]) {
    F.relate(f, t, 'flow'); F.drew(f, t, 'flow');
  }
}
