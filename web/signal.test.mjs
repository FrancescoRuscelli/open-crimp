import test from 'node:test';
import assert from 'node:assert/strict';
import { signalNow, signalStats, signalSvg, smooth, level, dBm } from './signal.js';

test('signal: levels, stats only inside the window, median now', () => {
  assert.deepEqual([-70, -71, -80, -81].map(level), ['good', 'fair', 'fair', 'weak']);
  const p = [[-100, -99], [-20, -90], [-10, -75], [-1, -60], [-0.5, -62], [0, -61]];
  assert.deepEqual(signalStats(p, 60), { median: -62, best: -60, worst: -90, good: 60, fair: 20, weak: 20 });
  assert.equal(signalNow(p), -61);
  assert.equal(signalNow([[-5, -60]]), null);
  assert.equal(signalStats([], 60), null);
  assert.equal(dBm(-72), '−72 dBm');
});

test('signal: one stray reading does not move the bold line; a pause breaks it; no NaN', () => {
  const p = Array.from({ length: 50 }, (_, i) => [-20 + i / 5, i === 25 ? -95 : -70]).concat([[-1, -70], [0, -70]]);
  assert.ok(smooth(p).every(([, v]) => v === -70));
  const svg = signalSvg(p, { seconds: 60, width: 1000, lost: [-15], cursor: 700 });
  assert.equal(svg.match(/<path d="(M[^"]*)" fill="none"/)[1].match(/M/g).length, 2);
  for (const s of [svg, signalSvg([], { seconds: 300, width: 400 }), signalSvg(p, { seconds: 60, width: 1000, thin: true })]) assert.ok(!/NaN|undefined/.test(s));
});
