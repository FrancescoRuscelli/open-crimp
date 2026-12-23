// Open-Crimp radio spike filter. The radio adds short *upward* spikes (1–4 samples, +0.2…0.6 kg, every ~15 ms);
// a real pull rises over ≥ 50 ms. A one-sided morphological top-hat finds only upward stretches narrower than
// 6 ms; those over 0.2 kg (with their tails over 2σ) are replaced by the straight line between their neighbours.
// Everything wider — rises, falls, plateaus, the peak — is left exactly as it is. Raw samples are always kept.
// Plan and tests on real recordings: tasks/brainstorming-radio-despike.md. Same algorithm goes to Intervals.

export const SPIKE_MS = 6, SPIKE_MIN_KG = 0.2, TAIL_SIGMAS = 2;

/** Window in samples: 6 ms + 1 (7 at 1000 Hz, 3 at 175 Hz). */
export const spikeWindow = (rate) => Math.ceil((SPIKE_MS * rate) / 1000) + 1;

/**
 * Offline: `samples` [{us, kg}] → { clean, repaired } (repaired[i] = 1 where the value was replaced).
 * sigma = rest noise (expectedNoise(rate) from noise.js is fine), only for the tails.
 */
export function despike(samples, rate, sigma) {
  const N = samples.length, W = spikeWindow(rate), x = samples.map((s) => s.kg);
  const ero = new Float64Array(N).fill(Infinity), r = new Float64Array(N), bad = new Uint8Array(N);
  // opening = max over windows of (min over W): removes upward bumps narrower than W, keeps the rest
  for (let j = 0; j + W <= N; j++) { let m = Infinity; for (let k = j; k < j + W; k++) if (x[k] < m) m = x[k]; ero[j] = m; }
  for (let i = 0; i < N; i++) {
    let m = -Infinity;
    for (let j = Math.max(0, i - W + 1); j <= i; j++) if (ero[j] !== Infinity && ero[j] > m) m = ero[j];
    r[i] = m === -Infinity ? 0 : x[i] - m; // the last W − 1 samples have no full window yet: left alone
  }
  const tail = TAIL_SIGMAS * sigma;
  for (let i = 0; i < N; i++) {
    if (bad[i] || r[i] <= SPIKE_MIN_KG) continue;
    let a = i, b = i; // the tails, at most W samples each side (on a noisy plateau the residual is often over 2σ)
    while (a > Math.max(0, i - W) && r[a - 1] > tail) a--;
    while (b < Math.min(N - 1, i + W) && r[b + 1] > tail) b++;
    for (let k = a; k <= b; k++) bad[k] = 1;
  }
  const clean = samples.map((s) => ({ us: s.us, kg: s.kg }));
  for (let i = 0; i < N; i++) {
    if (!bad[i]) continue;
    let e = i; while (e < N && bad[e]) e++;
    const L = i - 1, R = e;
    for (let k = i; k < e; k++) {
      clean[k].kg = L >= 0 && R < N ? x[L] + ((x[R] - x[L]) * (samples[k].us - samples[L].us)) / (samples[R].us - samples[L].us) : x[L >= 0 ? L : R];
    }
    i = e - 1;
  }
  return { clean, repaired: bad };
}

/**
 * Live: the same filter on a stream. Samples come out 2W late (14 ms at 1000 Hz), each exactly as the offline
 * `despike` of the whole recording would give it: every block is filtered with 3W samples of context around it.
 */
export class Despiker {
  constructor(rate, sigma) { this.rate = rate; this.sigma = sigma; this.W = spikeWindow(rate); this.raw = []; this.done = 0; }
  /** Raw samples in → [{us, kg, raw, repaired}] that are final now. */
  push(list) { this.raw.push(...list); return this.#emit(this.raw.length - 2 * this.W); }
  /** End of the recording: the rest. */
  flush() { return this.#emit(this.raw.length); }
  #emit(upTo) {
    if (upTo <= this.done) return [];
    const from = Math.max(0, this.done - 3 * this.W), seg = this.raw.slice(from, Math.min(this.raw.length, upTo + 3 * this.W));
    const { clean, repaired } = despike(seg, this.rate, this.sigma), out = [];
    for (let i = this.done; i < upTo; i++) out.push({ us: clean[i - from].us, kg: clean[i - from].kg, raw: this.raw[i].kg, repaired: !!repaired[i - from] });
    this.done = upTo;
    return out;
  }
}
