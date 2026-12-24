// node --test web/calib.test.mjs   (calibration details as the Crimpdeq v4.1 firmware sends them, wire.rs)
import test from 'node:test';
import assert from 'node:assert/strict';
import { addPointBytes, parseDetail, Details, outcome, summary, factor, CAL } from './calib.js';

// a 0x0A notification: code, length, kind, then bytes and little-endian f32 values, as wire.rs `put`
function detail(kind, bytes = [], values = []) {
  const v = new DataView(new ArrayBuffer(3 + bytes.length + 4 * values.length));
  v.setUint8(0, 0x0a); v.setUint8(1, 1 + bytes.length + 4 * values.length); v.setUint8(2, kind);
  bytes.forEach((b, i) => v.setUint8(3 + i, b));
  values.forEach((x, i) => v.setFloat32(3 + bytes.length + 4 * i, x, true));
  return v;
}
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-4, `${a} ≉ ${b}`);

test('add point: 0x69 and the kg as f32', () => {
  const b = addPointBytes(20);
  assert.equal(b[0], 0x69);
  assert.equal(new DataView(Uint8Array.from(b.slice(1)).buffer).getFloat32(0, true), 20);
});

test('a whole answer: info, curve, fit, points, end', () => {
  const d = new Details();
  const seq = [
    detail(0, [1, 7, 0, 2, 1, 0, CAL.addPoint, 0, 0]),
    detail(1, [0], [0.2446, 0, NaN, NaN]),
    detail(2, [], [-12410, 81780, 0, 1]),
    detail(3, [], [0.012, 0.02, 0, 20]),
    detail(4, [], [0, 0]),
    detail(5, [0], [-12410, 0, 0]),
    detail(5, [1], [-94190, 20, 19.98]),
  ];
  for (const v of seq) assert.equal(d.add(parseDetail(v)), null);
  const c = d.add(parseDetail(detail(6, [2])));
  assert.equal(c.count, 2);
  assert.ok(c.fitted);
  close(factor(c), 0.2446);
  assert.equal(c.points.length, 2);
  close(c.points[1].fittedKg, 19.98);
  assert.deepEqual(outcome(c), { kind: 'ok', text: 'Point added.' });
  assert.equal(summary(c), 'calibrated · 2 points · up to 20 kg · max error 0.02 kg');
});

test('outcomes in plain words', () => {
  const pending = { lastOp: CAL.addPoint, disposition: 1, error: 1, count: 1, fitted: false };
  assert.equal(outcome(pending).kind, 'pending');
  assert.match(outcome(pending).text, /add a known weight/);
  assert.equal(summary(pending), '1 point stored · not calibrated yet');
  const bad = { lastOp: CAL.addPoint, disposition: 2, error: 6 };
  assert.equal(outcome(bad).kind, 'bad');
  assert.match(outcome(bad).text, /really hanging/);
  assert.equal(outcome({ lastOp: 0 }), null);
  assert.equal(summary({ count: 0, fitted: false }), 'factory default · readings not in real kg');
});
