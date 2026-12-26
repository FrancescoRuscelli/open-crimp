#!/usr/bin/env python3
"""Open-Crimp web server for the PC: the static files plus /rssi, the signal of the connected sensor (Linux/BlueZ).

  python3 serve.py           http://localhost:8741
  python3 serve.py --check   self-check of the parsers

Web Bluetooth cannot read the signal of an open connection, so the page asks here once a second. No root needed.
Every reading also goes to ~/Downloads/open-crimp-segnale.tsv (local time, dBm).
"""
import functools, http.server, json, re, subprocess, sys, time
from pathlib import Path

LOG = Path.home() / 'Downloads/open-crimp-segnale.tsv'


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


def rssi():
    h = handle(run('hcitool', '-i', 'hci0', 'con'), sensors(run('bluetoothctl', 'devices')))
    if h is None: return None
    v = dbm(run('hcitool', '-i', 'hci0', 'cmd', '0x05', '0x0005', f'0x{h & 0xff:02x}', f'0x{h >> 8:02x}'))
    if v is not None:
        with LOG.open('a') as f: f.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")}\t{v}\n')
    return v


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/rssi': return super().do_GET()
        body = json.dumps({'dbm': rssi()}).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_request(self, code='-', size='-'):
        if self.path != '/rssi': super().log_request(code, size)


def check():
    con = 'Connections:\n\t< LE 11:22:33:44:55:66 handle 64 state 1 lm CENTRAL \n\t< LE F5:32:31:37:5F:72 handle 3585 state 1 lm CENTRAL \n'
    assert sensors('Device 11:22:33:44:55:66 Mouse\nDevice F5:32:31:37:5F:72 Progressor_7125\n') == ['F5:32:31:37:5F:72']
    assert handle(con, ['F5:32:31:37:5F:72']) == 3585 and handle(con, []) is None and handle(con.replace('LE 11', 'ACL 11'), []) == 3585 and handle('', []) is None
    reply = '< HCI Command: ogf 0x05, ocf 0x0005, plen 2\n  01 0E \n> HCI Event: 0x0e plen 7\n  01 05 14 00 01 0E AC \n'
    assert dbm(reply) == -84 and dbm(reply.replace('14 00', '14 02')) is None and dbm('') is None
    print('ok')


if __name__ == '__main__':
    if '--check' in sys.argv: check()
    else: http.server.ThreadingHTTPServer(('127.0.0.1', 8741), functools.partial(Handler, directory=Path(__file__).parent)).serve_forever()
