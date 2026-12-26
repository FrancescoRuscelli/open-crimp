# Open-Crimp web · PC

Same screen as *Force* in Intervals, for Chrome or Edge on a PC: connect, tare, sample rate, live force with the last 15 s,
pulls (peak, time to peak from 2 kg, average, held), **Hold at load** (target ± band, waits up to *max wait*, green in the band,
red + beep out of it), **Link & data** (packets and samples received, lost (estimated from gaps in the sensor clock), rate, intervals, noise at rest), a **pull detail** (live with *Follow live*, or any pull from the table: RFD 20–80 %, peak RFD over 50 ms, RFD and force at 100/200 ms, impulse) and CSV export (`time_s,force_kg`, like the Crimpdeq app). `noise.js` is a separate module that only watches the data: first movement, touches under 50 ms, pre-load, noise at rest and during a pull, radio spikes, the **data health dot** (green … red, black = no data), left/right asymmetry. **Calibrate** (`calib.js`): zero, then as many known weights as you like; the Crimpdeq v4.1 firmware averages, fits the line, rejects nonsense and stores it, so every app reads real kg; the table shows what each weight reads now. **Zoom** on the chart (while recording the zoomed view keeps following live; dragged back it pauses) and on the pull detail: scroll = zoom around the pointer, Shift + scroll = kg only, drag = move, double-click = back; zoomed in, the kg scale fits what is visible and each sample gets a dot. `despike.js`: **radio spike filter**, on by default (menu *Filter*): removes only upward stretches under 6 ms and over 0.2 kg, drawn in grey; export is always raw. **Time to 95 % of the peak** next to the time to peak (the top is often flat, 95 % is on the steep rise). Rate **Auto** (Hold at load 175 Hz, pulls 1000 Hz) or any fixed rate; side optional (— · L · R). Same definitions as `intervals/opencrimp`.

## Start

```sh
# once: from then on opening the page starts the server, and it leaves after 5 minutes unused
cp ~/open-crimp/web/open-crimp-web.{socket,service} ~/.config/systemd/user/ && systemctl --user daemon-reload && systemctl --user enable --now open-crimp-web.socket
# or by hand
python3 ~/open-crimp/web/serve.py
```

Open **http://localhost:8741** in Chrome. Web Bluetooth needs `localhost` or https (not `file://`); on Linux enable
`chrome://flags/#enable-web-bluetooth`. The sensor takes **one connection at a time** and stops advertising while connected: close the Crimpdeq app first. If Connect does not find it, an old link is still open: `bluetoothctl disconnect F5:32:31:37:5F:72` (your sensor's address from `bluetoothctl devices`), or switch Bluetooth off and on.
`serve.py` also gives the page the **Bluetooth signal** in dBm, 5 readings a second (Linux only, no root), drawn in *Connection* (`connection.js`) over the delay and the data received / lost on the same time axis: whether the link is good is told by the data, not by a dBm threshold, and logs it to `~/Downloads/open-crimp-segnale.tsv`; with any other static server the page works, without the signal.
Values are **uncalibrated** until calibrated with known weights.

## Test

```sh
node --test web/*.test.mjs
python3 web/serve.py --check
```

Runs the maths on two real recordings (`fixtures/`, 175 and 1000 SPS) with the same expected values as Intervals.
