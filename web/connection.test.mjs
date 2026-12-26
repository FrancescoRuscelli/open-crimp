import test from 'node:test';
import assert from 'node:assert/strict';
import { LinkWatch, fullCsv, connectionSvg, signalNow, smooth, dBm } from './connection.js';

// packets of 30 samples, 1 ms apart; packet i arrives 10 ms after its last sample, plus delay(i); lost packets never arrive
function run(packets, { lost = () => false, delay = () => 0 } = {}) {
  const w = new LinkWatch();
  for (let i = 0; i < packets; i++) if (!lost(i)) w.add(Array.from({ length: 30 }, (_, j) => 1000 * (30 * i + j)), 5000 + 30 * i + 29 + 10 + delay(i), 1000);
  return { w, now: 5000 + 30 * packets + 10 };
}

test('connection: a clean link loses nothing and is not late', () => {
  const { w, now } = run(1000), q = w.window(now, 60);
  assert.equal(w.received, 30000); assert.equal(q.n, 0); assert.equal(q.share, 1); assert.ok(q.late < 40, `${q.late}`);
  assert.equal(w.verdict(now).state, 'ok');
  assert.equal(w.verdict(now + 3000).state, 'lost'); // silence
  w.stop(now); assert.equal(w.verdict(now + 3000).state, 'idle');
});

test('connection: lost packets are counted, at the time they were measured', () => {
  const { w, now } = run(1000, { lost: (i) => i >= 900 && i < 910 });
  assert.deepEqual([w.lost, w.holes.length], [300, 1]);
  assert.ok(Math.abs(w.at(w.holes[0].a) - (5000 + 27000 + 10)) < 5);
  const q = w.window(now, 10);
  assert.ok(Math.abs(q.share - 0.97) < 0.002, `${q.share}`);
  assert.equal(w.verdict(now).text, 'Losing data: 3 % in the last 10 s');
  assert.equal(w.window(now, 1).n, 0);
});

test('connection: late but complete is not lost', () => {
  const { w, now } = run(1000, { delay: (i) => (i >= 900 && i < 930 ? 30 * (930 - i) : 0) }); // 0.9 s stuck, then all at once
  assert.equal(w.lost, 0);
  assert.ok(Math.abs(w.window(now, 10).late - 900) < 5);
  assert.equal(w.verdict(now).state, 'late');
});

test('export: force, signal, delay and losses of every sample', () => {
  const { w } = run(4, { lost: (i) => i === 2, delay: (i) => (i === 3 ? 50 : 0) });
  const s = [0, 1, 3].flatMap((i) => Array.from({ length: 30 }, (_, j) => ({ us: 1000 * (30 * i + j), kg: 1.5 })));
  const t = w.at(0), rows = fullCsv(s, w, [[t - 100, -70], [t + 35, -72]], { side: () => 'L' }).trim().split('\n');
  assert.equal(rows.length, 91);
  assert.equal(rows[0], 'time_s,force_kg,signal_dbm,delay_ms,lost_before,side');
  assert.equal(rows[1], '0.000000,1.500,-70,0,0,L');
  assert.equal(rows[37], '0.036000,1.500,-72,0,0,L');
  assert.equal(rows[61], '0.090000,1.500,-72,50,30,L');
  assert.equal(rows[62], '0.091000,1.500,-72,50,0,L');
  assert.ok(fullCsv(s, w, []).includes('0.000000,1.500,,0,0\n'));
});

test('signal: median now, one stray reading does not move the line, a pause breaks it, no NaN', () => {
  assert.equal(signalNow([[-5, -90], [-1, -60], [-0.5, -62], [0, -61]]), -61);
  assert.equal(signalNow([[-5, -60]]), null);
  assert.equal(dBm(-72), '−72 dBm');
  const p = Array.from({ length: 50 }, (_, i) => [-20 + i / 5, i === 25 ? -95 : -70]).concat([[-1, -70], [0, -70]]);
  assert.ok(smooth(p).every(([, v]) => v === -70));
  const { w, now } = run(1000, { lost: (i) => i === 500 });
  for (const thin of [false, true]) {
    const svg = connectionSvg(p, w, { now, seconds: 60, width: 1000, cursor: 700, thin });
    assert.equal(svg.match(/<path d="(M[^"]*)" fill="none"/)[1].match(/M/g).length, 2);
    for (const s of [svg, connectionSvg([], null, { now, seconds: 300, width: 400, cursor: 200, thin }), connectionSvg([], new LinkWatch(), { now, seconds: 60, width: 400, thin })]) assert.ok(!/NaN|undefined|Infinity/.test(s));
  }
});
