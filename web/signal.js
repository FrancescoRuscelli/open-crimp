// Bluetooth signal chart for Link & data. Points: [seconds from now (≤ 0), dBm], read by serve.py 5 times a second.
// Zones. −80 is measured on our link (26/12, 2900 s at 1000 SPS): no loss in the 1583 s at or above it, 2 % of the seconds with
// losses at −84…−86, 62 % at −87 and under. −70 is a choice: 10 dB of margin over that; it is also the reference sensitivity of
// the Bluetooth Core spec (Vol 6 Part A §4) and the usual good/fair limit in RSSI tables. Another receiver may read some dB apart.
export const SIGNAL_WEAK = -80, SIGNAL_GOOD = -70;
const TOP = -40, BOTTOM = -100, SMOOTH_S = 1; // the bold line is the median of ± 1 s
const median = (a) => (a.length ? [...a].sort((x, y) => x - y)[a.length >> 1] : null);
export const dBm = (v, unit = ' dBm') => (v == null ? '–' : `${v < 0 ? '−' : ''}${Math.abs(v)}${unit}`);
export const level = (v) => (v == null ? null : v < SIGNAL_WEAK ? 'weak' : v < SIGNAL_GOOD ? 'fair' : 'good');
export const COLOR = { good: '#22c55e', fair: '#ffc107', weak: '#ef4444' };

/** Median of the last 1.5 s; null without a recent reading. */
export const signalNow = (points) => median(points.filter(([t]) => t > -1.5).map(([, v]) => v));

export function signalStats(points, seconds) {
  const v = points.filter(([t]) => t >= -seconds).map(([, x]) => x);
  if (!v.length) return null;
  const share = (l) => Math.round((100 * v.filter((x) => level(x) === l).length) / v.length);
  return { median: median(v), best: Math.max(...v), worst: Math.min(...v), good: share('good'), fair: share('fair'), weak: share('weak') };
}

/** Median of the readings within ± 1 s of each one: the single readings jump by several dB from channel to channel. */
export function smooth(points) {
  let a = 0, b = 0;
  return points.map(([t]) => {
    while (points[a][0] < t - SMOOTH_S) a++;
    while (b < points.length && points[b][0] <= t + SMOOTH_S) b++;
    return [t, median(points.slice(a, b).map(([, v]) => v))];
  });
}

/** The chart as SVG, `width` px wide; `thin`: low, line only. `lost`: seconds from now where samples were lost. `cursor`: px under the mouse, or null. */
export function signalSvg(points, { seconds, width, lost = [], cursor = null, thin = false }) {
  const L = 44, R = thin ? 20 : 62, T = 8, H = thin ? 96 : 260, B = T + H, plot = width - L - R;
  const X = (t) => L + plot * (1 + t / seconds), Y = (v) => T + ((TOP - Math.min(TOP, Math.max(BOTTOM, v))) / (TOP - BOTTOM)) * H;
  const shown = points.filter(([t]) => t >= -seconds), line = smooth(shown), txt = 'fill="#c3c8d0" font-size="13"';
  const band = (hi, lo, l, name) => `<rect x="${L}" y="${Y(hi)}" width="${plot}" height="${Y(lo) - Y(hi)}" fill="${COLOR[l]}" opacity=".09"/><text x="${width - R + 8}" y="${(Y(hi) + Y(lo)) / 2 + 4}" fill="${COLOR[l]}" font-size="13" font-weight="700">${name}</text>`;
  let g = thin ? `<path d="M${L} ${Y(SIGNAL_WEAK)}H${width - R}" stroke="#f2f3f5" stroke-dasharray="5 5"/>` : band(TOP, SIGNAL_GOOD, 'good', 'Good') + band(SIGNAL_GOOD, SIGNAL_WEAK, 'fair', 'Fair') + band(SIGNAL_WEAK, BOTTOM, 'weak', 'Weak');
  for (let v = TOP; v >= BOTTOM; v -= thin ? 20 : 5) g += `<path d="M${L} ${Y(v)}H${width - R}" stroke="${v % 10 ? '#24272d' : '#3d424b'}"/>` + (v % 10 ? '' : `<text x="${L - 8}" y="${Y(v) + 4}" text-anchor="end" ${txt}>${dBm(v, '')}</text>`);
  const n = seconds > 60 ? 10 : 12, step = seconds / n, label = (t) => (t === 0 ? 'now' : seconds > 60 ? `−${Math.floor(-t / 60)}:${String(-t % 60).padStart(2, '0')}` : `−${-t} s`);
  for (let i = 0; i <= n; i++) { const t = -i * step; g += `<path d="M${X(t)} ${T}V${B}" stroke="${i % 2 ? '#24272d' : '#3d424b'}"/>` + (i % 2 ? '' : `<text x="${X(t)}" y="${B + 18}" text-anchor="middle" ${txt}>${label(t)}</text>`); }
  g += lost.filter((t) => t >= -seconds && t <= 0).map((t) => `<rect x="${X(t) - 2}" y="${B - 10}" width="4" height="10" fill="#ff5cf4"/>`).join('');
  if (!thin) g += shown.map(([t, v]) => `<circle cx="${X(t).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="1.6" fill="#f2f3f5" opacity=".4"/>`).join('');
  let d = '', prev = null;
  for (const [t, v] of line) { d += `${prev === null || t - prev > 1 ? 'M' : 'L'}${X(t).toFixed(1)} ${Y(v).toFixed(1)}`; prev = t; } // no reading for 1 s: a break
  const stop = (v, l) => { const o = (Y(v) - T) / H; return `<stop offset="${o}" stop-color="${COLOR[l]}"/>`; };
  g += `<defs><linearGradient id="sigCol" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="${T}" y2="${B}">${stop(TOP, 'good')}${stop(SIGNAL_GOOD, 'good')}${stop(SIGNAL_GOOD, 'fair')}${stop(SIGNAL_WEAK, 'fair')}${stop(SIGNAL_WEAK, 'weak')}${stop(BOTTOM, 'weak')}</linearGradient></defs>
    <path d="${d}" fill="none" stroke="url(#sigCol)" stroke-width="${thin ? 2 : 3}" stroke-linejoin="round" stroke-linecap="round"/>`;
  if (cursor !== null && line.length && cursor >= L && cursor <= width - R) {
    const t = ((cursor - L) / plot - 1) * seconds, i = line.reduce((b, q, k) => (Math.abs(q[0] - t) < Math.abs(line[b][0] - t) ? k : b), 0), [ct, cv] = line[i];
    if (Math.abs(ct - t) < seconds / 60) {
      const x = X(ct), left = x > width / 2, tip = `${dBm(cv)} · ${ct > -0.5 ? 'now' : `${Math.round(-ct)} s ago`}`;
      g += `<path d="M${x} ${T}V${B}" stroke="#f2f3f5"/><circle cx="${x}" cy="${Y(cv)}" r="5" fill="#f2f3f5"/><rect x="${left ? x - 158 : x + 8}" y="${T + 6}" width="150" height="26" rx="8" fill="#000" opacity=".85"/><text x="${left ? x - 83 : x + 83}" y="${T + 24}" text-anchor="middle" fill="#fff" font-size="14" font-weight="700">${tip}</text>`;
    }
  }
  return `<svg width="${width}" height="${B + 26}" viewBox="0 0 ${width} ${B + 26}" role="img" aria-label="Bluetooth signal in dBm over the last ${seconds} seconds">${g}</svg>`;
}
