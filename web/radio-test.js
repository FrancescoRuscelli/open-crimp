// Bench protocol, active only with ?radio-test. No settings are saved to the sensor.
const OP = 0x7c, REPLY = 0x0b, LEVELS = [0, 3, 6, 9];

export function radioTest(send, timeoutMs = 2500) {
  let pending;
  return {
    async power(dbm) {
      if (dbm !== undefined && !LEVELS.includes(dbm)) throw new Error('Scegli 0, 3, 6 o 9 dBm.');
      if (pending) throw new Error('Comando radio già in corso.');
      let timer;
      try {
        const reply = new Promise((resolve, reject) => {
          pending = { resolve, reject, dbm };
          timer = setTimeout(() => reject(new Error('Nessuna risposta radio: controlla firmware e connessione.')), timeoutMs);
        });
        const [actual] = await Promise.all([reply, Promise.resolve().then(() => dbm === undefined ? send(OP) : send(OP, dbm))]);
        return actual;
      } finally {
        clearTimeout(timer);
        pending = null;
      }
    },
    receive(view) {
      if (!view.byteLength || view.getUint8(0) !== REPLY) return false;
      if (!pending || view.byteLength !== 4 || view.getUint8(1) !== 2) return true;
      const status = view.getUint8(2), dbm = view.getUint8(3);
      if (status === 2) pending.reject(new Error('Ferma la misura prima di cambiare potenza.'));
      else if (status || !LEVELS.includes(dbm) || (pending.dbm !== undefined && dbm !== pending.dbm)) {
        pending.reject(new Error('Potenza non confermata dal controller BLE.'));
      } else pending.resolve(dbm);
      return true;
    },
    disconnect() { pending?.reject(new Error('Sensore scollegato.')); },
  };
}
