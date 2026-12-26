#!/usr/bin/env python3
"""Open-Crimp web server for the PC: the static files plus /rssi, the signal of the connected sensor (Linux/BlueZ).

  python3 serve.py           http://localhost:8741
  python3 serve.py --check   self-check of the parsers

With open-crimp-web.socket systemd holds the port, starts this when the page is opened and it leaves when unused.

Web Bluetooth cannot read the signal of an open connection, so the page asks here. No root needed.
Every reading also goes to ~/Downloads/open-crimp-segnale.tsv (local time, dBm).
"""
import collections, datetime, functools, http.server, json, os, re, socket, subprocess, sys, threading, time
from pathlib import Path

LOG = Path.home() / 'Downloads/open-crimp-segnale.tsv'
STEP_S, WINDOW_S, IDLE_S = 0.2, 60, 90  # one reading; what the page draws; stop after the page is silent this long
QUIT_S = float(os.environ.get('QUIT_S', 300))


def run(*cmd):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.TimeoutExpired): return ''


def sensors(text):
    """Addresses of the sensors in `bluetoothctl devices`."""
    return re.findall(r'^Device (\S+) (?:Progressor|Crimpdeq)', text, re.M)


def handle(text, addresses):
    """Connection handle of the sensor in `hcitool con`; if its name is unknown, the only LE link there is."""
    links = re.findall(r'LE (\S+) handle (\d+)', text)
    for a, h in links:
        if a in addresses: return int(h)
    return int(links[0][1]) if len(links) == 1 else None


def dbm(text):
    """Signal in the Read RSSI reply of `hcitool cmd`; None if the controller refused."""
    m = re.search(r'> HCI Event: 0x0e.*\n\s*((?:[0-9A-F]{2}\s+)+)', text)
    b = bytes.fromhex(m[1]) if m else b''
    if len(b) >= 7 and b[1:4] == b'\x05\x14\x00': return int.from_bytes(b[6:7], 'big', signed=True)


class Signal:
    """Reads the signal 5 times a second while the page asks for it, also with the tab in the background, where
    Chrome slows the page's timers down to one a minute."""
    def __init__(self):
        self.points = collections.deque(maxlen=int(WINDOW_S / STEP_S))  # (time, dBm)
        self.asked = 0.0
        self.wake = threading.Event()
        threading.Thread(target=self.loop, daemon=True).start()

    def last_minute(self):
        self.asked = time.time()
        self.wake.set()
        return [[round(t - self.asked, 2), v] for t, v in list(self.points) if t > self.asked - WINDOW_S]

    def loop(self):
        link, looked = None, 0.0
        while True:
            now = time.time()
            if now - self.asked > IDLE_S: self.wake.clear(); self.wake.wait(); continue
            if now - looked > 2: link, looked = handle(run('hcitool', '-i', 'hci0', 'con'), sensors(run('bluetoothctl', 'devices'))), now
            v = None if link is None else dbm(run('hcitool', '-i', 'hci0', 'cmd', '0x05', '0x0005', f'0x{link & 0xff:02x}', f'0x{link >> 8:02x}'))
            if v is None: looked = min(looked, now - 1.5)  # link gone or new: look again soon
            else:
                self.points.append((now, v))
                with LOG.open('a') as f: f.write(f'{datetime.datetime.fromtimestamp(now).isoformat(" ", "milliseconds")}\t{v}\n')
            time.sleep(max(0, STEP_S - (time.time() - now)))


class Handler(http.server.SimpleHTTPRequestHandler):
    signal = None

    def do_GET(self):
        if self.path != '/rssi': return super().do_GET()
        body = json.dumps(self.signal.last_minute()).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_request(self, code='-', size='-'):
        if self.path != '/rssi': super().log_request(code, size)


class Server(http.server.ThreadingHTTPServer):
    """On port 8741, or on the socket systemd passes (LISTEN_FDS); then it ends after QUIT_S without a request."""
    def __init__(self, handler):
        self.passed = os.environ.get('LISTEN_FDS') == '1'
        self.used = time.monotonic()
        super().__init__(('127.0.0.1', 8741), handler, bind_and_activate=not self.passed)
        if self.passed: self.socket.close(); self.socket = socket.socket(fileno=3)

    def process_request(self, request, address):
        self.used = time.monotonic()
        super().process_request(request, address)

    def service_actions(self):  # every 0.5 s in serve_forever
        if self.passed and time.monotonic() - self.used > QUIT_S: sys.exit()


def check():
    con = 'Connections:\n\t< LE 11:22:33:44:55:66 handle 64 state 1 lm CENTRAL \n\t< LE F5:32:31:37:5F:72 handle 3585 state 1 lm CENTRAL \n'
    assert sensors('Device 11:22:33:44:55:66 Mouse\nDevice F5:32:31:37:5F:72 Progressor_7125\n') == ['F5:32:31:37:5F:72']
    assert handle(con, ['F5:32:31:37:5F:72']) == 3585 and handle(con, []) is None and handle(con.replace('LE 11', 'ACL 11'), []) == 3585 and handle('', []) is None
    reply = '< HCI Command: ogf 0x05, ocf 0x0005, plen 2\n  01 0E \n> HCI Event: 0x0e plen 7\n  01 05 14 00 01 0E AC \n'
    assert dbm(reply) == -84 and dbm(reply.replace('14 00', '14 02')) is None and dbm('') is None
    print('ok')


if __name__ == '__main__':
    if '--check' in sys.argv: check()
    else:
        Handler.signal = Signal()
        Server(functools.partial(Handler, directory=Path(__file__).parent)).serve_forever()
