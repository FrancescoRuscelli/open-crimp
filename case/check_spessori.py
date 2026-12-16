#!/usr/bin/env python3
"""Spessori minimi dei pezzi da stampare.

Taglia ogni pezzo a fette (ogni 0,2 mm) lungo Z, X e Y. In ogni fetta toglie e rimette r mm di bordo
(apertura morfologica): quello che sparisce è più sottile di 2·r. Lungo Z (come lo slicer) con r = 0,38:
pareti sotto ~0,76 mm = meno di due passate di un ugello da 0,4. Lungo X e Y con r = 0,3: pelli e ripiani
sotto 0,6 mm = meno di tre strati da 0,2.

Uso:   python3 case/check_spessori.py file.stl [altri.stl]   (STL esportati con part="base", "deck", "lid", "rondelle")
Serve: pip install manifold3d numpy (es. in un venv: python3 -m venv ~/.venvs/open-crimp)
Limiti: guarda solo fette piane; spigoli vivi e raccordi danno piccoli residui, filtrati per area (MIN_AREA).
Le pelli volute (0,4 mm sopra i LED, rondelle da 0,5) compaiono: vanno lette, non corrette.
"""
import sys
from pathlib import Path
import manifold3d as m3
sys.path.insert(0, str(Path(__file__).parent))
from check_vincoli import load

STEP = 0.2
MIN_AREA = 0.15   # mm²: sotto è il residuo degli spigoli


def thin_regions(man, r):
    lo, hi = man.bounding_box()[2], man.bounding_box()[5]
    out = []
    z = lo + STEP / 2
    while z < hi:
        cs = man.slice(z)
        if cs.area() > 0:
            opened = cs.offset(-r, m3.JoinType.Round, 2.0, 24).offset(r, m3.JoinType.Round, 2.0, 24)
            for part in (cs - opened).decompose():
                if part.area() > MIN_AREA:
                    b = part.bounds()
                    out.append((round(z, 2), b, part.area()))
        z += STEP
    return out


def merge(regs):
    """Unisce le fette vicine con la stessa zona: una riga per difetto."""
    groups = []
    for z, b, a in regs:
        for g in groups:
            gb = g["b"]
            if z - g["z1"] <= STEP * 1.5 and b[0] < gb[2] + 0.5 and b[2] > gb[0] - 0.5 and b[1] < gb[3] + 0.5 and b[3] > gb[1] - 0.5:
                g["z1"] = z; g["b"] = (min(gb[0], b[0]), min(gb[1], b[1]), max(gb[2], b[2]), max(gb[3], b[3])); g["a"] = max(g["a"], a)
                break
        else:
            groups.append(dict(z0=z, z1=z, b=b, a=a))
    return groups


# per ogni direzione: rotazione che la porta su Z, raggio, e come rimappare (x, y, z della fetta) in coordinate del pezzo
DIRS = [
    ("Z (pareti, come lo slicer)", (0, 0, 0), 0.38, lambda u, v, w: (u, v, w)),
    ("X (ripiani e pelli)", (0, 90, 0), 0.3, lambda u, v, w: (-w, v, u)),
    ("Y (ripiani e pelli)", (90, 0, 0), 0.3, lambda u, v, w: (u, w, -v)),
]

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    total = 0
    for f in sys.argv[1:]:
        man = load(f)
        print(f"\n== {Path(f).name}")
        for name, rot, r, back in DIRS:
            groups = merge(thin_regions(man.rotate(rot), r))
            if rot != (0, 0, 0):   # lungo X e Y: una fetta sola è il bordo di una superficie curva, non una pelle
                groups = [g for g in groups if g["z1"] - g["z0"] >= STEP]
            total += len(groups)
            print(f"  {name}: sotto {2 * r:.2f} mm -> {len(groups)} zone")
            for g in groups:
                b = g["b"]
                p0 = back(b[0], b[1], g["z0"]); p1 = back(b[2], b[3], g["z1"])
                c = [round((p + q) / 2, 1) for p, q in zip(p0, p1)]
                size = [round(abs(p - q), 1) for p, q in zip(p0, p1)]
                print(f"     centro {c}  estensione {size}  area max fetta {g['a']:.2f} mm²")
    print(f"\nzone segnalate: {total}")
