# Open-Crimp web · PC

Same screen as *Force* in Intervals, for Chrome or Edge on a PC: connect, tare, sample rate, live force with the last 15 s,
pulls (peak, time to peak from 2 kg, average, held), **Hold at load** (target ± band, waits up to *max wait*, green in the band,
red + beep out of it), **Link & data** (packets and samples received, lost (estimated from gaps in the sensor clock), rate, intervals, noise at rest), a **pull detail** (live with *Follow live*, or any pull from the table: RFD 20–80 %, peak RFD over 50 ms, RFD and force at 100/200 ms, impulse) and CSV export (`time_s,force_kg`, like the Crimpdeq app). Same definitions as `intervals/opencrimp`.

## Start

```sh
python3 -m http.server 8741 -b 127.0.0.1 -d ~/open-crimp/web
```

Open **http://localhost:8741** in Chrome. Web Bluetooth needs `localhost` or https (not `file://`); on Linux enable
`chrome://flags/#enable-web-bluetooth`. The sensor takes **one connection at a time**: close the Crimpdeq app first.
Values are **uncalibrated** until calibrated with known weights.

## Test

```sh
node --test web/force.test.mjs
```

Runs the maths on two real recordings (`fixtures/`, 175 and 1000 SPS) with the same expected values as Intervals.
