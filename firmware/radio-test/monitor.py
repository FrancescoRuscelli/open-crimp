#!/usr/bin/env python3
"""Monitor del collegamento Open-Crimp, sempre acceso (Linux/BlueZ).

  sudo python3 monitor.py            finché non premi Ctrl+C; scrivi una nota + Invio per segnare un momento
  python3 monitor.py --replay FILE   rilegge una traccia btsnoop già salvata

Scrive in ~/Downloads/open-crimp-monitor-*/: eventi.log, stato.tsv (una riga al secondo), pc.btsnoop.
btmon registra tutto il traffico Bluetooth del PC, non solo il sensore.
"""
import collections, os, pwd, re, select, signal, statistics, struct, subprocess, sys, time
from pathlib import Path

ADDR = 'F5:32:31:37:5F:72'
EPOCH = 0x00dcddb30f2f8000  # btsnoop → epoca Unix, in µs
SLOW_S, SILENT_S, CALM_S = 0.4, 1.0, 5.0  # ritardo e silenzio che aprono una crisi; calma che la chiude
REASONS = {0x08: 'timeout: il segnale non arriva più', 0x13: 'chiuso dal sensore', 0x16: 'chiuso dal PC', 0x3e: 'connessione non riuscita'}
hms = lambda t: time.strftime('%H:%M:%S', time.localtime(t))
med = lambda v: f'{statistics.median(v):.0f}' if v else '?'


class Link:
    """Riceve i record btsnoop (feed) e l'ora (tick, circa ogni secondo); emette eventi e una riga di stato."""
    def __init__(self, event):
        self.event = event; self.handle = None; self.recording = self.stopped = False
        self.steps = collections.deque(maxlen=99); self.last = None; self.base = collections.deque(maxlen=60); self.rssi = collections.deque(maxlen=900); self.phy = '?'
        self.crisis = None; self.total = [0, 0]; self.reset_second()

    def reset_second(self): self.n = self.lost = self.gaps = 0; self.lag = 0.0; self.low = None

    def feed(self, op, t, d):
        if op == 5 and len(d) >= 15 and d[8] == 0x1b and d[11] == 1: self.samples(t, d)
        elif op == 4 and len(d) >= 12 and d[8] == 0x12 and d[11] in (0x65, 0x66) and len(d) == 12:
            if d[11] == 0x66: self.close(t)
            self.recording = d[11] == 0x65; self.stopped = not self.recording
            self.last = None; self.steps.clear(); self.base.clear(); self.event(t, 'REC', 'avviato' if self.recording else 'fermato')
        elif op == 3 and d[0] == 0x05:
            h = struct.unpack_from('<H', d, 3)[0]
            if self.handle in (None, h):
                self.close(t); self.recording = self.stopped = False; self.last = None; self.handle = None
                self.event(t, 'DISCONNESSO', f'{REASONS.get(d[5], "motivo sconosciuto")} (0x{d[5]:02x}) · RSSI ultimi 10 s {self.level(t - 10, t)} · {self.phy}', True)
        elif op == 3 and d[0] == 0x3e and d[2] in (1, 10) and d[3] == 0:
            peer = ':'.join(f'{x:02X}' for x in reversed(d[8:14]))
            if peer == ADDR: self.handle = struct.unpack_from('<H', d, 4)[0]; self.event(t, 'CONNESSO', '')
        elif op == 3 and d[0] == 0x0e and len(d) >= 9 and d[5] == 0:
            if d[3:5] == b'\x05\x14': self.rssi.append((t, struct.unpack('b', d[8:9])[0]))
            elif d[3:5] == b'\x30\x20' and len(d) >= 10: self.phy = {1: '1M', 2: '2M', 3: 'Coded'}.get(d[9], '?')

    def samples(self, t, d):
        if self.stopped: return  # coda di pacchetti dopo lo Stop
        k = d[12] // 8; us = [struct.unpack_from('<I', d, 17 + 8 * i)[0] for i in range(k)]
        if self.last and us[0] < self.last[1]: self.last = None; self.steps.clear(); self.base.clear()  # nuova registrazione
        if k > 1: self.steps.append((us[-1] - us[0]) / (k - 1))
        if self.last and self.steps:
            miss = round((us[0] - self.last[1]) / statistics.median(self.steps)) - 1
            if miss > 0: self.gaps += 1; self.lost += miss; self.total[0] += 1; self.total[1] += miss
        self.last = (t, us[-1]); self.recording = True; self.n += 1
        off = t - us[-1] / 1e6; self.low = off if self.low is None else min(self.low, off)
        self.lag = max(self.lag, off - min([*self.base, self.low]))

    def level(self, a, b):
        v = [r for t, r in self.rssi if a <= t <= b]
        return f'{med(v)} dBm (min {min(v)})' if v else 'non letto'

    def tick(self, now):
        silent = now - self.last[0] if self.recording and self.last else 0
        bad = self.lost or self.lag > SLOW_S or silent > SILENT_S; c = self.crisis
        if bad and not c:
            c = self.crisis = dict(t0=now, end=now, gaps=0, lost=0, lag=0.0)
            self.event(now, 'CRISI', f'{"campioni persi" if self.lost else "dati in ritardo"} · RSSI ora {self.level(now - 3, now)}, prima {self.level(now - 33, now - 3)} · {self.phy}', True)
        if c:
            c['gaps'] += self.gaps; c['lost'] += self.lost; c['lag'] = max(c['lag'], self.lag, silent)
            if bad: c['end'] = now
            elif now - c['end'] >= CALM_S: self.close(now)
        state = 'CRISI' if self.crisis else 'registra' if self.recording and self.last else 'fermo'
        r = [x for t, x in self.rssi if t >= now - 3]
        row = (hms(now), state, self.n, self.gaps, self.lost, round(1000 * max(self.lag, silent)), med(r), self.phy)
        if self.low is not None: self.base.append(self.low)
        self.reset_second(); return row

    def close(self, now):
        c, self.crisis = self.crisis, None
        if c: self.event(now, 'FINE CRISI', f'{c["end"] - c["t0"] + 1:.0f} s · {c["gaps"]} buchi, {c["lost"]} campioni persi · ritardo max {1000 * c["lag"]:.0f} ms · RSSI {self.level(c["t0"] - 1, c["end"])} · {self.phy}')


def records(buf):
    """Record completi in buf → [(op, t, dati)], byte consumati."""
    out, i = [], 0
    while i + 24 <= len(buf):
        _, n, flags, _, ts = struct.unpack_from('>IIIIQ', buf, i)
        if i + 24 + n > len(buf): break
        out.append((flags & 0xffff, (ts - EPOCH) / 1e6, buf[i + 24:i + 24 + n])); i += 24 + n
    return out, i


def replay(path):
    link = Link(lambda t, kind, text, loud=False: print(hms(t), kind, text)); now = None
    for op, t, d in records(Path(path).read_bytes()[16:])[0]:
        while now is not None and t >= now + 1: now += 1; link.tick(now)
        if now is None: now = t
        link.feed(op, t, d)
    link.tick(now + 1); link.close(now + 1)
    print(f'TOTALE: {link.total[0]} buchi, {link.total[1]} campioni persi'); return link.total


def main():
    if os.geteuid(): sys.exit('Serve sudo: sudo python3 ' + sys.argv[0])
    user = pwd.getpwnam(os.environ.get('SUDO_USER', 'root'))
    out = Path(user.pw_dir) / 'Downloads' / time.strftime('open-crimp-monitor-%Y%m%d-%H%M%S'); out.mkdir()
    log, stat = (out / 'eventi.log').open('w', buffering=1), (out / 'stato.tsv').open('w', buffering=1)
    stat.write('ora\tstato\tpacchetti\tbuchi\tpersi\tritardo_ms\trssi\tphy\n')

    def event(t, kind, text, loud=False):
        log.write(f'{hms(t)}\t{kind}\t{text}\n'); print(f'\r\033[K{"\a" if loud else ""}{hms(t)}  {kind}  {text}')
        if loud: subprocess.Popen(['runuser', '-u', user.pw_name, '--', 'env', f'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{user.pw_uid}/bus', 'notify-send', f'Open-Crimp: {kind}', text],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    link = Link(event); trace = out / 'pc.btsnoop'
    mon = subprocess.Popen(['btmon', '-i', '0', '-w', str(trace)], stdout=subprocess.DEVNULL, start_new_session=True)
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    print(f'Salvo in {out}\nScrivi una nota e premi Invio per segnare un momento (es. "cavo dentro"). Ctrl+C per finire.')
    pos, buf, notes = 16, b'', True
    try:
        while mon.poll() is None:
            t0 = time.time()
            con = re.search(rf'LE {ADDR} handle (\d+)', subprocess.run(['hcitool', '-i', 'hci0', 'con'], capture_output=True, text=True).stdout)
            if con:  # le risposte arrivano dentro la traccia, con la stessa ora dei pacchetti
                link.handle = int(con[1]); h = [f'{link.handle & 255:02x}', f'{link.handle >> 8:02x}']
                for cmd in (['0x05', '0x0005'], ['0x08', '0x0030']):
                    try: subprocess.run(['hcitool', '-i', 'hci0', 'cmd', *cmd, *h], capture_output=True, timeout=2)
                    except subprocess.TimeoutExpired: pass
            if trace.exists():
                with trace.open('rb') as f: f.seek(pos); new = f.read()
                pos += len(new); recs, used = records(buf + new); buf = (buf + new)[used:]
                for r in recs: link.feed(*r)
            row = link.tick(time.time()); stat.write('\t'.join(map(str, row)) + '\n')
            print(f'\r\033[K{row[0]}  {row[1] if con else "non connesso"}  RSSI {row[6]}  {row[7]}  {row[2]} pacchetti/s  persi {row[4]}  ritardo {row[5]} ms', end='', flush=True)
            wait = max(0, 1 - (time.time() - t0))
            if notes and select.select([sys.stdin], [], [], wait)[0]:
                text = sys.stdin.readline(); notes = bool(text)
                if text.strip(): event(time.time(), 'NOTA', text.strip())
            elif not notes: time.sleep(wait)
        print('\nbtmon si è fermato da solo.')
    except KeyboardInterrupt: pass
    finally:
        link.close(time.time()); mon.terminate()
        try: mon.wait(3)
        except subprocess.TimeoutExpired: mon.kill()
        for p in (out, *out.iterdir()): os.chown(p, user.pw_uid, user.pw_gid)
        print(f'\nTotale: {link.total[0]} buchi, {link.total[1]} campioni persi. Salvato in {out}')


if __name__ == '__main__':
    replay(sys.argv[2]) if sys.argv[1:2] == ['--replay'] and len(sys.argv) == 3 else main()
