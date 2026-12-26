import assert from 'node:assert/strict';
import { test } from 'node:test';
import { radioTest } from './radio-test.js';

const frame = (...bytes) => new DataView(Uint8Array.of(...bytes).buffer);

test('radio test sends get/set and requires a valid controller reply', async () => {
  const writes = [];
  const radio = radioTest((...bytes) => writes.push(bytes), 50);
  const initial = radio.power();
  radio.receive(frame(0x0b, 2, 0, 9));
  assert.equal(await initial, 9);
  const set = radio.power(0);
  assert.equal(radio.receive(frame(7, 2, 232, 3)), false);
  radio.receive(frame(0x0b, 2, 0, 0));
  assert.equal(await set, 0);
  const busy = radio.power(3);
  radio.receive(frame(0x0b, 2, 2, 3));
  await assert.rejects(busy, /Ferma la misura/);
  const mismatch = radio.power(6);
  radio.receive(frame(0x0b, 2, 0, 9));
  await assert.rejects(mismatch, /non confermata/);
  await assert.rejects(radio.power(1), /Scegli/);
  await assert.rejects(radio.power(), /Nessuna risposta/);
  const disconnected = radio.power(9);
  radio.disconnect();
  await assert.rejects(disconnected, /scollegato/);
  assert.deepEqual(writes, [[0x7c], [0x7c, 0], [0x7c, 3], [0x7c, 6], [0x7c], [0x7c, 9]]);
});
