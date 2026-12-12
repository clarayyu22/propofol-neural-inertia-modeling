// Shared parts for Figure 1. Both drafts import these, so the two differ only in composition.
import * as L from '../engine/lib.js';

const S = L.STYLE;

// ---- colour key ------------------------------------------------------------------------------
// Blue = H_PK (passive). Red = H_NI (bistable). Everything shared by both is neutral grey.
export const K = {
  pk: '#0072B2',          // Wong blue
  pkPale: '#D6E8F5',
  pkMid: '#4D9BD0',
  ni: '#C0392B',          // red
  niPale: '#F7DFDC',
  niMid: '#D4705F',
  purple: '#7B3FA0',
  ink: '#1F1F1F',
  body: '#3C3C3C',
  mid: '#7A7A7A',
  light: '#BDBDBD',
  faint: '#E8E8E8',
  shell: '#F4F5F6',       // neutral grouping tint = "identical under both hypotheses"
  shellLine: '#C9CDD2',
  drug: '#E9EEF3',
};

export const W = { hair: 0.25, thin: 0.4, normal: 0.6, bold: 0.9 };

// ---- a small framed plot used as one template everywhere --------------------------------------
// frame(p, x, y, w, h, {xr, yr, xlabel, ylabel}) -> {X, Y, g}
export function frame(p, x, y, w, h, o = {}) {
  const g = L.group(p, {}).node;
  const [x0, x1] = o.xr ?? [0, 1];
  const [y0, y1] = o.yr ?? [0, 1];
  const X = (v) => x + ((v - x0) / (x1 - x0)) * w;
  const Y = (v) => y + h - ((v - y0) / (y1 - y0)) * h;
  // L-shaped axis, no box: lighter than a full frame at this size
  L.polyline(g, [[x, y], [x, y + h], [x + w, y + h]], {
    stroke: o.axisColor ?? K.mid, width: W.thin, fill: 'none', cap: 'square',
  });
  if (o.xlabel) L.text(g, x + w / 2, y + h + (o.xlabelGap ?? 7.5), o.xlabel, { anchor: 'middle', valign: 'middle', size: 5, color: K.body });
  if (o.ylabel) {
    const t = L.text(g, 0, 0, o.ylabel, { anchor: 'middle', valign: 'bottom', size: 5, color: K.body });
    t.setAttribute('transform', `translate(${(x - (o.ylabelGap ?? 9)).toFixed(2)} ${(y + h / 2).toFixed(2)}) rotate(-90) ${t.getAttribute('transform') ?? ''}`);
  }
  return { g, X, Y, x, y, w, h };
}

export function tickY(f, v, label, o = {}) {
  const y = f.Y(v);
  L.line(f.g, [f.x - 1.8, y], [f.x, y], { stroke: K.mid, width: W.hair });
  L.text(f.g, f.x - 2.8, y, label, { anchor: 'end', valign: 'middle', size: 5, color: o.color ?? K.body });
}

export function tickX(f, v, label, o = {}) {
  const x = f.X(v);
  L.line(f.g, [x, f.y + f.h], [x, f.y + f.h + 1.8], { stroke: K.mid, width: W.hair });
  L.text(f.g, x, f.y + f.h + 5.2, label, { anchor: 'middle', valign: 'middle', size: 5, color: o.color ?? K.body });
}

const toPts = (f, ce, bis) => ce.map((v, i) => [f.X(v), f.Y(bis[i])]);
const d_ = (pts) => 'M' + pts.map(([a, b]) => `${a.toFixed(2)},${b.toFixed(2)}`).join(' L');

// chevron placed along a polyline at fraction t of its index range
export function chevronOn(g, pts, t, color, size = 2.4) {
  const i = Math.max(1, Math.min(pts.length - 1, Math.round(t * (pts.length - 1))));
  const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
  const dx = x1 - x0, dy = y1 - y0, m = Math.hypot(dx, dy) || 1;
  L.chevron(g, [x1, y1], [dx / m, dy / m], { len: size, spread: 0.62, stroke: color, width: W.normal });
}

// ---- panel B: the passive concentration-response -----------------------------------------------
export function passivePlot(p, x, y, w, h, data, o = {}) {
  const f = frame(p, x, y, w, h, {
    xr: [0, 6.5], yr: [0, 100], xlabel: o.xlabel ?? 'Effect-site concentration *C*_e', ylabel: 'BIS',
    xlabelGap: o.xlabelGap, ylabelGap: o.ylabelGap,
  });
  tickY(f, 93, '93'); tickY(f, 50, '50');
  // C_e50 guide
  L.line(f.g, [f.X(3.08), f.Y(0)], [f.X(3.08), f.Y(93)], { stroke: K.light, width: W.hair, dash: '1.4 1.2' });
  L.line(f.g, [f.X(0), f.Y(50)], [f.X(6.5), f.Y(50)], { stroke: K.faint, width: W.hair });
  const pts = toPts(f, data.ce, data.bis);
  L.path(f.g, d_(pts), { stroke: K.pk, width: W.bold, fill: 'none' });
  // induction and recovery run along the SAME curve: two heads, opposite ways, offset slightly
  chevronOn(f.g, pts, 0.42, K.pk);
  const rev = pts.slice().reverse();
  chevronOn(f.g, rev, 0.47, K.pkMid);
  if (o.ce50Label !== false) L.text(f.g, f.X(3.08), f.y + f.h + 5.4, '*C*_{e50}', { anchor: 'middle', valign: 'middle', size: 5.4, color: K.body });
  return f;
}

// ---- panel B: the bistable concentration-response ----------------------------------------------
export function bistablePlot(p, x, y, w, h, loop, o = {}) {
  const f = frame(p, x, y, w, h, {
    xr: [0, 6.5], yr: [0, 100], xlabel: o.xlabel ?? 'Effect-site concentration *C*_e', ylabel: 'BIS',
    xlabelGap: o.xlabelGap, ylabelGap: o.ylabelGap,
  });
  tickY(f, 93, '93'); tickY(f, 50, '50');
  L.line(f.g, [f.X(0), f.Y(50)], [f.X(6.5), f.Y(50)], { stroke: K.faint, width: W.hair });
  const up = toPts(f, loop.induction.ce, loop.induction.bis);
  const dn = toPts(f, loop.recovery.ce, loop.recovery.bis);
  // the intrinsic bistable window: shade between the two branches
  L.path(f.g, d_(up) + ' L' + dn.map(([a, b]) => `${a.toFixed(2)},${b.toFixed(2)}`).join(' L') + ' Z',
    { fill: K.niPale, stroke: 'none', fillOpacity: 0.75 });
  L.path(f.g, d_(dn), { stroke: K.ni, width: W.bold, fill: 'none', dash: '2.2 1.5' });
  L.path(f.g, d_(up), { stroke: K.ni, width: W.bold, fill: 'none' });
  chevronOn(f.g, up, 0.55, K.ni);
  chevronOn(f.g, dn, 0.55, K.ni);
  return { f, up, dn };
}

// ---- the cusp potential, three tilts ------------------------------------------------------------
export function wells(p, x, y, w, h, data, o = {}) {
  const g = L.group(p, {}).node;
  const keys = ['balanced', 'tilted', 'collapsed'];
  const cw = w / 3;
  const allV = keys.flatMap((k) => data[k].v);
  const v0 = Math.min(...allV), v1 = Math.max(...allV);
  keys.forEach((key, i) => {
    const d = data[key];
    const gx = x + i * cw;
    const X = (s) => gx + ((s + 1.75) / 3.5) * (cw - 3);
    const Y = (v) => y + h - ((v - v0) / (v1 - v0)) * h;
    const pts = d.s.map((s, j) => [X(s), Y(d.v[j])]);
    L.path(g, d_(pts), { stroke: i === 2 ? K.ni : K.niMid, width: W.normal, fill: 'none' });
    // the state ball sits in the awake (s>0) well until it vanishes
    const stable = d.roots.filter((r) => Math.abs(r) > 1e-6);
    const awake = stable.filter((r) => r > 0);
    if (i < 2 && awake.length) {
      const s = Math.max(...awake);
      const vv = s ** 4 / 4 - s ** 2 / 2 + d.u * s;
      L.circle(g, X(s), Y(vv) - 1.1, 1.25, { fill: K.ni, stroke: 'none' });
    } else {
      // collapsed: the awake minimum is gone, the state has fallen to s<0
      const s = Math.min(...d.roots);
      const vv = s ** 4 / 4 - s ** 2 / 2 + d.u * s;
      L.circle(g, X(s), Y(vv) - 1.1, 1.25, { fill: K.ni, stroke: 'none' });
      L.chevron(g, [X(-0.15), Y(vv) + 2.4], [-0.55, 0.84], { len: 2.1, spread: 0.6, stroke: K.ni, width: W.normal });
    }
  });
  if (o.labels !== false) {
    L.text(g, x + cw * 0.5, y + h + 4.6, 'drug ⟶', { anchor: 'middle', valign: 'middle', size: 5, color: K.mid });
  }
  return { g, cw };
}

// ---- protocol inset: C_e against time -----------------------------------------------------------
export function protocolInset(p, x, y, w, h, d, o = {}) {
  const g = L.group(p, {}).node;
  const tmax = o.tmax ?? 50, cmax = o.cmax ?? 5.6;
  const X = (v) => x + (v / tmax) * w;
  const Y = (v) => y + h - (v / cmax) * h;
  L.polyline(g, [[x, y], [x, y + h], [x + w, y + h]], { stroke: K.mid, width: W.hair, fill: 'none', cap: 'square' });
  const pts = d.t.map((t, i) => [X(t), Y(d.ce[i])]);
  L.path(g, d_(pts), { stroke: o.color ?? K.body, width: W.normal, fill: 'none' });
  L.text(g, x + w / 2, y - 2.6, o.title, { anchor: 'middle', valign: 'bottom', size: 5.6, weight: 'bold', color: K.ink });
  L.text(g, x + w / 2, y + h + 3.4, o.sub, { anchor: 'middle', valign: 'top', size: 5.2, color: K.mid });
  return { g, X, Y };
}

// ---- simulated output traces: one shared C_1(t), two BIS(t) ------------------------------------
export function traces(p, x, y, w, h, d, hpkBis, hniBis, o = {}) {
  const g = L.group(p, {}).node;
  const n = d.t.length, tmax = d.t[n - 1];
  const X = (v) => x + (v / tmax) * w;
  // upper strip: C_1(t), grey, shared
  const h1 = h * 0.42, h2 = h * 0.42, gap = h * 0.16;
  const c1max = Math.max(...d.c1) * 1.08;
  const Y1 = (v) => y + h1 - (v / c1max) * h1;
  L.polyline(g, [[x, y], [x, y + h1], [x + w, y + h1]], { stroke: K.mid, width: W.hair, fill: 'none', cap: 'square' });
  L.path(g, d_(d.t.map((t, i) => [X(t), Y1(d.c1[i])])), { stroke: K.body, width: W.normal, fill: 'none' });
  L.text(g, x + 1.5, y - 0.8, '*C*_{1}(*t*)  plasma', { anchor: 'start', valign: 'bottom', size: 5.4, color: K.body });
  // lower strip: BIS(t) under each hypothesis
  const yb = y + h1 + gap;
  const Y2 = (v) => yb + h2 - (v / 100) * h2;
  L.polyline(g, [[x, yb], [x, yb + h2], [x + w, yb + h2]], { stroke: K.mid, width: W.hair, fill: 'none', cap: 'square' });
  L.path(g, d_(d.t.map((t, i) => [X(t), Y2(hpkBis[i])])), { stroke: K.pk, width: W.normal, fill: 'none' });
  L.path(g, d_(d.t.map((t, i) => [X(t), Y2(hniBis[i])])), { stroke: K.ni, width: W.normal, fill: 'none' });
  L.text(g, x + 1.5, yb - 0.8, 'BIS(*t*)', { anchor: 'start', valign: 'bottom', size: 5.4, color: K.body });
  L.text(g, x + w / 2, yb + h2 + 3.6, 'Time', { anchor: 'middle', valign: 'top', size: 5.2, color: K.body });
  return { g, X };
}

// ---- a ratio gauge: an axis with the null marked at 1 -------------------------------------------
export function gauge(p, x, y, w, o = {}) {
  const g = L.group(p, {}).node;
  L.line(g, [x, y], [x + w, y], { stroke: K.mid, width: W.thin, cap: 'square' });
  const xs = [0, 0.5, 1].map((t) => x + t * w);
  for (const tx of xs) L.line(g, [tx, y - 1.5], [tx, y + 1.5], { stroke: K.mid, width: W.hair });
  const nx = x + w * (o.nullAt ?? 0.5);
  L.line(g, [nx, y - 3.4], [nx, y + 3.4], { stroke: K.ink, width: W.normal });
  L.text(g, nx, y + 5.2, o.nullLabel ?? '1', { anchor: 'middle', valign: 'top', size: 5, weight: 'bold', color: K.ink });
  if (o.left) L.text(g, x, y + 5.2, o.left, { anchor: 'start', valign: 'top', size: 5, color: K.mid });
  if (o.right) L.text(g, x + w, y + 5.2, o.right, { anchor: 'end', valign: 'top', size: 5, color: K.mid });
  return g;
}

// ---- the plasma view: BIS against C_1, where a loop appears in BOTH models ----------------------
export function plasmaPlot(p, x, y, w, h, loop, o = {}) {
  const f = frame(p, x, y, w, h, {
    xr: [0, 7.6], yr: [0, 100], xlabel: o.xlabel ?? 'plasma *C*_{1}', ylabel: 'BIS',
    xlabelGap: o.xlabelGap ?? 7.5, ylabelGap: o.ylabelGap ?? 7.5,
  });
  const up = loop.induction.c1.map((v, i) => [f.X(v), f.Y(loop.induction.bis[i])]);
  const dn = loop.recovery.c1.map((v, i) => [f.X(v), f.Y(loop.recovery.bis[i])]);
  const col = o.color ?? K.pk, pale = o.pale ?? K.pkPale;
  L.path(f.g, d_(up) + ' L' + dn.map(([a, b]) => `${a.toFixed(2)},${b.toFixed(2)}`).join(' L') + ' Z',
    { fill: pale, stroke: 'none', fillOpacity: 0.8 });
  L.path(f.g, d_(dn), { stroke: col, width: W.normal, fill: 'none', dash: '2.2 1.5' });
  L.path(f.g, d_(up), { stroke: col, width: W.normal, fill: 'none' });
  chevronOn(f.g, up, 0.5, col, 2.2);
  chevronOn(f.g, dn, 0.5, col, 2.2);
  return f;
}
