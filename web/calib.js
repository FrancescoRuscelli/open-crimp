// Calibration with known weights. The Crimpdeq v4.1 firmware does the work: it averages the raw reading for
// 1.25 s, fits the line through the points, rejects points that do not make sense, and keeps it all in its flash.
// This module only builds the commands, reads the details it sends back (response 0x0A) and words the outcome.
// Protocol: crimpdeq-firmware v4.1.0, calibration/README.md ("BLE").

export const CAL = { addPoint: 0x69, reset: 0x74, remove: 0x78, details: 0x79 };
export const DETAIL = 0x0a;

/** Add point: the load hanging now, in kg (f32 LE). */
export const addPointBytes = (kg) => [CAL.addPoint, ...new Uint8Array(Float32Array.of(kg).buffer)];

/** One 0x0A notification (DataView: code, length, kind, payload) → one detail. */
export function parseDetail(v) {
  const u = (o) => v.getUint8(o), f = (o) => v.getFloat32(o, true), kind = u(2);
  switch (kind) {
    case 0: return { kind, version: u(3), model: u(5), count: u(6), fitted: !!(u(7) & 1), pending: u(8), lastOp: u(9), disposition: u(10), error: u(11) };
    case 1: return { kind, model: u(3), coefficients: [f(4), f(8), f(12), f(16)] };
    case 2: return { kind, referenceRaw: f(3), scale: f(7), xMin: f(11), xMax: f(15) };
    case 3: return { kind, rmsKg: f(3), maxAbsKg: f(7), loadMinKg: f(11), loadMaxKg: f(15) };
    case 4: return { kind, tareLoadKg: f(3), zeroShift: f(7) };
    case 5: return { kind, index: u(3), raw: f(4), kg: f(8), fittedKg: f(12) };
    case 6: return { kind, count: u(3) };
    default: return { kind };
  }
}

/** Collects the details of one 0x79 answer; add() returns the whole calibration at the end (kind 6), else null. */
export class Details {
  cal = { points: [] };
  add(d) {
    if (d.kind === 0) this.cal = { points: [], ...d };
    else if (d.kind === 1) this.cal.curve = d;
    else if (d.kind === 3) this.cal.fit = d;
    else if (d.kind === 5) this.cal.points.push(d);
    else if (d.kind === 6) { const c = this.cal; this.cal = { points: [] }; return c; }
    return null;
  }
}

/** g per raw count of a linear calibration (NaN for the others). */
export const factor = (c) => (c.curve?.model === 0 ? c.curve.coefficients[0] : NaN);
export const FACTORY_FACTOR = 0.109;

// The firmware's error codes (calibration/src/lib.rs, Error) in plain words.
const WHY = {
  1: 'add a known weight to finish',
  2: 'it is the same load as another point (within 2 %): add a different weight',
  6: 'for this weight the reading changed far too little or far too much. Is the weight really hanging on the sensor, and is the number right?',
  7: 'this weight does not fit the line of the others (over 50 % off). Check the number you typed',
  8: 'more weight gave a lower reading. Check the number, and that the weight was hanging',
  9: 'a value is not a number',
  10: 'the points do not make a line (the same reading for different weights)',
  12: 'the sensor holds 20 points: remove one first',
  13: 'that point no longer exists',
  14: 'the sensor could not measure: try again',
};
const why = (code) => WHY[code] ?? `error ${code}`;

/** What the last command did: {kind: 'ok' | 'pending' | 'bad', text} or null when there was none. */
export function outcome(c) {
  if (!c.lastOp) return null;
  if (c.disposition === 2) return { kind: 'bad', text: `Rejected: ${why(c.error)}.` };
  if (c.disposition === 1) return { kind: 'pending', text: `Stored: ${why(c.error)}. Until then the previous calibration stays in use.` };
  const done = { [CAL.addPoint]: 'Point added', [CAL.remove]: 'Point removed', [CAL.reset]: 'Back to the factory calibration' }[c.lastOp] ?? 'Done';
  return { kind: 'ok', text: `${done}.` };
}

/** Short state for the header and the panel. */
export function summary(c) {
  if (!c.fitted) return c.count ? `${c.count} point${c.count > 1 ? 's' : ''} stored · not calibrated yet` : 'factory default · readings not in real kg';
  const max = c.fit?.maxAbsKg, top = c.fit?.loadMaxKg;
  return `calibrated · ${c.count} points · up to ${+top.toFixed(1)} kg${Number.isFinite(max) ? ` · max error ${max.toFixed(2)} kg` : ''}`;
}
