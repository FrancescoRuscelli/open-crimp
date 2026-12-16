#!/usr/bin/env python3
"""Stima geometrica del gioco, non una prova di resistenza né di ritenzione reale.

I controlli check / check_pezzi / check_montaggio / check_fili verificano solo che niente si compenetri:
un pezzo libero di muoversi li supera tutti. Qui ogni pezzo viene spostato in ±X ±Y ±Z e si misura
dopo quanti mm urta qualcosa (scatola, piano, rondelle, spugne, altri pezzi). La spugna conta come fermo
solo dopo altri 0,3 mm di schiacciamento. Si provano anche rotazioni attorno a punti campione.
Muove un pezzo alla volta, tenendo fermi gli altri. La ricerca dell'angolo presume che il contatto
persista fino a fine corsa. Non simula attrito, elasticità, clip o movimenti combinati.

Uso:   python3 case/check_vincoli.py case/open-crimp.scad [altri .scad]
Serve: openscad nel PATH, pip install manifold3d numpy (es. venv ~/.venvs/open-crimp)
Esito: traslazioni in mm di gioco; rotazioni in mm di spostamento del punto più lontano quando il pezzo urta.
"LIBERO" = nessun urto entro 2 mm o 6°. Oltre 0,5 mm (traslazioni) o 1 mm (rotazioni) va corretto, o giustificato in REVISIONE.md.
"""
import os, re, subprocess, sys, tempfile
from itertools import product
from math import radians, sin
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import manifold3d as m3

NAMES = ["batteria", "SuperMini", "TP4056", "ADS1220", "interruttore", "cella", "filtro"]
DIRS = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}
STEPS = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0]
ANGLE_MAX = 6.0     # gradi
MAX_GAP = 0.5        # soglia di segnalazione per le traslazioni, non tolleranza garantita
MAX_ROT = 1.0        # soglia per lo spostamento all'ingombro dovuto a una rotazione
FOAM_GIVE = 0.3      # ipotesi di corsa residua della spugna, da verificare fisicamente
VOL_EPS = 0.02       # mm³: sotto questo è solo contatto


def render(scad, out, **defs):
    args = ["openscad", "-o", out]
    for extra in os.environ.get("VINCOLI_DEFS", "").split(";"):   # es. VINCOLI_DEFS='lat_x=0;press=[]' per confronti
        if extra.strip():
            args += ["-D", extra.strip()]
    for k, v in defs.items():
        args += ["-D", f"{k}={v}"]
    r = subprocess.run(args + [scad], capture_output=True, text=True, timeout=180)
    if defs.get('vc') == 6 and 'Current top level object is empty.' in r.stderr:
        return None  # filtro assente nelle varianti senza filtro
    if r.returncode or 'ERROR:' in r.stderr or not Path(out).is_file():
        raise RuntimeError(f'{scad} {defs}: esportazione fallita\n{r.stderr}')
    return load(out)


def load(stl):
    data = Path(stl).read_bytes()
    n = int.from_bytes(data[80:84], "little") if len(data) >= 84 else -1
    if len(data) == 84 + 50 * n:   # STL binario
        rec = np.frombuffer(data, dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), count=n, offset=84)
        v = rec["v"].reshape(-1, 3).astype(np.float64)
    else:                          # STL testuale
        v = np.array(re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data.decode()), dtype=np.float64)
    q = np.round(v / 1e-4).astype(np.int64)
    uniq, idx = np.unique(q, axis=0, return_inverse=True)
    tri = idx.reshape(-1, 3).astype(np.uint32)
    tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
    mesh = m3.Mesh(vert_properties=(uniq * 1e-4).astype(np.float32), tri_verts=tri)
    man = m3.Manifold(mesh)
    if man.status() != m3.Error.NoError:
        raise RuntimeError(f"{stl}: mesh non chiusa ({man.status()})")
    return man


def check(scad):
    jobs = {"case": dict(part='"rigidi"'), "foam": dict(part='"spugne"')}
    jobs.update({i: dict(part='"comp"', vc=i) for i in range(len(NAMES))})
    with tempfile.TemporaryDirectory(prefix="vincoli_") as tmp, ThreadPoolExecutor(max_workers=4) as ex:
        meshes = dict(zip(jobs, ex.map(lambda k: render(scad, f"{tmp}/{k}.stl", **jobs[k]), jobs)))
    parts = {i: meshes[i] for i in range(len(NAMES)) if meshes[i] is not None}
    # Spugna: approssimata come battuta rigida solo dopo FOAM_GIVE mm di ulteriore corsa.
    case = meshes["case"] + meshes["foam"].translate((0, 0, FOAM_GIVE))
    print(f"\n== {os.path.basename(scad)}   (traslazioni: gioco; rotazioni: spostamento del punto più lontano; mm)")
    print(f"{'pezzo':13}" + "".join(f"{d:>8}" for d in DIRS) + " |" + "".join(f"{'r' + s + a:>8}" for a in "XYZ" for s in "+-"))
    bad = []
    for i, p in parts.items():
        stop = case
        for j, q in parts.items():
            if j != i:
                stop = stop + q
        v0 = (p ^ stop).volume()
        if v0 > VOL_EPS:
            bad.append(f"{NAMES[i]}: compenetrazione a riposo ({v0:.2f} mm³)")
        row = []
        for dname, d in DIRS.items():
            gap = None
            for s in STEPS:
                if (p.translate((d[0] * s, d[1] * s, d[2] * s)) ^ stop).volume() - v0 > VOL_EPS:
                    gap = s
                    break
            row.append("LIBERO" if gap is None else f"≤{gap:g}")
            if gap is None or gap > MAX_GAP:
                bad.append(f"{NAMES[i]} {dname}: " + ("libero" if gap is None else f"gioco fino a {gap:g} mm"))
        # rotazioni: per ogni asse e verso, il perno peggiore (quello attorno a cui il pezzo gira di più)
        lo, hi = p.bounding_box()[:3], p.bounding_box()[3:]
        c = [(a + b) / 2 for a, b in zip(lo, hi)]
        # perni: centro, centri delle facce e punti medi degli spigoli dell'ingombro
        # (una scheda appoggiata con il bordo alla parete gira attorno a un suo spigolo)
        pivots = []
        for i3 in product((0, 1, 2), repeat=3):
            if sum(k == 1 for k in i3) >= 1:
                pivots.append(tuple([lo[a], c[a], hi[a]][k] for a, k in enumerate(i3)))
        rrow = []
        for ax, an in enumerate("XYZ"):
            for sg in (1, -1):
                worst, worst_mm = 0.0, 0.0
                for pv in pivots:
                    def hits(a):
                        r = [0, 0, 0]; r[ax] = sg * a
                        moved = p.translate(tuple(-x for x in pv)).rotate(tuple(r)).translate(pv)
                        return (moved ^ stop).volume() - v0 > VOL_EPS
                    if not hits(ANGLE_MAX):
                        blocked = None
                    else:   # bisezione: angolo al quale il pezzo comincia a urtare
                        a0, a1 = 0.0, ANGLE_MAX
                        for _ in range(9):
                            am = (a0 + a1) / 2
                            a0, a1 = (a0, am) if hits(am) else (am, a1)
                        blocked = a1
                    rad = sum(max(abs(lo[k] - pv[k]), abs(hi[k] - pv[k])) ** 2
                              for k in range(3) if k != ax) ** 0.5
                    mm = 99 if blocked is None else 2 * rad * sin(radians(blocked) / 2)
                    if mm > worst_mm:
                        worst, worst_mm = (99 if blocked is None else blocked), mm
                    if worst == 99:
                        break
                rrow.append("LIBERO" if worst == 99 else f"{worst_mm:.1f}mm")
                if worst_mm > MAX_ROT:
                    bad.append(f"{NAMES[i]} rotazione {'+' if sg > 0 else '-'}{an}: " + ("libera" if worst == 99 else f"un punto si sposta di {worst_mm:.1f} mm ({worst:.1f}°)"))
        print(f"{NAMES[i]:13}" + "".join(f"{x:>8}" for x in row) + " |" + "".join(f"{x:>8}" for x in rrow)
              + (f"   (compenetrazione a riposo {v0:.2f} mm³)" if v0 > VOL_EPS else ""))
    return bad


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"Uso: {sys.argv[0]} file.scad [altri.scad]")
    all_bad = {f: check(f) for f in sys.argv[1:]}
    print()
    for f, bad in all_bad.items():
        print(f"{os.path.basename(f)}: " + ("nei limiti del modello (traslazioni ≤ 0,5 mm, rotazioni ≤ 1 mm all’ingombro)" if not bad else "DA SISTEMARE: " + "; ".join(bad)))
    sys.exit(1 if any(all_bad.values()) else 0)
