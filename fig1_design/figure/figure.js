// Figure 1 -- Study overview, compact horizontal flow.
// Five stages, left to right: the shared pharmacokinetics, the two competing cortical models,
// the simulated observables, the single passive model fitted to both, and the two metrics.
// The workflow splits at stage B and rejoins at stage C; everything shared is neutral grey.
import * as D from '../engine/bio.js';
import * as P from './parts.js';

export const figure = { width: 168, height: 57, name: 'fig1_design', format: 'journal', illustrate: true };

const K = P.K, W = P.W;
const UP = (s) => s.toUpperCase();

export default async function draw(F, L) {
  const data = await (await fetch('/figure/data/fig1_data.json')).json();
  const root = F.root;
  const mm = L.mm;

  const PY = 2, PH = 52;
  const a = F.panel('a', { x: 2.5, y: PY, w: 30, h: PH, labelFormat: UP });
  const b = F.panel('b', { x: 37.5, y: PY, w: 36, h: PH, labelFormat: UP });
  const cc = F.panel('c', { x: 78, y: PY, w: 28, h: PH, labelFormat: UP });
  const dd = F.panel('d', { x: 110.5, y: PY, w: 27, h: PH, labelFormat: UP });
  const ee = F.panel('e', { x: 141.5, y: PY, w: 25, h: PH, labelFormat: UP });

  const title = (p, s) => L.text(p, 10, 0, s, { anchor: 'start', valign: 'top', size: 6.6, weight: 'bold', color: K.ink });

  // ================================= a : shared pharmacokinetics =================================
  title(a, 'Shared pharmacokinetics');
  D.syringe(a, [42, 38], -90, 24, { level: 0.6, color: K.drug, stroke: K.body, F, name: 'pump' });
  L.text(a, 49, 22, 'ramp or\nbolus', { anchor: 'start', valign: 'middle', size: 5.2, color: K.mid, lineGap: 1.2 });
  L.arrow(a, [42, 40], [42, 49], { head: 2.6, width: W.normal, stroke: K.ink });

  L.box(a, 0, 49, 21, 15, 'Lean', { fill: K.shell, stroke: K.mid, size: 5.6, color: K.body, F, name: 'lean' });
  L.box(a, 30, 49, 25, 15, 'Blood', { fill: '#FFFFFF', stroke: K.ink, width: W.normal, size: 5.8, color: K.ink, F, name: 'blood' });
  L.box(a, 64, 49, 21, 15, 'Fat', { fill: K.shell, stroke: K.mid, size: 5.6, color: K.body, F, name: 'fat' });
  L.arrow(a, [29, 56.5], [22, 56.5], { both: true, head: 2.2, width: W.thin, stroke: K.body });
  L.arrow(a, [56, 56.5], [63, 56.5], { both: true, head: 2.2, width: W.thin, stroke: K.body });
  L.arrow(a, [36, 64], [25, 76], { head: 2.4, width: W.thin, stroke: K.body });
  L.text(a, 19, 78, 'clearance', { anchor: 'middle', valign: 'top', size: 5.2, color: K.mid });

  L.arrow(a, [49, 64], [49, 88], { head: 2.6, width: W.normal, stroke: K.purple, dash: '2.2 1.6' });
  L.text(a, 53, 74, '*k*_{e0}', { anchor: 'start', valign: 'middle', size: 6, color: K.purple });
  L.box(a, 20, 88, 48, 14, 'Effect site  *C*_{e}', { fill: '#FFFFFF', stroke: K.purple, width: W.normal, size: 5.8, color: K.purple, F, name: 'effect' });
  L.text(a, 42, 110, 'Same pharmacokinetics and the\nsame true *k*_{e0} in both models', { anchor: 'middle', valign: 'top', size: 5.6, color: K.body, lineGap: 1.6 });

  // ================================= b : the two cortical models =================================
  title(b, 'Cortical response model');
  L.text(b, 0, 15, '{' + K.pk + '|**H**_{**PK**}  **Passive**}', { anchor: 'start', valign: 'top', size: 6.2 });
  L.text(b, 42, 16, 'one curve in *C*_{e}', { anchor: 'start', valign: 'top', size: 5.4, color: K.body });
  const fp = P.passivePlot(b, 24, 27, 63, 38, data.hpk_curve, { xlabel: 'effect site *C*_{e}', xlabelGap: 10, ylabelGap: 8, ce50Label: false });
  L.text(b, fp.X(1.25), fp.Y(80) - 1.5, 'induction', { anchor: 'middle', valign: 'bottom', size: 5.2, color: K.pk, halo: true });
  L.text(b, fp.X(5.0), fp.Y(20) + 1.5, 'recovery', { anchor: 'middle', valign: 'top', size: 5.2, color: K.pkMid, halo: true });

  L.text(b, 0, 82, '{' + K.ni + '|**H**_{**NI**}  **Bistable**}', { anchor: 'start', valign: 'top', size: 6.2 });
  L.text(b, 42, 83, 'two branches in *C*_{e}', { anchor: 'start', valign: 'top', size: 5.4, color: K.body });
  const bp = P.bistablePlot(b, 24, 94, 63, 38, data.hni_loop, { xlabel: 'effect site *C*_{e}', xlabelGap: 10, ylabelGap: 8 });
  const f2 = bp.f, yl = f2.Y(50);
  L.arrow(b, [f2.X(1.62), yl], [f2.X(4.14), yl], { both: true, head: 2.1, width: W.thin, stroke: K.ni });
  L.text(b, f2.X(2.88), yl - 2.2, 'Δ*C*_{e}', { anchor: 'middle', valign: 'bottom', size: 5.4, color: K.ni, halo: true });
  L.text(b, f2.X(1.35), f2.Y(82), 'recovery', { anchor: 'middle', valign: 'middle', size: 5.2, color: K.ni, halo: true });
  L.text(b, f2.X(5.0), f2.Y(68), 'induction', { anchor: 'middle', valign: 'middle', size: 5.2, color: K.ni, halo: true });
  L.text(b, 51, 147, 'both then pass through the same BIS monitor delay', { anchor: 'middle', valign: 'top', size: 5.2, color: K.mid });

  // ================================= c : the simulated observables ===============================
  title(cc, 'Simulated data');
  P.traces(cc, 14, 24, 64, 54, data.series, data.series.bis_pk, data.series.bis_ni);
  L.text(cc, 80, 60, '{' + K.pk + '|**H**_{**PK**}}', { anchor: 'end', valign: 'bottom', size: 5.4, halo: true });
  L.text(cc, 80, 72, '{' + K.ni + '|**H**_{**NI**}}', { anchor: 'end', valign: 'top', size: 5.4, halo: true });
  L.text(cc, 40, 96, 'Only these two signals\nenter the analysis', { anchor: 'middle', valign: 'top', size: 5.6, weight: 'bold', color: K.ink, lineGap: 1.6 });
  L.text(cc, 40, 118, 'the true *C*_{e} and the identity of\nthe model are withheld', { anchor: 'middle', valign: 'top', size: 5.4, color: K.mid, lineGap: 1.6 });

  // ================================= d : the fitted model ========================================
  title(dd, 'Fitted model');
  L.frame(dd, 1, 20, 74, 70, { dash: '2 1.5', stroke: K.mid });
  L.rect(dd, 8, 15, 60, 10, { fill: '#FFFFFF', stroke: 'none' });
  L.text(dd, 38, 20, 'Passive PD model', { anchor: 'middle', valign: 'middle', size: 6.2, weight: 'bold', color: K.ink });
  L.text(dd, 38, 30, 'fitted separately to **each**\nsimulated dataset', { anchor: 'middle', valign: 'top', size: 5.4, color: K.body, lineGap: 1.5 });
  L.rect(dd, 7, 48, 62, 11, { r: 1.4, fill: K.shell, stroke: 'none' });
  L.text(dd, 38, 53.5, 'assumes no bistability', { anchor: 'middle', valign: 'middle', size: 5.6, weight: 'bold', color: K.ink });
  L.text(dd, 38, 64, 'estimates *k̂*_{e0}, *Ĉ*_{e50}, *γ̂*', { anchor: 'middle', valign: 'top', size: 5.6, color: K.ink });
  L.text(dd, 38, 76, 'Nelder–Mead, min RMSE(BIS)', { anchor: 'middle', valign: 'top', size: 5.1, color: K.mid });
  L.arrow(dd, [38, 94], [38, 105], { head: 2.8, width: W.normal, stroke: K.ink });
  L.text(dd, 38, 107, '*k̂*_{e0}', { anchor: 'middle', valign: 'top', size: 7.6, weight: 'bold', color: K.ink });

  // ================================= e : the two metrics =========================================
  title(ee, 'Evaluation');
  L.text(ee, 0, 18, 'Estimation bias', { anchor: 'start', valign: 'top', size: 6, weight: 'bold', color: K.ink });
  L.text(ee, 35, 30, '*k̂*_{e0} / *k*_{e0}^{true}', { anchor: 'middle', valign: 'top', size: 6.2, color: K.ink });
  P.gauge(ee, 2, 50, 66, { nullLabel: '1', left: 'under', right: 'over' });
  L.text(ee, 35, 60, '1 = unbiased', { anchor: 'middle', valign: 'top', size: 5.2, color: K.mid });
  L.text(ee, 35, 69, 'needs the true value', { anchor: 'middle', valign: 'top', size: 5.2, color: K.mid });

  L.line(ee, [0, 84], [70, 84], { stroke: K.faint, width: W.hair });

  L.text(ee, 0, 94, 'Protocol dependence', { anchor: 'start', valign: 'top', size: 6, weight: 'bold', color: K.ink });
  L.text(ee, 35, 106, '*k̂*_{e0,ramp} / *k̂*_{e0,bolus}', { anchor: 'middle', valign: 'top', size: 5.8, color: K.ink });
  P.gauge(ee, 2, 126, 66, { nullLabel: '1', left: 'ramp lower', right: 'ramp higher' });
  L.text(ee, 35, 138, '1 = protocol-independent', { anchor: 'middle', valign: 'top', size: 5.2, color: K.mid });
  L.text(ee, 35, 147, 'needs no true value', { anchor: 'middle', valign: 'top', size: 5.4, weight: 'bold', color: K.body });

  // ================================= the flow between the stages =================================
  const Y = (v) => mm(PY) + v;                 // panel-local pt -> page pt
  const yPas = Y(27 + 19), yBis = Y(94 + 19);  // the two plot centres
  const yCe = Y(88 + 7);                       // the effect-site box

  // A -> B: one shared input, split into the two cortical models
  L.line(root, [mm(32.8), yCe], [mm(34.8), yCe], { stroke: K.ink, width: W.normal });
  L.line(root, [mm(34.8), yPas], [mm(34.8), yBis], { stroke: K.ink, width: W.normal });
  L.arrow(root, [mm(34.8), yPas], [mm(37.2), yPas], { head: 2.8, width: W.normal, stroke: K.pk });
  L.arrow(root, [mm(34.8), yBis], [mm(37.2), yBis], { head: 2.8, width: W.normal, stroke: K.ni });

  // B -> C: the two simulated datasets rejoin
  const yC = Y(24 + 27);
  L.arrow(root, [mm(73.8), yPas], [mm(77.6), yC - 9], { head: 2.8, width: W.normal, stroke: K.pk, bend: 0.07 });
  L.arrow(root, [mm(73.8), yBis], [mm(77.6), yC + 9], { head: 2.8, width: W.normal, stroke: K.ni, bend: -0.07 });

  // C -> D -> E
  L.arrow(root, [mm(106.3), yC], [mm(110.2), yC], { head: 3, width: W.normal, stroke: K.ink });
  L.arrow(root, [mm(137.8), yC], [mm(141.2), yC], { head: 3, width: W.normal, stroke: K.ink });

  for (const [f, t] of [['pump.tip', 'blood.top'], ['blood.bottom', 'effect.top'], ['blood.right', 'fat.left'], ['blood.left', 'lean.right']]) {
    F.relate(f, t, 'flow'); F.drew(f, t, 'flow');
  }
}
