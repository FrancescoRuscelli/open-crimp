// Open-Crimp noise and data health. Watches the samples, never changes them: every metric stays on the raw curve.
// Plan: tasks/brainstorming-noise-module.md · mockup: web/mockups/health.html. Same definitions go to Intervals (Noise.kt).
import { indexAt } from './force.js';

export const ONSET_SIGMAS = 3, ONSET_MIN_KG = 0.05;            // first movement: base + max(3σ, 0.05 kg)
export const MIN_PULL_MS = 50;                                 // shorter pulls are touches (fixtures: 4 and 20 ms vs ≥ 151 ms)
export const PRETENSION_SIGMAS = 6, PRETENSION_MIN_KG = 0.1;   // pull starting from a load, not from rest
export const SPIKE_SIGMAS = 6;                                 // positive outliers at rest: radio bursts
export const BASE_US = 300_000;
const MAD_TO_SIGMA = 1.4826;

const median = (a) => { const b = [...a].sort((x, y) => x - y), m = b.length >> 1; return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2; };

/** Median and σ from the median absolute deviation: one stray sample does not move them. */
export function robust(values) {
  if (!values.length) return null;
  const m = median(values);
  return { median: m, sigma: MAD_TO_SIGMA * median(values.map((v) => Math.abs(v - m))) };
}

/** σ from second differences: a step or a straight rise cancels out, so it measures only the fast jitter. */
function fastSigma(w) {
  const d2 = [];
  for (let i = 2; i < w.length; i++) d2.push(w[i].kg - 2 * w[i - 1].kg + w[i - 2].kg);
  return d2.length ? robust(d2).sigma / Math.sqrt(6) : null;
}

export const FOOT_SEARCH_US = 1_000_000;

/**
 * First movement of a pull that crosses 2 kg at `startUs`. Walking back, the foot of the rise is the lowest point
 * before the force was higher again (a previous pull) or 1 s back. The movement starts after the last sample at or
 * under foot + 2·max(3σ, 0.05 kg): the lowest point sits ~3σ under the rest level, so this is ≈ rest + 3σ
 * (Maffiuletti 2016), and it also works when the hand never went back to zero between pulls.
 * σ = fast jitter of the 300 ms before the start (a rise does not inflate it). `preloadKg` = force at the foot.
 */
export function firstMovement(samples, startUs) {
  const i0 = indexAt(samples, startUs), floor = indexAt(samples, startUs - FOOT_SEARCH_US);
  if (i0 >= samples.length || i0 - floor < 10) return null;
  const sigma = fastSigma(samples.slice(indexAt(samples, startUs - BASE_US), i0 + 1)) ?? 0;
  const tol = Math.max(ONSET_SIGMAS * sigma, ONSET_MIN_KG);
  let foot = i0;
  for (let i = i0 - 1; i >= floor; i--) {
    if (samples[i].kg < samples[foot].kg) foot = i;
    else if (samples[i].kg > samples[foot].kg + 2 * tol) break;
  }
  const limit = samples[foot].kg + 2 * tol;
  let j = i0;
  while (j > foot && samples[j - 1].kg > limit) j--;
  return { us: samples[j].us, sigma, preloadKg: samples[foot].kg + tol }; // + tol: from the lowest point to the rest level
}

export const isTouch = (pull) => pull.heldSec * 1000 < MIN_PULL_MS;
/** The pull started from a load (hand already pulling), not from rest: its first movement is not a clean onset. */
export const pretension = (m) => !!m && m.preloadKg > Math.max(PRETENSION_SIGMAS * m.sigma, PRETENSION_MIN_KG);

/**
 * Noise while the force changes: σ from second differences (a straight rise cancels out). Reliable at ~1000 Hz;
 * at 175 Hz the real small movements of the hand count as noise, so it reads high.
 */
export function noiseInPull(samples, fromUs, toUs) {
  const w = samples.slice(indexAt(samples, fromUs), indexAt(samples, toUs + 1));
  return w.length < 10 ? null : fastSigma(w);
}

/**
 * At rest: the median of the window is near zero and its robust σ small. Median and MAD ignore the radio spikes, so
 * a window full of +0.6 kg spikes still counts as rest (a test "all samples under 0.5 kg" would not).
 */
export const REST_MEDIAN_KG = 0.3, REST_SIGMA_KG = 0.1;
export function atRest(values) {
  const r = robust(values);
  return !!r && values.length > 5 && Math.abs(r.median) < REST_MEDIAN_KG && r.sigma < REST_SIGMA_KG ? r : null;
}

/** Share of samples above median + 6σ: the radio adds positive spikes (crimpdeq-firmware#86). */
export function spikeShare(values) {
  const r = robust(values);
  if (!r || r.sigma === 0) return 0;
  return values.filter((v) => v > r.median + SPIKE_SIGMAS * r.sigma).length / values.length;
}

/** Peak RFD over 50 ms is noise-limited below 5 × √2·σ / 0.05 s. */
export const rfdNoise = (sigma) => (Math.SQRT2 * sigma) / 0.05;

/** Rest noise measured on the fixtures: ≈0.02 kg at 175 Hz, ≈0.03 kg at 1000 Hz. */
export const expectedNoise = (rate) => 0.02 + 0.01 * Math.min(1, Math.max(0, (rate - 175) / 825));

const lin = (v, good, bad) => Math.min(1, Math.max(0, (v - bad) / (good - bad))); // 1 at good, 0 at bad, either direction

/**
 * Data health, 1 = green … 0 = red; the worst part sets it. 'grey' = not connected, 'black' = no data for over 2 s.
 * in: { connected, ageMs, typMs, rate, setRate, lostShare, noise, spikes, repaired (share fixed by the radio filter, or null) }
 */
export function health({ connected, ageMs, typMs, rate, setRate, lostShare, noise, spikes, repaired = null }) {
  if (!connected) return { state: 'grey', score: null, parts: [] };
  if (ageMs === null || ageMs > 2000) return { state: 'black', score: 0, parts: [{ name: 'Fresh', score: 0, text: ageMs === null ? 'no data' : `${(ageMs / 1000).toFixed(1)} s ago` }] };
  const parts = [
    { name: 'Fresh', score: lin(ageMs, Math.max(3 * (typMs || 1), 50), 1000), text: `${Math.round(ageMs)} ms ago` },
    { name: 'Rate', score: rate ? lin(rate / setRate, 0.95, 0.7) : 1, text: rate ? `${Math.round(rate)}/s · ${Math.round((rate / setRate) * 100)} %` : '–' },
    { name: 'Lost · last 10 s', score: lin(lostShare, 0, 0.02), text: `${(lostShare * 100).toFixed(2)} %` },
    { name: 'Noise', score: noise == null ? 1 : lin(noise / expectedNoise(setRate), 1, 3), text: noise == null ? '–' : `${noise.toFixed(3)} kg` },
    { name: 'Radio spikes', score: lin(spikes, 0, 0.005), text: repaired === null ? `${(spikes * 100).toFixed(2)} %` : `repaired ${(repaired * 100).toFixed(1)} % · left ${(spikes * 100).toFixed(2)} %` }, // the score counts what the filter left
  ];
  return { state: 'ok', score: Math.min(...parts.map((p) => p.score)), parts };
}

/** Last 60 packet bins: a second without notifications is a full-height gap, not a sparse array slot. */
export function packetBars(seconds) {
  const tail = Array.from(seconds.slice(-60));
  const max = Math.max(1, ...tail.map((b) => b?.p ?? 0));
  return tail.map((b) => {
    const gap = !b?.p || b.gap === true;
    return { fraction: gap ? 1 : b.p / max, gap };
  });
}

/** Continuous colour: red (0) → yellow → green (1). */
export const healthColor = (score) => `hsl(${Math.round(120 * score)} ${Math.round(85 - 23 * score)}% ${Math.round(48 - 6 * score)}%)`;

/** Asymmetry as Frez: (strong − weak) / weak × 100, with the stronger side; under `errorPct` it is "within error". */
export function asymmetry(left, right, errorPct = 6) {
  if (!(left > 0 && right > 0)) return null;
  const pct = ((Math.max(left, right) - Math.min(left, right)) / Math.min(left, right)) * 100;
  return { pct, stronger: right > left ? 'right' : left > right ? 'left' : null, withinError: pct < errorPct };
}
