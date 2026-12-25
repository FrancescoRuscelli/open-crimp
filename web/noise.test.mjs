// node --test web/noise.test.mjs   (cases for noise.js; same fixtures as force.test.mjs)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PullTracker, pullMetrics } from './force.js';
import { atRest, robust, firstMovement, isTouch, pretension, noiseInPull, spikeShare, health, healthColor, asymmetry, rfdNoise, packetBars } from './noise.js';

const csv = (name) => readFileSync(new URL(`fixtures/${name}`, import.meta.url), 'utf8').trim().split('\n').slice(1)
  .map((l) => { const [t, kg] = l.split(','); return { us: Math.round(Number(t) * 1e6), kg: Math.fround(Number(kg)) }; });
const pulls = (s) => { const t = new PullTracker(); s.forEach((x) => t.add(x)); t.finish(); return t.pulls; };
// deterministic noise (LCG + Box-Muller): same values on every run
const noise = (seed) => {
  const r = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32; }; // mulberry32
  return () => Math.sqrt(-2 * Math.log(r() || 1e-12)) * Math.cos(2 * Math.PI * r());
};

test('rest noise of the real recordings', () => {
  for (const [name, lo, hi] of [['crimpdeq-175sps.csv', 0.014, 0.024], ['crimpdeq-1000sps.csv', 0.026, 0.033]]) {
    const s = csv(name), end = s.at(-1).us;
    for (const from of [0, end - 1e6]) {
      const r = robust(s.filter((x) => x.us >= from && x.us < from + 1e6).map((x) => x.kg));
      assert.ok(r.sigma > lo && r.sigma < hi, `${name} σ ${r.sigma}`);
      assert.equal(spikeShare(s.filter((x) => x.us >= from && x.us < from + 1e6).map((x) => x.kg)), 0);
    }
  }
});

test('touches: only the 4 and 20 ms pulls, onset before every real one', () => {
  for (const [name, touches, total] of [['crimpdeq-175sps.csv', 0, 9], ['crimpdeq-1000sps.csv', 2, 15]]) {
    const s = csv(name), p = pulls(s);
    assert.equal(p.length, total);
    assert.equal(p.filter(isTouch).length, touches, name);
    for (const x of p.filter((y) => !isTouch(y))) {
      const o = firstMovement(s, x.startUs).us;
      assert.ok(o <= x.startUs && o >= x.startUs - 1_000_000, `${name} onset ${o} vs ${x.startUs}`);
    }
  }
});

test('onset on a noisy 20 kg/s ramp, and RFD from it', () => {
  const n = noise(7);
  // 1 ms steps, rest σ 0.03 kg, ramp from 200 ms
  const s = Array.from({ length: 1200 }, (_, i) => ({ us: i * 1000, kg: (i < 200 ? 0 : Math.min(10, (i - 200) * 0.02)) + 0.03 * n() }));
  const p = pulls(s)[0], fm = firstMovement(s, p.startUs), o = fm.us;
  assert.ok(Math.abs(fm.sigma - 0.03) < 0.008, `σ ${fm.sigma}`);
  assert.ok(o >= 200_000 && o <= 212_000, `onset ${o}`); // ≈ rest + 3σ ≈ 0.09 kg, ~4.5 ms into the ramp
  assert.equal(pretension(fm), false);
  const m = pullMetrics(s, p.startUs, p.endUs, o);
  assert.ok(Math.abs(m.rfd100 - 20) < 1.5 && Math.abs(m.rfd200 - 20) < 1, `${m.rfd100} ${m.rfd200}`);
  assert.ok(Math.abs(noiseInPull(s, p.startUs, p.endUs) - 0.03) < 0.008); // the rise cancels out
  assert.ok(rfdNoise(0.03) > 0.8 && rfdNoise(0.03) < 0.9);
});

test('pretension: a pull starting from 1 kg already held', () => {
  const n = noise(5);
  const s = Array.from({ length: 1500 }, (_, i) => ({ us: i * 1000, kg: (i < 300 ? 0 : i < 900 ? 1 : Math.min(10, 1 + (i - 900) * 0.02)) + 0.03 * n() }));
  const p = pulls(s)[0], fm = firstMovement(s, p.startUs);
  assert.equal(pretension(fm), true);
  assert.ok(fm.us >= 900_000 && fm.us <= 915_000, `onset ${fm.us}`); // the final rise, not the step to 1 kg
  assert.ok(Math.abs(fm.preloadKg - 1) < 0.1);
});

test('rest is still rest with radio spikes in it; a pull is not', () => {
  const n = noise(11);
  const spiky = Array.from({ length: 1000 }, (_, i) => 0.03 * n() + (i % 30 < 2 ? 0.6 : 0)); // 6.7 % of samples at +0.6 kg
  assert.ok(atRest(spiky));
  assert.ok(spikeShare(spiky) > 0.05);
  assert.equal(atRest(Array.from({ length: 1000 }, (_, i) => (i < 500 ? 0 : 8))), null);
});

test('radio spikes: +0.9 kg every 15 ms are seen', () => {
  const n = noise(3);
  const v = Array.from({ length: 3000 }, (_, i) => 0.03 * n() + (i % 15 === 0 ? 0.9 : 0));
  assert.ok(spikeShare(v) > 0.05);
});

test('health: worst part wins, grey and black states, continuous colour', () => {
  const ok = { connected: true, ageMs: 3, typMs: 1, rate: 980, setRate: 1000, lostShare: 0, noise: 0.03, spikes: 0 };
  assert.equal(health(ok).score, 1);
  assert.equal(health({ ...ok, connected: false }).state, 'grey');
  assert.equal(health({ ...ok, ageMs: 2500 }).state, 'black');
  const h = health({ ...ok, lostShare: 0.01 });
  assert.ok(Math.abs(h.score - 0.5) < 1e-9);
  assert.equal(h.parts.find((p) => p.score === h.score).name, 'Lost · last 10 s');
  assert.ok(Math.abs(health({ ...ok, rate: 800 }).score - 0.4) < 1e-9); // 80 % of the set rate
  assert.equal(healthColor(1), 'hsl(120 62% 42%)');
  assert.equal(healthColor(0), 'hsl(0 85% 48%)');
});

test('packet strip handles a second with no notifications', () => {
  const seconds = [{ p: 40 }];
  seconds[2] = { p: 10 };
  seconds[3] = { p: 5, gap: true };
  assert.deepEqual(packetBars(seconds), [
    { fraction: 1, gap: false }, { fraction: 1, gap: true },
    { fraction: 0.25, gap: false }, { fraction: 1, gap: true },
  ]);
  assert.equal(packetBars(new Array(75)).length, 60);
  assert.deepEqual(packetBars([]), []);
});

test('asymmetry as Frez', () => {
  const a = asymmetry(26, 31.2);
  assert.ok(Math.abs(a.pct - 20) < 1e-9);
  assert.equal(a.stronger, 'right');
  assert.equal(a.withinError, false);
  assert.equal(asymmetry(19, 18.4).withinError, true);
  assert.equal(asymmetry(0, 3), null);
});
