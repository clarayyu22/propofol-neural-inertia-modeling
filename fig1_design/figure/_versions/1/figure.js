// Figure 1 — Study design and computational workflow.
// Two worlds divided: the left region is what the simulation knows, the right region is what the
// investigator may use. A barrier separates them, with a gate only the observable signals cross.
import * as D from '../engine/bio.js';
import * as P from './parts.js';

export const figure = { width: 183, height: 119, name: 'fig1_design', format: 'journal', illustrate: true };

const K = P.K, W = P.W;
const UP = (s) => s.toUpperCase();

export default async function draw(F, L) {
  const data = await (await fetch('/figure/data/fig1_data.json')).json();
  const root = F.root;
  const mm = L.mm;

  // ---- the two worlds ---------------------------------------------------------------------
  const BX = mm(108);
  const TOP = mm(3.5), BOT = mm(103);
  const GY0 = mm(36), GY1 = mm(50);

  L.path(root, `M${mm(104)},${TOP} L${mm(2)},${TOP} L${mm(2)},${BOT} L${mm(104)},${BOT}`,
    { fill: '#FAFBFC', stroke: '#DDE2E6', width: W.hair });
  L.rect(root, mm(104), TOP, mm(4), BOT - TOP, { fill: '#FAFBFC', stroke: 'none' });
  L.rect(root, mm(112.5), TOP, mm(68.5), BOT - TOP, { r: 3, fill: '#FFFFFF', stroke: '#DDE2E6', width: W.hair });

  L.line(root, [BX, TOP], [BX, GY0], { stroke: K.ink, width: 1.4, cap: 'butt' });
  L.line(root, [BX, GY1], [BX, BOT], { stroke: K.ink, width: 1.4, cap: 'butt' });

  L.text(root, mm(5), TOP + 9, 'Simulation: data-generating model', { anchor: 'start', valign: 'middle', size: 7.6, weight: 'bold', color: K.ink });
  L.text(root, mm(115), TOP + 9, 'Analysis: fitted model', { anchor: 'start', valign: 'middle', size: 7.6, weight: 'bold', color: K.ink });

  const a = F.panel('a', { x: 3, y: 14, w: 35, h: 78, labelFormat: UP });
  const b = F.panel('b', { x: 38.5, y: 14, w: 66, h: 78, labelFormat: UP });
  const cc = F.panel('c', { x: 114, y: 14, w: 38, h: 78, labelFormat: UP });
  const dd = F.panel('d', { x: 153, y: 14, w: 27, h: 78, labelFormat: UP });

  // ======================= a : administration and shared pharmacokinetics =======================
  D.syringe(a, [32, 22], 180, 30, { level: 0.62, color: K.drug, stroke: K.body, F, name: 'pump' });
  L.text(a, 16, 33, 'Infusion pump', { anchor: 'middle', valign: 'top', size: 5.6, color: K.body });
  P.protocolInset(a, 50, 10, 44, 18, data.ramp, { title: 'Ramp', sub: '0.1–0.9 µg/mL/min', tmax: 50 });
  P.protocolInset(a, 50, 46, 44, 18, data.bolus, { title: 'Bolus', sub: '200 mg / 30 s', tmax: 50 });
  L.arrow(a, [34, 20], [46, 18], { head: 2.5, width: W.thin, stroke: K.body });
  L.arrow(a, [34, 25], [46, 54], { head: 2.5, width: W.thin, stroke: K.body, bend: 0.14 });
  L.bracket(a, [50, 72], [94, 72], { side: 'bottom', depth: 3, stroke: K.mid, width: W.thin });
  L.arrow(a, [72, 77], [72, 88], { head: 2.9, width: W.normal, stroke: K.ink });

  L.rect(a, 0, 88, 99, 112, { r: 2.5, fill: '#FFFFFF', stroke: K.shellLine, width: W.hair });
  L.text(a, 49, 92, 'Three-compartment PK', { anchor: 'middle', valign: 'top', size: 6, weight: 'bold', color: K.ink });
  L.box(a, 2, 106, 26, 21, 'Lean\n25.5 L', { fill: K.shell, stroke: K.mid, size: 5.6, color: K.body, F, name: 'lean' });
  L.box(a, 37, 106, 26, 21, 'Blood\n6.28 L', { fill: '#FFFFFF', stroke: K.ink, width: W.normal, size: 5.8, color: K.ink, F, name: 'blood' });
  L.box(a, 72, 106, 26, 21, 'Fat\n273 L', { fill: K.shell, stroke: K.mid, size: 5.6, color: K.body, F, name: 'fat' });
  L.arrow(a, [35.5, 116.5], [29.5, 116.5], { both: true, head: 2.4, width: W.thin, stroke: K.body });
  L.arrow(a, [64.5, 116.5], [70.5, 116.5], { both: true, head: 2.4, width: W.thin, stroke: K.body });
  L.arrow(a, [42, 127], [32, 143], { head: 2.6, width: W.thin, stroke: K.body });
  L.text(a, 27, 145, 'Clearance', { anchor: 'middle', valign: 'top', size: 5.4, color: K.body });
  L.text(a, 27, 153, '1.79 L/min', { anchor: 'middle', valign: 'top', size: 5.2, color: K.mid });

  L.arrow(a, [57, 127], [57, 162], { head: 2.9, width: W.normal, stroke: K.ink });
  L.text(a, 61, 140, 'true *k*_{e0}', { anchor: 'start', valign: 'middle', size: 5.6, color: K.ink });
  L.text(a, 61, 149, '0.146 min^{−1}', { anchor: 'start', valign: 'middle', size: 5.6, color: K.ink });
  L.box(a, 43, 162, 28, 18, 'Effect site', { fill: '#FFFFFF', stroke: K.ink, width: W.normal, size: 5.6, color: K.ink, F, name: 'effect' });
  L.text(a, 57, 182, 'brain, *C*_{e}', { anchor: 'middle', valign: 'top', size: 5.4, color: K.mid });
  L.text(a, 49, 190, 'd*C*_{e}/d*t* = *k*_{e0}(*C*_{1} − *C*_{e})', { anchor: 'middle', valign: 'top', size: 5.8, color: K.ink });
  L.text(a, 49, 203, 'Identical under both hypotheses', { anchor: 'middle', valign: 'top', size: 5.8, weight: 'bold', color: K.body });

  // ======================= b : the two cortical models =======================
  const BARX = 162;
  // ---- passive branch
  L.rect(b, 8, 2, 150, 104, { r: 2.5, fill: '#FFFFFF', stroke: K.pkMid, width: W.hair });
  L.text(b, 14, 6, '{' + K.pk + '|**H**_{**PK**}  **Passive**}', { anchor: 'start', valign: 'top', size: 6.6 });
  L.text(b, 76, 8, 'Single-valued in *C*_{e}', { anchor: 'start', valign: 'top', size: 5.8, weight: 'bold', color: K.ink });
  const fp = P.passivePlot(b, 32, 26, 68, 50, data.hpk_curve, { xlabel: 'effect site *C*_{e}', xlabelGap: 12 });
  L.text(b, fp.X(1.2), fp.Y(78) - 2, 'induction', { anchor: 'middle', valign: 'bottom', size: 5, color: K.pk, halo: true });
  L.text(b, fp.X(4.9), fp.Y(22) + 2, 'recovery', { anchor: 'middle', valign: 'top', size: 5, color: K.pkMid, halo: true });
  P.plasmaPlot(b, 122, 30, 32, 42, data.plasma_loop, { xlabelGap: 11 });
  L.text(b, 138, 24, 'a loop appears', { anchor: 'middle', valign: 'bottom', size: 5, color: K.mid });
  L.text(b, 12, 90, 'Response depends on current effect-site concentration.', { anchor: 'start', valign: 'top', size: 5.6, color: K.pk });

  // ---- bistable branch
  L.rect(b, 8, 112, 150, 106, { r: 2.5, fill: '#FFFFFF', stroke: K.niMid, width: W.hair });
  L.text(b, 14, 116, '{' + K.ni + '|**H**_{**NI**}  **Bistable**}', { anchor: 'start', valign: 'top', size: 6.6 });
  L.text(b, 76, 118, 'Two branches in *C*_{e}', { anchor: 'start', valign: 'top', size: 5.8, weight: 'bold', color: K.ink });
  const bp = P.bistablePlot(b, 32, 134, 68, 48, data.hni_loop, { xlabel: 'effect site *C*_{e}', xlabelGap: 12 });
  const f2 = bp.f, yl = f2.Y(50);
  L.arrow(b, [f2.X(1.62), yl], [f2.X(4.14), yl], { both: true, head: 2.3, width: W.thin, stroke: K.ni });
  L.text(b, f2.X(2.88), yl - 2.6, 'Δ*C*_{e}', { anchor: 'middle', valign: 'bottom', size: 5.6, color: K.ni, halo: true });
  L.text(b, f2.X(1.3), f2.Y(80), 'recovery', { anchor: 'middle', valign: 'middle', size: 5, color: K.ni, halo: true });
  L.text(b, f2.X(4.9), f2.Y(70), 'induction', { anchor: 'middle', valign: 'middle', size: 5, color: K.ni, halo: true });
  L.text(b, 136, 132, 'increasing drug ⟶', { anchor: 'middle', valign: 'bottom', size: 5, color: K.mid });
  P.wells(b, 112, 136, 48, 28, data.wells, { labels: false });
  L.text(b, 136, 172, 'awake well vanishes', { anchor: 'middle', valign: 'top', size: 5, color: K.mid });
  L.text(b, 12, 198, 'Response depends on concentration\nand previous cortical state.', { anchor: 'start', valign: 'top', size: 5.6, color: K.ni, lineGap: 1.5 });
  L.text(b, 112, 200, 'Δ*C*_{e} = 0 → **H**_{**PK**}', { anchor: 'start', valign: 'top', size: 5.6, color: K.ni });

  // ---- the shared measurement step
  L.rect(b, BARX, 2, 22, 216, { r: 2.5, fill: K.shell, stroke: K.shellLine, width: W.hair });
  const tb = L.text(b, 0, 0, 'BIS monitor delay', { anchor: 'middle', valign: 'middle', size: 6, color: K.ink });
  tb.setAttribute('transform', `translate(${BARX + 8} 110) rotate(-90)`);
  const tb2 = L.text(b, 0, 0, '21.1 s, both models', { anchor: 'middle', valign: 'middle', size: 5.2, color: K.mid });
  tb2.setAttribute('transform', `translate(${BARX + 17} 110) rotate(-90)`);
  L.arrow(b, [158, 54], [BARX - 1, 54], { head: 2.7, width: W.normal, stroke: K.pk });
  L.arrow(b, [158, 160], [BARX - 1, 160], { head: 2.7, width: W.normal, stroke: K.ni });

  // ======================= what crosses the barrier =======================
  for (const [yy, s] of [[GY0 + 5, '*C*_{1}(*t*)'], [GY1 - 5, 'BIS(*t*)']]) {
    L.arrow(root, [mm(104.6), yy], [BX + 5, yy], { head: 3, width: W.normal, stroke: K.ink });
    L.text(root, BX + 7, yy, s, { anchor: 'start', valign: 'middle', size: 6, color: K.ink });
  }
  for (const [yy, s] of [[mm(95.5), 'true *C*_{e}'], [mm(100), 'which hypothesis']]) {
    L.line(root, [mm(78), yy], [BX - 5, yy], { stroke: K.ni, width: W.thin });
    L.circle(root, BX - 2.9, yy, 2.1, { fill: '#FFFFFF', stroke: K.ni, width: W.thin });
    L.line(root, [BX - 4.4, yy - 1.5], [BX - 1.4, yy + 1.5], { stroke: K.ni, width: W.thin });
    L.text(root, mm(76), yy, s, { anchor: 'end', valign: 'middle', size: 5.8, color: K.ni });
  }

  // ======================= c : the fitted model =======================
  L.text(cc, 54, 4, 'Simulated data', { anchor: 'middle', valign: 'top', size: 6.2, weight: 'bold', color: K.ink });
  P.traces(cc, 12, 26, 90, 52, data.series, data.series.bis_pk, data.series.bis_ni);
  L.arrow(cc, [54, 94], [54, 112], { head: 2.9, width: W.normal, stroke: K.ink });

  L.frame(cc, 4, 112, 100, 82, { dash: '2 1.5', stroke: K.mid });
  L.rect(cc, 14, 107, 80, 10, { fill: '#FFFFFF', stroke: 'none' });
  L.text(cc, 54, 112, 'Passive PD model (fitted)', { anchor: 'middle', valign: 'middle', size: 6, weight: 'bold', color: K.ink });
  L.text(cc, 54, 124, 'd*C*_{e}/d*t* = *k*_{e0}(*C*_{1} − *C*_{e})', { anchor: 'middle', valign: 'top', size: 5.8, color: K.body });
  L.text(cc, 54, 136, 'BIS = Hill(*C*_{e}; *C*_{e50}, γ)', { anchor: 'middle', valign: 'top', size: 5.8, color: K.body });
  L.line(cc, [16, 152], [92, 152], { stroke: K.faint, width: W.hair });
  L.text(cc, 54, 157, 'Nelder–Mead', { anchor: 'middle', valign: 'top', size: 5.8, color: K.ink });
  L.text(cc, 54, 168, 'min RMSE(BIS)', { anchor: 'middle', valign: 'top', size: 5.8, color: K.ink });
  L.text(cc, 54, 181, '*k*_{e0}    *C*_{e50}    γ', { anchor: 'middle', valign: 'top', size: 6.6, color: K.ink });
  L.arrow(cc, [54, 194], [54, 206], { head: 2.9, width: W.normal, stroke: K.ink });
  L.text(cc, 54, 208, 'estimate  *k̂*_{e0}', { anchor: 'middle', valign: 'top', size: 7, weight: 'bold', color: K.ink });

  // ======================= d : the two evaluations =======================
  L.text(dd, 2, 20, 'Estimation bias', { anchor: 'start', valign: 'top', size: 6.2, weight: 'bold', color: K.ink });
  L.text(dd, 38, 38, '*k̂*_{e0} / *k*_{e0}^{true}', { anchor: 'middle', valign: 'top', size: 6.6, color: K.ink });
  P.gauge(dd, 6, 70, 64, { nullLabel: '1' });
  L.text(dd, 38, 80, '1 = unbiased', { anchor: 'middle', valign: 'top', size: 5.6, color: K.mid });

  L.line(dd, [2, 110], [72, 110], { stroke: K.light, width: W.hair });

  L.text(dd, 2, 126, 'Protocol dependence', { anchor: 'start', valign: 'top', size: 6.2, weight: 'bold', color: K.ink });
  L.text(dd, 38, 144, '*k̂*_{e0,ramp} / *k̂*_{e0,bolus}', { anchor: 'middle', valign: 'top', size: 6.2, color: K.ink });
  P.gauge(dd, 6, 176, 64, { nullLabel: '1' });
  L.text(dd, 38, 186, '1 = protocol-independent', { anchor: 'middle', valign: 'top', size: 5.6, color: K.mid });
  L.text(dd, 38, 199, 'needs no true value', { anchor: 'middle', valign: 'top', size: 5.8, weight: 'bold', color: K.body });

  // ======================= footer : the two questions =======================
  const fy = mm(109);
  L.text(root, mm(4), fy, '1', { anchor: 'start', valign: 'middle', size: 7, weight: 'bold', color: K.mid });
  L.text(root, mm(9.5), fy, 'Does ignoring neural bistability bias conventional pharmacodynamic parameter estimates?', { anchor: 'start', valign: 'middle', size: 7.4, color: K.ink });
  L.text(root, mm(4), fy + 13, '2', { anchor: 'start', valign: 'middle', size: 7, weight: 'bold', color: K.mid });
  L.text(root, mm(9.5), fy + 13, 'Can changing the administration protocol help detect this bias?', { anchor: 'start', valign: 'middle', size: 7.4, color: K.ink });

  for (const [f, t] of [['pump.tip', 'blood.top'], ['blood.bottom', 'effect.top'], ['blood.right', 'fat.left'], ['blood.left', 'lean.right']]) {
    F.relate(f, t, 'flow'); F.drew(f, t, 'flow');
  }
}
