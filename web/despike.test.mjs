// node --test web/despike.test.mjs   (radio spike filter; fixtures: two clean recordings, one with radio spikes)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PullTracker, pullMetrics } from './force.js';
import { atRest, isTouch, firstMovement, expectedNoise } from './noise.js';
import { despike, Despiker, spikeWindow } from './despike.js';

const csv = (name) => readFileSync(new URL(`fixtures/${name}`, import.meta.url), 'utf8').trim().split('\n').slice(1)
  .map((l) => { const [t, kg] = l.split(','); return { us: Math.round(Number(t) * 1e6), kg: Math.fround(Number(kg)) }; });
const count = (a) => a.reduce((n, v) => n + v, 0);
const pullsOf = (s) => { const t = new PullTracker(); s.forEach((x) => t.add(x)); t.finish(); return t.pulls.filter((p) => !isTouch(p)); };
const metrics = (s) => pullsOf(s).map((p) => { const fm = firstMovement(s, p.startUs); return { p, m: pullMetrics(s, p.startUs, p.endUs, fm?.us ?? p.startUs) }; });
// share of samples over median + 6σ in the 1 s windows at rest
function spikes(s) {
  let tot = 0, sp = 0;
  for (let a = 0; a < s.length; ) {
    let b = a; while (b < s.length && s[b].us < s[a].us + 1e6) b++;
    const w = s.slice(a, b).map((x) => x.kg), r = atRest(w);
    if (r) { tot += w.length; sp += w.filter((v) => v > r.median + 6 * r.sigma).length; }
    a = b;
  }
  return sp / tot;
}

test('window: 6 ms + 1 sample', () => { assert.equal(spikeWindow(1000), 7); assert.equal(spikeWindow(175), 3); });

test('clean recordings: (almost) nothing touched, every pull identical', () => {
  for (const [name, rate, most] of [['crimpdeq-1000sps.csv', 1000, 1], ['crimpdeq-175sps.csv', 175, 0]]) {
    const s = csv(name), d = despike(s, rate, expectedNoise(rate));
    assert.ok(count(d.repaired) <= most, `${name}: ${count(d.repaired)} repaired`);
    const a = metrics(s), b = metrics(d.clean);
    assert.equal(a.length, b.length);
    a.forEach((x, i) => {
      assert.equal(b[i].p.peakKg, x.p.peakKg);
      assert.equal(b[i].p.timeToPeakMs, x.p.timeToPeakMs);
      assert.equal(b[i].m.rfd200, x.m.rfd200);
      assert.equal(b[i].m.timeTo95Ms, x.m.timeTo95Ms);
    });
  }
});

test('real radio spikes: 2.2 % → under 0.3 %', () => {
  const s = csv('spikes-1000sps.csv'), d = despike(s, 1000, expectedNoise(1000));
  assert.ok(spikes(s) > 0.02);
  assert.ok(spikes(d.clean) < 0.003, `left ${spikes(d.clean)}`);
});

test('spikes injected on real pulls: metrics back to the clean ones', () => {
  const s = csv('crimpdeq-1000sps.csv'), inj = s.map((x) => ({ ...x }));
  let seed = 9; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const shapes = [[0.24, 0.59, 0.42, 0.1], [0.51, 0.49], [0.3, 0.58, 0.29], [0.35], [0.2, 0.64]]; // seen on 23/12
  for (let i = 50, k = 0; i < inj.length - 5; i += 30 + (rnd() < 0.3 ? 30 : 0)) shapes[k++ % shapes.length].forEach((h, j) => { inj[i + j].kg += h; });
  const a = metrics(s), raw = metrics(inj), b = metrics(despike(inj, 1000, expectedNoise(1000)).clean);
  assert.equal(b.length, a.length);
  const worst = (m, f) => Math.max(...a.map((x, i) => Math.abs(f(m[i]) - f(x))));
  assert.ok(worst(raw, (x) => x.p.peakKg) > 0.5); // the damage without the filter
  assert.ok(worst(b, (x) => x.p.peakKg) <= 0.02);
  assert.ok(worst(b, (x) => x.m.rfd200) <= 2);
  assert.ok(Math.max(...a.map((x, i) => Math.abs(b[i].m.impulse - x.m.impulse) / x.m.impulse)) <= 0.005);
  assert.ok(worst(b, (x) => x.m.timeTo95Ms) <= 20, `95 %: ${worst(b, (x) => x.m.timeTo95Ms)} ms`);
  assert.ok(worst(raw, (x) => x.p.timeToPeakMs) > 500); // the time to the very top moves a lot with spikes
});

test('live = offline, whatever the packet sizes', () => {
  const s = csv('spikes-1000sps.csv').slice(0, 6000), off = despike(s, 1000, expectedNoise(1000));
  const live = new Despiker(1000, expectedNoise(1000)), out = [];
  let seed = 3;
  for (let i = 0; i < s.length; ) { const n = 1 + ((seed = (seed * 48271) % 2147483647) % 40); out.push(...live.push(s.slice(i, i + n))); i += n; }
  out.push(...live.flush());
  assert.equal(out.length, s.length);
  out.forEach((x, i) => { assert.equal(x.kg, off.clean[i].kg); assert.equal(x.repaired, !!off.repaired[i]); assert.equal(x.raw, s[i].kg); });
});
