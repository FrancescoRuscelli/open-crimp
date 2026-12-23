// Open-Crimp force maths, same definitions as Intervals' :opencrimp module (Force.kt).
export const PULL_START_KG = 2;
export const RELEASE_SEC = 0.2;
export const BAND_PERCENT = 5;
export const BAND_CONFIRM_SEC = 0.3;

// Crimpdeq v4.1 / Tindeq Progressor BLE.
export const SERVICE = '7e4e1701-1ea6-40c9-9dcc-13d34ffead57';
export const DATA = '7e4e1702-1ea6-40c9-9dcc-13d34ffead57';
export const CONTROL = '7e4e1703-1ea6-40c9-9dcc-13d34ffead57';
export const CMD = { tare: 0x64, start: 0x65, stop: 0x66, setRate: 0x75, getRate: 0x76 };
export const RATES = [20, 45, 90, 175, 330, 600, 1000];

/** Notification → {samples:[{us, kg}]} (raw u32 µs), {rate}, {} for other types, or null if malformed. */
export function decode(view) {
  if (view.byteLength < 2) return null;
  const type = view.getUint8(0), size = view.getUint8(1);
  if (type !== 1 && type !== 7) return {};
  if (size !== view.byteLength - 2) return null;
  if (type === 7) return size === 2 ? { rate: view.getUint16(2, true) } : null;
  if (!size || size % 8) return null;
  const samples = [];
  for (let i = 2; i < view.byteLength; i += 8) {
    const kg = view.getFloat32(i, true);
    if (!Number.isFinite(kg)) return null;
    samples.push({ us: view.getUint32(i + 4, true), kg });
  }
  return { samples };
}

/** Raw u32 device times (wrap every ~71.6 min) → one continuous µs clock; repeated or backwards samples are dropped. */
export class Stream {
  last = -1; wraps = 0; dropped = 0;
  add(raw) {
    const out = [];
    for (const s of raw) {
      const prev = this.last < 0 ? -1 : this.last % 2 ** 32;
      if (prev >= 0 && s.us < prev && prev - s.us > 2 ** 31) this.wraps++;
      const us = this.wraps * 2 ** 32 + s.us;
      if (us <= this.last) { this.dropped++; continue; }
      this.last = us;
      out.push({ us, kg: s.kg });
    }
    return out;
  }
}

const stats = (c) => ({
  startUs: c.startUs, endUs: c.endUs, peakKg: c.peakKg, peakUs: c.peakUs, averageKg: c.sum / c.n,
  timeToPeakMs: (c.peakUs - c.startUs) / 1000, heldSec: (c.endUs - c.startUs) / 1e6,
});

/**
 * Pulls, live or on a saved curve: a pull starts at the first sample ≥ startKg and ends when the force stays
 * below it for releaseSec (as Frez and the Crimpdeq app); short dips in between belong to the pull.
 * Time to peak is from the pull start, not from the beep.
 */
export class PullTracker {
  constructor(startKg = PULL_START_KG, releaseSec = RELEASE_SEC) {
    this.startKg = startKg; this.releaseUs = releaseSec * 1e6;
    this.pulls = []; this.current = null;
  }
  add(s) {
    const c = this.current;
    if (!c) {
      if (s.kg >= this.startKg) this.current = { startUs: s.us, endUs: s.us, peakKg: s.kg, peakUs: s.us, sum: s.kg, n: 1, below: null };
    } else if (s.kg >= this.startKg) {
      if (c.below) { c.sum += c.below.sum; c.n += c.below.n; c.below = null; }
      c.sum += s.kg; c.n++; c.endUs = s.us;
      if (s.kg > c.peakKg) { c.peakKg = s.kg; c.peakUs = s.us; }
    } else {
      c.below ??= { from: s.us, sum: 0, n: 0, lastUs: s.us };
      if (s.us - c.below.from >= this.releaseUs) { this.pulls.push(stats(c)); this.current = null; return; }
      c.below.sum += s.kg; c.below.n++; c.below.lastUs = s.us;
    }
  }
  /** End of the curve: an open pull ends at the last sample. */
  finish() {
    const c = this.current;
    if (!c) return;
    if (c.below) { c.sum += c.below.sum; c.n += c.below.n; c.endUs = c.below.lastUs; }
    this.pulls.push(stats(c));
    this.current = null;
  }
}

/** The first pull of a curve, or null. */
export function pullStats(samples, startKg, releaseSec) {
  const t = new PullTracker(startKg, releaseSec);
  for (const s of samples) { t.add(s); if (t.pulls.length) return t.pulls[0]; }
  t.finish();
  return t.pulls[0] ?? null;
}

/** Index of the first sample at or after us. */
export function indexAt(samples, us) {
  let lo = 0, hi = samples.length;
  while (lo < hi) { const m = (lo + hi) >> 1; if (samples[m].us < us) lo = m + 1; else hi = m; }
  return lo;
}

/** Force at a time, linear between samples; null past the last one. */
export function forceAt(samples, us) {
  const i = indexAt(samples, us);
  if (i >= samples.length) return null;
  if (i === 0 || samples[i].us === us) return samples[i].kg;
  const a = samples[i - 1], b = samples[i];
  return a.kg + ((b.kg - a.kg) * (us - a.us)) / (b.us - a.us);
}

export const PRE_US = 300_000; // curve kept before the pull start, for the 20 % crossing and the detail
export const RFD_WINDOW_US = 50_000; // as the Crimpdeq app: shorter windows amplify the ADC noise

/**
 * Explosive metrics of one pull, from its start (≥ 2 kg) to endUs; while it runs, endUs = now and the values
 * are provisional. RFD in kg/s (uncalibrated): 20–80 % of the peak; the highest slope over 50 ms up to the peak;
 * 0–100 / 0–200 ms from `fromUs` (the first movement, see noise.js; the pull start if not known).
 * Impulse = area under the curve, kg·s.
 */
export function pullMetrics(samples, startUs, endUs, fromUs = startUs) {
  const from = indexAt(samples, startUs - PRE_US), s0 = indexAt(samples, startUs), to = indexAt(samples, endUs + 1);
  const seg = samples.slice(s0, to);
  if (seg.length < 2) return null;
  let pi = 0;
  for (let i = 1; i < seg.length; i++) if (seg[i].kg > seg[pi].kg) pi = i;
  const peak = seg[pi];
  // 20–80 %: first sample ≥ 80 % before the peak, and the rise into 20 % just before it (pre-start curve included)
  const rise = samples.slice(from, s0 + pi + 1);
  const i80 = rise.findIndex((s) => s.kg >= 0.8 * peak.kg);
  let i20 = i80;
  while (i20 > 0 && rise[i20 - 1].kg >= 0.2 * peak.kg) i20--;
  const a = rise[i20], b = rise[i80];
  const rfd2080 = b.us > a.us ? (b.kg - a.kg) / ((b.us - a.us) / 1e6) : null;
  let peakRfd = null, peakRfdUs = null;
  for (let i = 0, j = 0; i <= pi; i++) {
    while (j < seg.length && seg[j].us - seg[i].us < RFD_WINDOW_US) j++;
    if (j >= seg.length || j > pi) break; // windows end at the peak at the latest
    const r = (seg[j].kg - seg[i].kg) / ((seg[j].us - seg[i].us) / 1e6);
    if (peakRfd === null || r > peakRfd) { peakRfd = r; peakRfdUs = seg[i].us; }
  }
  const last = seg.at(-1).us, at = (us) => (us <= last ? forceAt(samples, us) : null); // not past the end, while it runs
  const f0 = forceAt(samples, fromUs), f100 = at(fromUs + 100_000), f200 = at(fromUs + 200_000);
  // time to 95 % of the peak: the top of a pull is often flat, so noise moves the exact maximum by hundreds of ms;
  // 95 % sits on the steep rise and moves by a few ms only
  let t95Us = null;
  for (let i = indexAt(samples, fromUs); i <= s0 + pi; i++) if (samples[i].kg >= 0.95 * peak.kg) { t95Us = samples[i].us; break; }
  let impulse = 0;
  for (let i = 1; i < seg.length; i++) impulse += ((seg[i].kg + seg[i - 1].kg) / 2) * ((seg[i].us - seg[i - 1].us) / 1e6);
  return {
    t20Us: a.us, t80Us: b.us, t95Us, timeTo95Ms: t95Us === null ? null : (t95Us - startUs) / 1000, rfd2080, peakRfd, peakRfdUs, f100, f200, // time to 95 % from 2 kg, as the time to peak
    rfd100: f100 === null ? null : (f100 - f0) / 0.1, rfd200: f200 === null ? null : (f200 - f0) / 0.2,
    impulse, samples: seg.length, gaps: streamQuality(seg)?.gaps ?? 0,
  };
}

/** Effective rate and gaps (intervals longer than factor × the median one). */
export function streamQuality(samples, factor = 2) {
  if (samples.length < 3) return null;
  const dt = samples.slice(1).map((s, i) => s.us - samples[i].us);
  const median = [...dt].sort((a, b) => a - b)[dt.length >> 1];
  return { samplesPerSec: (samples.length - 1) * 1e6 / (samples.at(-1).us - samples[0].us), gaps: dt.filter((d) => d > factor * median).length };
}

/**
 * Hold at load: waits for the force to stay in the band (target ± bandPercent) for confirmSec, the start dated
 * from when it entered. Then 'out' once it has been out for confirmSec (red, beep + buzz); leaving never ends it.
 */
export class BandTracker {
  constructor(targetKg, bandPercent = BAND_PERCENT, confirmSec = BAND_CONFIRM_SEC) {
    this.lowKg = targetKg * (1 - bandPercent / 100); this.highKg = targetKg * (1 + bandPercent / 100);
    this.confirmUs = confirmSec * 1e6;
    this.status = 'waiting'; this.startUs = null; this.inBandUs = 0; this.outBandUs = 0;
    this.runFrom = -1; this.lastUs = -1;
  }
  inBand(kg) { return kg >= this.lowKg && kg <= this.highKg; }
  /** Max wait over: the count starts now, in or out of the band. */
  forceStart(us) { this.startUs = this.lastUs = us; this.runFrom = -1; this.status = 'out'; this.late = true; }
  add(s) {
    const inside = this.inBand(s.kg);
    if (this.startUs === null) {
      if (!inside) this.runFrom = -1;
      else {
        if (this.runFrom < 0) this.runFrom = s.us;
        if (s.us - this.runFrom >= this.confirmUs) {
          this.startUs = this.runFrom; this.inBandUs = s.us - this.runFrom; this.status = 'in'; this.runFrom = -1; this.lastUs = s.us;
        }
      }
      return this.status;
    }
    const dt = s.us - this.lastUs;
    this.lastUs = s.us;
    if (inside) { this.inBandUs += dt; this.runFrom = -1; this.status = 'in'; }
    else {
      this.outBandUs += dt;
      if (this.runFrom < 0) this.runFrom = s.us;
      if (s.us - this.runFrom >= this.confirmUs) this.status = 'out';
    }
    return this.status;
  }
}

/** Same columns as the Crimpdeq app export. */
export function forceCsv(samples) {
  const t0 = samples[0]?.us ?? 0;
  return 'time_s,force_kg\n' + samples.map((s) => `${((s.us - t0) / 1e6).toFixed(6)},${s.kg.toFixed(3)}\n`).join('');
}
