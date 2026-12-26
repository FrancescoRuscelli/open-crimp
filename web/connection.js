// Is the connection good? What counts is the data: received, lost, late. The signal explains why.
// Signal points: [seconds from now (≤ 0), dBm], read by serve.py 5 times a second.
const TOP = -40, BOTTOM = -100, SMOOTH_S = 1; // the signal line is the median of ± 1 s
export const LATE_MS = 400;    // later than this the radio is struggling
export const MEMORY_S = 2.5;   // the sensor keeps about this much data while the radio is stuck, then drops the oldest
const OK = '#22c55e', LATE = '#ffc107', LOST = '#ef4444', SIGNAL = '#00bfa5';
const median = (a) => (a.length ? [...a].sort((x, y) => x - y)[a.length >> 1] : null);
export const dBm = (v, unit = ' dBm') => (v == null ? '–' : `${v < 0 ? '−' : ''}${Math.abs(v)}${unit}`);

/** Median of the last 1.5 s; null without a recent reading. */
export const signalNow = (points) => median(points.filter(([t]) => t > -1.5).map(([, v]) => v));

/** Median of the readings within ± 1 s of each one: the single readings jump by several dB from channel to channel. */
export function smooth(points) {
  let a = 0, b = 0;
  return points.map(([t]) => {
    while (points[a][0] < t - SMOOTH_S) a++;
    while (b < points.length && points[b][0] <= t + SMOOTH_S) b++;
    return [t, median(points.slice(a, b).map(([, v]) => v))];
  });
}

/**
 * Follows one recording. The sensor stamps every sample: a jump in its clock is lost data, placed when it was measured;
 * arrival time against that clock is the delay (zero = the fastest packet, the clocks are not synchronised).
 */
export class LinkWatch {
  firstUs = null; lastUs = null; base = null; arrival = null; stopped = null;
  holes = [];  // { a, b (µs, sensor clock), n lost samples }
  late = [];   // [arrival ms, delay ms], worst of each 200 ms
  packets = []; // [first µs, delay ms, samples lost just before], for the export
  received = 0; lost = 0;

  /** `us`: sensor times of the new samples of one packet, `now`: arrival in ms, `rate`: samples/s set. */
  add(us, now, rate) {
    if (!us.length) return;
    let gone = 0;
    const k = us.length, step = k > 1 ? (us[k - 1] - us[0]) / (k - 1) : 1e6 / rate;
    if (this.lastUs === null) this.firstUs = us[0];
    else {
      const n = Math.round((us[0] - this.lastUs) / step) - 1; // the sensor drops whole packets: holes are between packets
      if (n > 0) { gone = n; this.holes.push({ a: this.lastUs + step, b: us[0], n }); this.lost += n; }
    }
    this.received += k;
    this.lastUs = us[k - 1];
    const off = now - this.lastUs / 1000;
    this.base = this.base === null ? off : Math.min(off, this.base + (now - this.arrival) * 1e-4); // follows a clock 100 ppm apart
    this.arrival = now;
    const d = off - this.base, l = this.late.at(-1);
    this.packets.push([us[0], d, gone]);
    if (l && now - l[0] < 200) l[1] = Math.max(l[1], d); else this.late.push([now, d]);
  }
  stop(now) { this.stopped ??= now; }

  /** Sensor time → ms of this PC, as if it had arrived without delay. */
  at(us) { return us / 1000 + this.base; }
  /** How far behind the data is right now. */
  behind(now) { return this.lastUs === null ? 0 : Math.max(0, (this.stopped ?? now) - this.at(this.lastUs)); }

  /** Last `seconds`: share of the time covered by data, samples lost, worst delay. null before the first packet. */
  window(now, seconds) {
    if (this.lastUs === null) return null;
    const from = Math.max(this.at(this.firstUs), now - seconds * 1000), to = this.at(this.lastUs);
    let lostMs = 0, n = 0;
    for (const h of this.holes) { const a = Math.max(from, this.at(h.a)), b = this.at(h.b); if (b > a) { lostMs += b - a; n += h.n; } }
    const late = Math.max(this.stopped === null ? this.behind(now) : 0, ...this.late.filter(([t]) => t >= from).map(([, d]) => d));
    return { share: to > from ? 1 - lostMs / (to - from) : null, n, late };
  }

  /** One sentence from the last 10 s. */
  verdict(now) {
    if (this.lastUs === null || this.stopped !== null) return { state: 'idle', text: 'Press Record: the data tells how good the connection is' };
    const w = this.window(now, 10), behind = this.behind(now), s = (ms) => (ms / 1000).toFixed(1);
    if (behind > 1500) return { state: 'lost', text: `No data for ${s(behind)} s` };
    if (w.n) return { state: 'lost', text: `Losing data: ${((1 - w.share) * 100).toFixed(w.share > 0.99 ? 2 : 0)} % in the last 10 s` };
    if (w.late > LATE_MS) return { state: 'late', text: `Struggling: data up to ${s(w.late)} s late, none lost` };
    return { state: 'ok', text: 'Good: all the data arrives' };
  }
}
/**
 * Everything about a recording in one CSV. The first two columns are the usual time_s,force_kg; signal_dbm is the last reading
 * (at most 2 s old) when the sample was measured, delay_ms that of its packet, lost_before the samples missing just before it.
 * `signal`: [ms of this PC, dBm]; `extra`: more columns, { name: (sample) => value }.
 */
export function fullCsv(samples, watch, signal, extra = {}) {
  const names = Object.keys(extra), P = watch.packets, t0 = samples[0]?.us ?? 0;
  const out = [['time_s', 'force_kg', 'signal_dbm', 'delay_ms', 'lost_before', ...names].join(',')];
  let p = -1, q = -1;
  for (const s of samples) {
    while (p + 1 < P.length && P[p + 1][0] <= s.us) p++;
    const ms = watch.at(s.us);
    while (q + 1 < signal.length && signal[q + 1][0] <= ms) q++;
    const k = P[p], dbm = q >= 0 && ms - signal[q][0] <= 2000 ? signal[q][1] : '';
    out.push([((s.us - t0) / 1e6).toFixed(6), s.kg.toFixed(3), dbm, k ? Math.round(k[1]) : '', k && k[0] === s.us ? k[2] : 0, ...names.map((n) => extra[n](s))].join(','));
  }
  return out.join('\n') + '\n';
}
export const STATE_COLOR = { ok: OK, late: LATE, lost: LOST, idle: '#9aa0aa' };

/**
 * One time axis: signal, delay (not in `thin`), data strip (green received, red lost, yellow not arrived yet).
 * `width`, `cursor` in px; `now` in ms; `watch` a LinkWatch.
 */
export function connectionSvg(points, watch, { now, seconds, width, cursor = null, thin = false }) {
  const L = 48, R = 20, plot = width - L - R, X = (t) => L + plot * (1 + t / seconds), sec = (ms) => (ms - now) / 1000;
  const txt = 'fill="#c3c8d0" font-size="13"', name = 'fill="#9aa0aa" font-size="12"';
  const sigT = 20, sigH = thin ? 70 : 170, sigB = sigT + sigH;
  const lateT = sigB + 26, lateH = thin ? 0 : 60, lateB = thin ? sigB : lateT + lateH;
  const dataT = lateB + (thin ? 20 : 26), dataH = thin ? 14 : 22, B = dataT + dataH;
  const Y = (v) => sigT + ((TOP - Math.min(TOP, Math.max(BOTTOM, v))) / (TOP - BOTTOM)) * sigH, D = (s) => lateB - (Math.min(3, s) / 3) * lateH;
  const grid = (y, strong) => `<path d="M${L} ${y}H${width - R}" stroke="${strong ? '#3d424b' : '#24272d'}"/>`;
  const tick = (y, s) => `<text x="${L - 8}" y="${y + 4}" text-anchor="end" ${txt}>${s}</text>`;
  let g = `<text x="${L}" y="${sigT - 7}" ${name}>Signal, dBm · higher is stronger</text><text x="${L}" y="${dataT - 5}" ${name}>Data · <tspan fill="${OK}">received</tspan> · <tspan fill="${LOST}">lost</tspan> · <tspan fill="${LATE}">not arrived yet</tspan></text>`;
  for (let v = TOP; v >= BOTTOM; v -= thin ? 20 : 5) g += grid(Y(v), v % 10 === 0) + (v % (thin ? 20 : 10) ? '' : tick(Y(v), dBm(v, '')));
  if (!thin) {
    g += `<text x="${L}" y="${lateT - 7}" ${name}>Delay, s · over ${MEMORY_S} s the sensor memory is full and data is lost</text>` + [0, 1, 2, 3].map((s) => grid(D(s), true) + tick(D(s), s)).join('')
      + `<path d="M${L} ${D(MEMORY_S)}H${width - R}" stroke="${LOST}" stroke-dasharray="5 5"/>`;
  }
  const n = seconds > 60 ? 10 : 12, label = (t) => (t === 0 ? 'now' : seconds > 60 ? `−${Math.floor(-t / 60)}:${String(-t % 60).padStart(2, '0')}` : `−${-t} s`);
  for (let i = 0; i <= n; i++) {
    const t = -i * seconds / n, x = X(t);
    g += [[sigT, sigB], [lateT, lateB]].slice(0, thin ? 1 : 2).map(([a, b]) => `<path d="M${x} ${a}V${b}" stroke="${i % 2 ? '#24272d' : '#3d424b'}"/>`).join('') + (i % 2 ? '' : `<text x="${x}" y="${B + 18}" text-anchor="middle" ${txt}>${label(t)}</text>`);
  }
  // signal
  const shown = points.filter(([t]) => t >= -seconds), line = smooth(shown);
  if (!thin) g += shown.map(([t, v]) => `<circle cx="${X(t).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="1.6" fill="#f2f3f5" opacity=".35"/>`).join('');
  let d = '', prev = null;
  for (const [t, v] of line) { d += `${prev === null || t - prev > 1 ? 'M' : 'L'}${X(t).toFixed(1)} ${Y(v).toFixed(1)}`; prev = t; } // no reading for 1 s: a break
  g += `<path d="${d}" fill="none" stroke="${SIGNAL}" stroke-width="${thin ? 2 : 3}" stroke-linejoin="round" stroke-linecap="round"/>`;
  // delay and data
  g += `<rect x="${L}" y="${dataT}" width="${plot}" height="${dataH}" rx="4" fill="#24272d"/>`;
  const late = watch?.late.filter(([t]) => sec(t) >= -seconds) ?? [];
  if (watch && watch.lastUs !== null) {
    const span = (a, b, color, min = 0) => { const x0 = Math.max(L, X(sec(a))), x1 = Math.min(width - R, X(sec(b))); return x1 <= L || x1 < x0 ? '' : `<rect x="${x0.toFixed(1)}" y="${dataT}" width="${Math.max(min, x1 - x0).toFixed(1)}" height="${dataH}" fill="${color}"/>`; };
    const end = watch.at(watch.lastUs);
    g += span(watch.at(watch.firstUs), end, OK) + watch.holes.map((h) => span(watch.at(h.a), watch.at(h.b), LOST, 2)).join('');
    if (watch.stopped === null && now - end > 100) g += span(end, now, LATE);
    if (!thin) g += late.map(([t, ms]) => `<rect x="${X(sec(t)).toFixed(1)}" y="${D(ms / 1000).toFixed(1)}" width="${Math.max(1.5, (plot * 0.2) / seconds).toFixed(1)}" height="${(lateB - D(ms / 1000)).toFixed(1)}" fill="${ms > LATE_MS ? LATE : '#7d8794'}"/>`).join('');
  }
  if (cursor !== null && cursor >= L && cursor <= width - R) {
    const t = ((cursor - L) / plot - 1) * seconds, ms = now + t * 1000, near = (a, f) => a.reduce((b, q) => (b === null || Math.abs(f(q) - t) < Math.abs(f(b) - t) ? q : b), null);
    const s = near(line, (q) => q[0]), l = near(late, (q) => sec(q[0])), rows = [t > -0.5 ? 'now' : `${Math.round(-t)} s ago`];
    if (s && Math.abs(s[0] - t) < 1) rows.push(dBm(s[1]));
    if (l && Math.abs(sec(l[0]) - t) < 1) rows.push(`${(l[1] / 1000).toFixed(2)} s late`);
    if (watch && watch.lastUs !== null && ms >= watch.at(watch.firstUs) && ms <= watch.at(watch.lastUs)) rows.push(watch.holes.some((h) => watch.at(h.b) >= ms - seconds && watch.at(h.a) <= ms + seconds) ? 'data lost' : 'data ok');
    const w = 78 * rows.length + 10, x = cursor > width / 2 ? cursor - w - 8 : cursor + 8;
    g += `<path d="M${cursor} ${sigT}V${B}" stroke="#f2f3f5"/><rect x="${x}" y="${sigT + 4}" width="${w}" height="26" rx="8" fill="#000" opacity=".88"/><text x="${x + w / 2}" y="${sigT + 22}" text-anchor="middle" fill="#fff" font-size="13" font-weight="700">${rows.join(' · ')}</text>`;
  }
  return `<svg width="${width}" height="${B + 26}" viewBox="0 0 ${width} ${B + 26}" role="img" aria-label="Signal, delay and data received over the last ${seconds} seconds">${g}</svg>`;
}
