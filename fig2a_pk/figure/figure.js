// Figure 2A — Propofol three-compartment pharmacokinetic model with a hypothetical effect site.
// The three mass-balance compartments sit inside one enclosure; the effect site sits outside it,
// joined by a dashed one-way arrow, because it takes no mass and returns none.
import * as D from '../engine/bio.js';

// Hero: none, flat route -- the subject is a compartmental model, whose meaning is in the
// connections, not in the geometry of any object. 168 mm = the paper's exact \textwidth,
// so the PDF is placed at 1:1 and every label prints at the size set here.
export const figure = { width: 168, height: 74, name: 'fig2a_pk', format: 'journal', illustrate: true };

const UP = (s) => s.toUpperCase();

const K = {
  ink: '#1F1F1F', body: '#3C3C3C', mid: '#6E6E6E', light: '#B8BFC6',
  pk: '#5B7C99',            // shared PK components: neutral grey-blue
  pkPale: '#EEF2F6',
  purple: '#7B3FA0',        // effect site
  purplePale: '#F0E8F6',
  blood: '#C0564A', bloodPale: '#F7E2DF',
  muscle: '#B5695E', musclePale: '#F2DCD7',
  fat: '#C9A227', fatPale: '#FAF1D6',
  drug: '#E9EEF3',
};
const W = { hair: 0.25, thin: 0.4, normal: 0.65, bold: 1.0 };

// ---------------------------------------------------------------- tissue art
function muscleBundle(p, x, y, w, h, L) {
  // Skeletal muscle: long fibres with faint cross-striations.
  const n = 4, gap = h / n;
  for (let i = 0; i < n; i++) {
    const cy = y + gap * (i + 0.5), fh = gap * 0.62;
    L.rect(p, x, cy - fh / 2, w, fh, { r: fh / 2, fill: K.musclePale, stroke: K.muscle, width: W.thin });
    for (let s = 1; s < 7; s++) {
      const sx = x + (w * s) / 7;
      L.line(p, [sx, cy - fh / 2 + 0.8], [sx, cy + fh / 2 - 0.8], { stroke: K.muscle, width: W.hair });
    }
  }
}

function adipose(p, cx, cy, r, L) {
  // Adipocytes: thin-walled lipid-filled cells with a peripheral nucleus.
  const pts = [[-1.05, -0.5], [0.08, -0.72], [1.1, -0.38], [-0.62, 0.58], [0.55, 0.62]];
  for (const [ux, uy] of pts) {
    const x = cx + ux * r * 1.08, y = cy + uy * r * 1.15, rr = r * 0.56;
    L.circle(p, x, y, rr, { fill: K.fatPale, stroke: K.fat, width: W.thin });
    L.circle(p, x + rr * 0.58, y + rr * 0.52, rr * 0.17, { fill: K.fat, stroke: 'none' });
  }
}

function vessel(p, x0, x1, cy, h, L) {
  // A short segment of vessel seen from the side, with erythrocytes in the lumen.
  L.rect(p, x0, cy - h / 2, x1 - x0, h, { r: h * 0.28, fill: K.bloodPale, stroke: K.blood, width: W.thin });
  L.line(p, [x0 + 1, cy - h / 2 + 2.0], [x1 - 1, cy - h / 2 + 2.0], { stroke: K.blood, width: W.hair });
  L.line(p, [x0 + 1, cy + h / 2 - 2.0], [x1 - 1, cy + h / 2 - 2.0], { stroke: K.blood, width: W.hair });
  const n = 4;
  for (let i = 0; i < n; i++) {
    const x = x0 + ((x1 - x0) * (i + 0.5)) / n;
    L.circle(p, x, cy + (i % 2 ? 1.1 : -1.1), h * 0.17, { fill: K.blood, stroke: 'none' });
  }
}

function brain(p, cx, cy, w, L) {
  // Simplified cerebrum in profile, with a lobed cerebellum and a brainstem stub.
  const h = w * 0.70;
  L.path(p, `M${cx - w * 0.47},${cy + h * 0.06}
             C${cx - w * 0.50},${cy - h * 0.30} ${cx - w * 0.24},${cy - h * 0.55} ${cx + w * 0.04},${cy - h * 0.53}
             C${cx + w * 0.36},${cy - h * 0.51} ${cx + w * 0.52},${cy - h * 0.18} ${cx + w * 0.46},${cy + h * 0.10}
             C${cx + w * 0.42},${cy + h * 0.28} ${cx + w * 0.24},${cy + h * 0.34} ${cx + w * 0.06},${cy + h * 0.33}
             C${cx - w * 0.16},${cy + h * 0.32} ${cx - w * 0.42},${cy + h * 0.28} ${cx - w * 0.47},${cy + h * 0.06} Z`,
    { fill: K.purplePale, stroke: K.purple, width: W.normal });
  // sulci: wavy lines following the contour
  for (const dy of [-0.26, -0.04, 0.17]) {
    L.path(p, `M${cx - w * 0.37},${cy + h * dy}
               q${w * 0.10},${-h * 0.11} ${w * 0.20},${-h * 0.01}
               q${w * 0.10},${h * 0.10} ${w * 0.20},${-h * 0.01}
               q${w * 0.10},${-h * 0.10} ${w * 0.19},${h * 0.01}`,
      { fill: 'none', stroke: K.purple, width: W.hair });
  }
  // cerebellum
  L.path(p, `M${cx + w * 0.17},${cy + h * 0.30}
             q${w * 0.16},${-h * 0.04} ${w * 0.21},${h * 0.16}
             q${-w * 0.09},${h * 0.14} ${-w * 0.23},${h * 0.07}
             q${-w * 0.06},${-h * 0.11} ${w * 0.02},${-h * 0.23} Z`,
    { fill: K.purplePale, stroke: K.purple, width: W.thin });
  for (const k of [0.06, 0.13, 0.20]) {
    L.path(p, `M${cx + w * 0.19},${cy + h * (0.34 + k)} q${w * 0.10},${-h * 0.03} ${w * 0.16},${h * 0.02}`,
      { fill: 'none', stroke: K.purple, width: W.hair });
  }
  // brainstem
  L.path(p, `M${cx + w * 0.05},${cy + h * 0.33} q${-w * 0.02},${h * 0.22} ${w * 0.03},${h * 0.34}`,
    { fill: 'none', stroke: K.purple, width: W.normal });
}

export default async function draw(F, L) {
  const mm = L.mm;
  const a = F.panel('a', { x: 1.8, y: 1.8, w: 164.4, h: 70, labelFormat: UP });
  const S = 168 / 183;                       // design grid -> final page
  const X = (v) => mm(v * S), Y = (v) => mm(v * S);

  // ---------------------------------------------- the mass-balance enclosure
  L.text(a, X(26), Y(1), 'Three-compartment pharmacokinetic model  (Equations 1 and 2)',
    { anchor: 'start', valign: 'top', size: 8.6, weight: 'bold', color: K.pk });
  L.rect(a, X(25), Y(5), X(99), Y(65), { r: 4, fill: '#FCFDFD', stroke: K.light, width: W.thin, dash: '3 2' });

  // ---------------------------------------------- infusion
  D.syringe(a, [X(24), Y(37)], 180, X(20), { level: 0.6, color: K.drug, stroke: K.body });
  L.text(a, X(12), Y(46), 'Propofol infusion', { anchor: 'middle', valign: 'top', size: 8.6, color: K.body });
  L.text(a, X(12), Y(52), '*I*(*t*)', { anchor: 'middle', valign: 'top', size: 9.6, color: K.ink });
  L.arrow(a, [X(25.5), Y(37)], [X(36.5), Y(37)], { head: 4, width: W.bold, stroke: K.ink });

  // ---------------------------------------------- blood (central)
  L.rect(a, X(37), Y(25), X(32), Y(24), { r: 3, fill: '#FFFFFF', stroke: K.pk, width: W.bold });
  vessel(a, X(40), X(66), Y(33), Y(9), L);
  L.text(a, X(53), Y(39), 'Blood (central)', { anchor: 'middle', valign: 'top', size: 9.0, weight: 'bold', color: K.ink });
  L.text(a, X(53), Y(44), '*C*_{1},   *V*_{1} = 6.28 L', { anchor: 'middle', valign: 'top', size: 8.6, color: K.body });

  // ---------------------------------------------- lean tissue
  L.rect(a, X(84), Y(7), X(36), Y(20), { r: 3, fill: '#FFFFFF', stroke: K.pk, width: W.normal });
  muscleBundle(a, X(87), Y(9.2), X(30), Y(7.6), L);
  L.text(a, X(102), Y(18.2), 'Lean tissue', { anchor: 'middle', valign: 'top', size: 9.0, weight: 'bold', color: K.ink });
  L.text(a, X(102), Y(22.6), '*C*_{2},   *V*_{2} = 25.5 L', { anchor: 'middle', valign: 'top', size: 8.6, color: K.body });

  // ---------------------------------------------- fat
  L.rect(a, X(84), Y(48), X(36), Y(20), { r: 3, fill: '#FFFFFF', stroke: K.pk, width: W.normal });
  adipose(a, X(102), Y(53.5), Y(4.0), L);
  L.text(a, X(102), Y(58.5), 'Fat', { anchor: 'middle', valign: 'top', size: 9.0, weight: 'bold', color: K.ink });
  L.text(a, X(102), Y(63.0), '*C*_{3},   *V*_{3} = 273 L', { anchor: 'middle', valign: 'top', size: 8.6, color: K.body });

  // ---------------------------------------------- exchange arrows (mass transfer, both ways)
  L.arrow(a, [X(69.5), Y(31)], [X(83.5), Y(19)], { head: 4, width: W.normal, stroke: K.pk, both: true });
  L.text(a, X(69), Y(20.5), '*Q*_{2} = 1.83 L/min', { anchor: 'end', valign: 'bottom', size: 8.4, color: K.pk, halo: 2.5 });
  L.arrow(a, [X(69.5), Y(43)], [X(83.5), Y(55)], { head: 4, width: W.normal, stroke: K.pk, both: true });
  L.text(a, X(69), Y(53.5), '*Q*_{3} = 1.11 L/min', { anchor: 'end', valign: 'top', size: 8.4, color: K.pk, halo: 2.5 });

  // ---------------------------------------------- clearance
  L.arrow(a, [X(42), Y(49.5)], [X(42), Y(59)], { head: 4, width: W.normal, stroke: K.pk });
  L.text(a, X(42), Y(60), 'Clearance\n*CL* = 1.79 L/min', { anchor: 'middle', valign: 'top', size: 8.4, color: K.pk });

  // ---------------------------------------------- effect site, outside the model
  L.arrow(a, [X(69.5), Y(37)], [X(133), Y(37)], { head: 4.5, width: W.bold, stroke: K.purple, dash: '3.2 2.2' });
  L.text(a, X(101), Y(34.5), '*k*_{e0} = 0.146 min^{-1}', { anchor: 'middle', valign: 'bottom', size: 9.0, weight: 'bold', color: K.purple, halo: 2.5 });
  L.text(a, X(101), Y(38.5), 'one-way, no mass transfer', { anchor: 'middle', valign: 'top', size: 7.8, color: K.purple, halo: 2.5 });
  brain(a, X(152), Y(21), X(30), L);
  L.text(a, X(152), Y(39), 'Effect site (brain)', { anchor: 'middle', valign: 'top', size: 9.0, weight: 'bold', color: K.ink });
  L.text(a, X(152), Y(44.3), '*C*_{e},  hypothetical', { anchor: 'middle', valign: 'top', size: 8.6, color: K.body });
  L.text(a, X(152), Y(51), 'd*C*_{e}/d*t* = *k*_{e0}(*C*_{1} − *C*_{e})', { anchor: 'middle', valign: 'top', size: 9.0, color: K.ink });
  L.text(a, X(152), Y(58.5), 'Outside the mass-balance model:\nit removes no drug from the blood\nand does not feed back into it.',
    { anchor: 'middle', valign: 'top', size: 7.8, color: K.mid });

  // ---------------------------------------------- the caveat the drawing must carry
  L.text(a, X(25), Y(72), 'Volumes are fitted model parameters, not anatomical volumes; compartments are not drawn to scale.',
    { anchor: 'start', valign: 'top', size: 7.8, color: K.mid });
}
