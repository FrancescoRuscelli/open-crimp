// node --test web/force.test.mjs   (same cases as Intervals' opencrimp ForceTest.kt)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { decode, Stream, pullStats, PullTracker, streamQuality, BandTracker, forceCsv, pullMetrics, forceAt } from './force.js';

const csv = (name) => readFileSync(new URL(`fixtures/${name}`, import.meta.url), 'utf8').trim().split('\n').slice(1)
  .map((l) => { const [t, kg] = l.split(','); return { us: Math.round(Number(t) * 1e6), kg: Math.fround(Number(kg)) }; });
const between = (s, a, b) => s.filter((x) => x.us >= a * 1e6 && x.us <= b * 1e6);
const near = (a, b, eps) => assert.ok(Math.abs(a - b) <= eps, `${a} ≉ ${b}`);

test('real recording at 175 SPS', () => {
  const s = csv('crimpdeq-175sps.csv');
  assert.equal(s.length, 5248);
  const q = streamQuality(s);
  near(q.samplesPerSec, 171.7, 0.05);
  assert.equal(q.gaps, 0);
  const p = pullStats(between(s, 17.5, 20));
  assert.equal(p.peakKg, Math.fround(10.462));
  near(p.timeToPeakMs, 1199.9, 0.1);
});

test('real recording at 1000 SPS', () => {
  const s = csv('crimpdeq-1000sps.csv');
  assert.equal(s.length, 32490);
  const q = streamQuality(s);
  near(q.samplesPerSec, 980.4, 0.05);
  assert.equal(q.gaps, 0);
  const p = pullStats(between(s, 7.5, 8.7));
  assert.equal(p.peakKg, Math.fround(7.353));
  near(p.timeToPeakMs, 579.3, 0.1);
  // live tracker over the whole recording: the same pull, among the others
  const t = new PullTracker();
  s.forEach((x) => t.add(x));
  t.finish();
  assert.ok(t.pulls.some((x) => x.peakKg === p.peakKg && x.startUs === p.startUs));
});

test('explosive metrics on a 20 kg/s ramp', () => {
  // 1 ms steps: rest 200 ms, ramp 0 → 10 kg in 500 ms, hold 500 ms, off
  const s = Array.from({ length: 1600 }, (_, i) => ({ us: i * 1000, kg: i < 200 ? 0 : i < 700 ? (i - 200) * 0.02 : i < 1200 ? 10 : 0 }));
  const p = pullStats(s);
  assert.equal(p.startUs, 300_000);
  assert.equal(p.endUs, 1_199_000);
  assert.equal(p.timeToPeakMs, 400);
  const m = pullMetrics(s, p.startUs, p.endUs);
  near(m.rfd2080, 20, 1e-9);
  near(m.peakRfd, 20, 1e-6);
  near(m.f100, 4, 1e-9);
  near(m.f200, 6, 1e-9);
  near(m.rfd100, 20, 1e-9);
  near(m.rfd200, 20, 1e-9);
  near(m.impulse, 2.4 + 10 * 0.499, 1e-9);
  assert.equal(m.t95Us, 675_000); // 9.5 kg on the 20 kg/s ramp
  assert.equal(m.timeTo95Ms, 375);
  assert.equal(m.samples, 900);
  assert.equal(m.gaps, 0);
  // provisional, mid-ramp: no force at 200 ms yet
  const live = pullMetrics(s, 300_000, 450_000);
  near(live.f100, 4, 1e-9);
  assert.equal(live.f200, null);
  assert.equal(forceAt(s, 300_500), 2.01);
});

test('explosive metrics on the real 1000 SPS pull', () => {
  const s = csv('crimpdeq-1000sps.csv');
  const p = pullStats(between(s, 7.5, 8.7));
  const m = pullMetrics(s, p.startUs, p.endUs);
  for (const k of ['rfd2080', 'peakRfd', 'f100', 'f200', 'impulse']) assert.ok(Number.isFinite(m[k]) && m[k] > 0, k);
  assert.ok(m.peakRfd >= m.rfd2080);
  assert.equal(m.gaps, 0);
});

test('a pull ends after the release', () => {
  const kg = [...Array(100).fill(0), ...Array(300).fill(10), ...Array(100).fill(1), ...Array(300).fill(8), ...Array(400).fill(0)];
  const p = pullStats(kg.map((v, i) => ({ us: i * 1000, kg: v })));
  assert.equal(p.startUs, 100_000);
  assert.equal(p.endUs, 799_000);
  assert.equal(p.timeToPeakMs, 0);
  near(p.averageKg, (300 * 10 + 100 * 1 + 300 * 8) / 700, 1e-9);
  assert.equal(pullStats(Array.from({ length: 10 }, (_, i) => ({ us: i * 1000, kg: 1.9 }))), null);
});

test('hold at load starts in the band and never ends', () => {
  const at = (i, kg) => ({ us: i * 10_000, kg });
  const t = new BandTracker(20);
  [10, 19.5, 22, 22].forEach((kg, i) => assert.equal(t.add(at(i, kg)), 'waiting'));
  for (let i = 4; i <= 34; i++) t.add(at(i, 20));
  assert.equal(t.startUs, 40_000);
  assert.equal(t.status, 'in');
  for (let i = 35; i <= 55; i++) t.add(at(i, 17));
  assert.equal(t.status, 'in');
  for (let i = 56; i <= 65; i++) t.add(at(i, 17));
  assert.equal(t.status, 'out');
  t.add(at(66, 20.5));
  assert.equal(t.status, 'in');
  assert.equal(t.inBandUs, 310_000);
  assert.equal(t.outBandUs, 310_000);
});

test('stream unwraps the clock and drops repeats; decode rejects bad packets', () => {
  const packet = (...s) => {
    const v = new DataView(new ArrayBuffer(2 + 8 * s.length));
    v.setUint8(0, 1); v.setUint8(1, 8 * s.length);
    s.forEach(([kg, us], i) => { v.setFloat32(2 + 8 * i, kg, true); v.setUint32(6 + 8 * i, us, true); });
    return v;
  };
  const st = new Stream();
  assert.deepEqual(st.add(decode(packet([1, 0xFFFF_FC18], [2, 0xFFFF_FFF0])).samples).map((x) => x.us), [0xFFFF_FC18, 0xFFFF_FFF0]);
  assert.deepEqual(st.add(decode(packet([2, 0xFFFF_FFF0], [3, 1004])).samples).map((x) => x.us), [2 ** 32 + 1004]);
  assert.equal(st.dropped, 1);
  assert.equal(decode(new DataView(Uint8Array.of(1, 8, 0).buffer)), null);
  assert.deepEqual(decode(new DataView(Uint8Array.of(7, 2, 0xE8, 3).buffer)), { rate: 1000 });
  assert.deepEqual(decode(new DataView(Uint8Array.of(9, 0).buffer)), {});
  assert.equal(decode(new DataView(Uint8Array.of(1, 8, 0, 0, 0xC0, 0x7F, 0, 0, 0, 0).buffer)), null);
});

test('csv keeps the Crimpdeq columns', () => {
  assert.equal(forceCsv([{ us: 5000, kg: 0.01 }, { us: 6020, kg: 2.5 }]), 'time_s,force_kg\n0.000000,0.010\n0.001020,2.500\n');
});
