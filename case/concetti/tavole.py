#!/usr/bin/env python3
"""Tavole complete della rosa (tasks/brainstorming-scocche-30-concetti.md, risposte dell'utente).

python3 case/concetti/tavole.py  ->  case/concetti/tavole/NN.png (+ 3d/NN*.png, NN.scad)

Stessi pezzi e stesse regole di genera.py; in più: una sola USB-C esterna (carica, TP4056), USB dati della SuperMini
interna, tre finestrelle LED cieche, vista di testa con la presa, sezione lungo l'asse, quote e distinta.
Cella ancora PRESUNTA (crimpdeq-case): le quote diventano vere quando la WH-C100 è misurata.
"""
import copy, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
import genera as G
from genera import part, font, COL, extents, antenna, dist_box, in_slot, EYE_X, SLOT_R

OUT = Path(__file__).parent / 'tavole'
CW, CH = 2860, 1880
BG = (250, 250, 248, 255)


class T:
    """Una tavola: viste piane con origine e assi propri (mm -> px)."""
    def __init__(s, S):
        s.S = S; s.im = Image.new('RGBA', (CW, CH), BG); s.new()
        s.views = {}

    def new(s): s.ov = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.ov)
    def flush(s): s.im = Image.alpha_composite(s.im, s.ov); s.new()
    def P(s, v, a, b): o = s.views[v]; return (o[0] + a * s.S, o[1] - b * s.S)

    def rect(s, v, a0, b0, a1, b1, st, r=0, w=2):
        fill, line = COL[st] if isinstance(st, str) else st
        p0, p1 = s.P(v, a0, b1), s.P(v, a1, b0)
        bx = [min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1])]
        s.d.rounded_rectangle(bx, radius=max(0, min(r * s.S, (bx[2] - bx[0]) / 2 - .1, (bx[3] - bx[1]) / 2 - .1)), fill=fill, outline=line, width=w)

    def ell(s, v, a, b, ra, rb, st, w=2):
        fill, line = COL[st] if isinstance(st, str) else st
        c = s.P(v, a, b); s.d.ellipse([c[0] - ra * s.S, c[1] - rb * s.S, c[0] + ra * s.S, c[1] + rb * s.S], fill=fill, outline=line, width=w)

    def poly(s, v, pts, st):
        fill, line = COL[st]; s.d.polygon([s.P(v, a, b) for a, b in pts], fill=fill, outline=line, width=2)

    def text(s, xy, t, size=19, b=False, col=(25, 30, 40), anchor='la'): s.d.text(xy, t, fill=col, font=font(size, b), anchor=anchor)

    def dim(s, v, a0, a1, at, horiz=True, label=None, col=(25, 30, 40), side=1):
        p0, p1 = (s.P(v, a0, at), s.P(v, a1, at)) if horiz else (s.P(v, at, a0), s.P(v, at, a1))
        s.d.line([p0, p1], fill=col, width=2)
        for p in (p0, p1): s.d.line([(p[0], p[1] - 7), (p[0], p[1] + 7)] if horiz else [(p[0] - 7, p[1]), (p[0] + 7, p[1])], fill=col, width=2)
        t = label or f'{abs(a1 - a0):.1f}'.rstrip('0').rstrip('.')
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        if horiz: s.text((m[0], m[1] - 6 if side > 0 else m[1] + 8), t, 18, True, col, 'ms' if side > 0 else 'ma')
        else: s.text((m[0] + 10, m[1]), t, 18, True, col, 'lm')

    def wrap(s, x, y, t, w, size=18, col=(55, 62, 72), b=False):
        f = font(size, b); line = ''
        for word in t.split():
            cand = (line + ' ' + word).strip()
            if f.getlength(cand) > w and line: s.text((x, y), line, size, b, col); y += int(size * 1.35); line = word
            else: line = cand
        if line: s.text((x, y), line, size, b, col); y += int(size * 1.35)
        return y


def shell_views(g):
    """Contorni di un guscio nelle viste: top (x,y), side (x,z), end (y,z), BB (x,z a y=0), AA (y,z a x=0)."""
    t = g['t']
    if t == 'box':
        x0, x1, y0, y1, z0, z1 = g['v']
        R = {'top': ('r', x0, y0, x1, y1, g['r']), 'side': ('r', x0, z0, x1, z1, 2), 'end': ('r', y0, z0, y1, z1, 2)}
        if y0 <= 0 <= y1: R['BB'] = ('r', x0, z0, x1, z1, 2)
        if x0 <= 0 <= x1: R['AA'] = ('r', y0, z0, y1, z1, 2)
    elif t == 'tube':
        x0, x1, yc, zc, Rr = g['v']
        R = {'top': ('r', x0, yc - Rr, x1, yc + Rr, 3), 'side': ('r', x0, zc - Rr, x1, zc + Rr, 3), 'end': ('e', yc, zc, Rr, Rr), 'BB': ('r', x0, zc - Rr, x1, zc + Rr, 3), 'AA': ('e', yc, zc, Rr, Rr)}
    elif t == 'disc':
        xc, yc, Rr, z0, z1 = g['v']
        R = {'top': ('e', xc, yc, Rr, Rr), 'side': ('r', xc - Rr, z0, xc + Rr, z1, 4), 'end': ('r', yc - Rr, z0, yc + Rr, z1, 4), 'BB': ('r', xc - Rr, z0, xc + Rr, z1, 4), 'AA': ('r', yc - Rr, z0, yc + Rr, z1, 4)}
    elif t == 'oval':
        xc, yc, rx, ry, z0, z1 = g['v']; h = (z1 - z0) / 2
        R = {'top': ('e', xc, yc, rx, ry), 'side': ('r', xc - rx, z0, xc + rx, z1, h), 'end': ('r', yc - ry, z0, yc + ry, z1, h), 'BB': ('r', xc - rx, z0, xc + rx, z1, h), 'AA': ('r', yc - ry, z0, yc + ry, z1, h)}
    else:
        R = {}
        for v, k in (('top', 'top'), ('side', 'side'), ('end', 'sec'), ('BB', 'side'), ('AA', 'sec')):
            if g[k]: R[v] = ('p', g[k] if isinstance(g[k][0][0], (tuple, list)) else [g[k]])
    return R


def draw_shape(t, v, sh, st):
    if sh[0] == 'r': t.rect(v, *sh[1:5], st, sh[5])
    elif sh[0] == 'e': t.ell(v, *sh[1:5], st)
    else:
        for q in sh[1]: t.poly(v, q, st)


def tavola(n, c, letter):
    ex = extents(c); x0, x1, y0, y1, z0, z1 = ex
    L, W, H = x1 - x0, y1 - y0, z1 - z0
    S = min(6.5, 1700 / (L + W + 150), 1640 / (W + 2 * H + 120))
    t = T(S)
    # riga 1: alto | testa ; riga 2: lato | A-A ; riga 3: B-B
    r1 = 190 + (y1 + 16) * S; xa = 80 + (24 - x0) * S; xb = xa + (x1 + 40) * S + (60 - y0) * S
    t.views['top'] = (xa, r1); t.views['end'] = (xb, 190 + (z1 + 10) * S + (W - H) / 2 * S)
    r2 = r1 + (-y0 + 28) * S + 70 + z1 * S
    t.views['side'] = (xa, r2); t.views['AA'] = (xb, r2)
    r3 = r2 + (-z0 + 16) * S + 80 + z1 * S
    t.views['BB'] = (xa, r3)
    # titolo
    t.text((60, 28), f'{n:02d}{letter} · {c["name"]} · TAVOLA', 44, True)
    t.text((62, 88), 'Rosa dopo le specifiche · una sola USB-C esterna (carica), USB dati della SuperMini interna · 3 finestrelle LED cieche · cella WH-C100 PRESUNTA 80 × 40 × 4, da misurare', 19, False, (90, 96, 106))
    heads = {'top': ('VISTA DALL’ALTO', x0, y1 + 12), 'side': ('VISTA LATERALE da −Y', x0, z1 + 6), 'end': ('VISTA DI TESTA da +X (faccia della USB-C)', y0, z1 + 9),
             'BB': ('SEZIONE B-B a y = 0 (lungo l’asse, attraverso gli occhielli)', x0, z1 + 6), 'AA': ('SEZIONE A-A a x = 0 (attraverso gli estensimetri)', y0, z1 + 6)}
    for v, (h, a, b) in heads.items():
        p = t.P(v, a, b); t.text((p[0], p[1] - 34), h, 19, True, (70, 78, 90))
    # gusci, con fessure a U
    for g in c['shell']:
        for v, sh in shell_views(g).items(): draw_shape(t, v, sh, g['st'])
    for sgn in (-1, 1):
        t.ell('top', sgn * EYE_X, 0, SLOT_R, SLOT_R, (BG, BG), 1); t.rect('top', min(sgn * EYE_X, sgn * 99), -SLOT_R, max(sgn * EYE_X, sgn * 99), SLOT_R, (BG, BG), 0, 1)
        t.rect('BB', sgn * (EYE_X - SLOT_R), z0 - 1, sgn * 99, z1 + 1, (BG, BG), 0, 1)
    if x1 > EYE_X - SLOT_R: t.rect('end', -SLOT_R, z0 - 1, SLOT_R, z1 + 1, (BG, BG), 0, 1)
    t.flush()
    # cella
    t.rect('top', -40, -20, 40, 20, 'cell', 1.5)
    for x in (-20, 20):
        for y in (-20, 20): t.ell('top', x, y, 3, 3, (BG, (80, 85, 90)))
    for x in (-EYE_X, EYE_X): t.ell('top', x, 0, 8.5, 8.5, (BG, (80, 85, 90)))
    t.rect('side', -40, 0, 40, 4, 'cell'); t.rect('side', -7, -2.5, 7, 0, 'gauge')
    t.rect('end', -20, 0, 20, 4, 'cell'); t.rect('end', -14.8, -2.5, 6.2, 0, 'gauge')
    for a, b in ((-40, -34), (-17, 17), (34, 40)): t.rect('BB', a, 0, b, 4, 'cell')
    t.rect('BB', -7, -2.5, 7, 0, 'gauge')
    t.rect('AA', -20, 0, 20, 4, 'cell'); t.rect('AA', -14.8, -2.5, 6.2, 0, 'gauge')
    # parti
    ext_port = None
    for p in c['parts']:
        x, y, z, dx, dy, dz = p['b']; st = 'bat' if p['k'] == 'bat6' else p['k']
        t.rect('top', x, y, x + dx, y + dy, st, .6); t.rect('side', x, z, x + dx, z + dz, st, .6); t.rect('end', y, z, y + dy, z + dz, st, .6)
        if y <= 0 <= y + dy: t.rect('BB', x, z, x + dx, z + dz, st, .6)
        if x <= 0 <= x + dx: t.rect('AA', y, z, y + dy, z + dz, st, .6)
        if dx * dy > 200: t.text(t.P('top', x + dx / 2, y + dy / 2), G.NAMES[p['k']], 17, True, (255, 255, 255), 'mm')
        u = p.get('usb')
        if u and p['k'] in ('sm', 'tp'):
            out = 1.9 if p['k'] == 'sm' else 1.0; uz = z + dz - 3.3
            if u == '+x': bx = (x + dx - 7.35 + out, y + dy / 2 - 4.5, 7.35, 9)
            elif u == '-x': bx = (x - out, y + dy / 2 - 4.5, 7.35, 9)
            elif u == '+y': bx = (x + dx / 2 - 4.5, y + dy - 7.35 + out, 9, 7.35)
            else: bx = (x + dx / 2 - 4.5, y - out, 9, 7.35)
            t.rect('top', bx[0], bx[1], bx[0] + bx[2], bx[1] + bx[3], 'conn', .5)
            if p['k'] == 'tp' and u == '+x':
                ext_port = (y + dy / 2, uz + 1.63, x + dx + out)
                t.rect('end', y + dy / 2 - 4.47, uz, y + dy / 2 + 4.47, uz + 3.26, ((40, 40, 45, 255), (0, 0, 0)), 1.6)
    # LED
    for (lx, ly, nm) in c.get('leds', []):
        t.ell('top', lx, ly, 1.6, 1.6, ((255, 220, 60, 255), (150, 110, 0)))
    # fili, antenna, forza
    ads = [p for p in c['parts'] if p['k'] == 'ads']; ads_d = None
    if ads:
        x, y, z, dx, dy, dz = ads[0]['b']; tg = (min(max(0, x), x + dx), min(max(-20, y), y + dy), z)
        ads_d = dist_box(G.EXIT, (x, x + dx, y, y + dy, z, z + dz))
        t.d.line([t.P('top', 0, -14.8), t.P('top', tg[0], tg[1])], fill=(235, 120, 20), width=5)
    sm = [p for p in c['parts'] if p['k'] == 'sm' and p.get('usb')]; ant_d = None
    if sm:
        a = antenna(sm[0]); ant_d = c.get('ant_note', (dist_box(a, (-40, 40, -20, 20, 0, 4)),))[0]
        for v, (pa, pb) in (('top', (a[0], a[1])), ('side', (a[0], a[2])), ('end', (a[1], a[2]))):
            G.Sheet.dline(t, t.P(v, pa - 15, pb), t.P(v, pa - 15, pb), (40, 150, 220)) if False else None
            cc = t.P(v, pa, pb); r = 15 * S
            for i in range(0, 48, 2):
                import math
                a0, a1 = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
                t.d.line([(cc[0] + r * math.cos(a0), cc[1] + r * math.sin(a0)), (cc[0] + r * math.cos(a1), cc[1] + r * math.sin(a1))], fill=(40, 150, 220), width=3)
            t.ell(v, pa, pb, 1.6, 1.6, ((40, 150, 220, 255), (40, 150, 220)))
    for sgn in (-1, 1):
        for v, zz in (('top', 0), ('side', 2), ('BB', 2)):
            p0, p1 = t.P(v, sgn * EYE_X, zz), t.P(v, sgn * ((x1 if sgn > 0 else -x0) + 4), zz)
            t.d.line([p0, p1], fill=(20, 150, 60), width=5)
    for kind, pts in (('fix', c.get('fix', [])), ('float', c.get('float', []))):
        for (x, y) in pts:
            p = t.P('top', x, y)
            if kind == 'fix': t.d.polygon([(p[0], p[1] - 10), (p[0] - 9, p[1] + 7), (p[0] + 9, p[1] + 7)], fill=(20, 30, 40))
            else: t.d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], outline=(20, 30, 40), width=3)
    # quote
    t.dim('top', x0, x1, y1 + 7, True, f'L {L:.0f}'); t.dim('top', y0, y1, x1 + 9, False, f'W {W:.0f}')
    t.dim('top', -EYE_X, EYE_X, y0 - 7, True, '51 occhielli', side=-1)
    t.dim('top', -SLOT_R, SLOT_R, x1 + 22, False, 'fessura 22')
    t.dim('top', -20, 20, y0 - 15, True, 'tacche a ±20', side=-1)
    t.dim('side', z0, z1, x1 + 9, False, f'H {H:.0f}')
    t.dim('end', y0, y1, z0 - 6, True, f'{W:.0f}', side=-1); t.dim('end', -SLOT_R, SLOT_R, z1 + 5, True, 'fessura 22')
    if ext_port:
        py, pz, px = ext_port
        t.dim('end', y0, py, z0 - 15, True, f'centro USB-C a {py - y0:.1f} dal fianco', side=-1)
        t.dim('end', z0, pz, y1 + 6, False, f'a {pz - z0:.1f} dal fondo')
    t.dim('BB', EYE_X - SLOT_R, -(EYE_X - SLOT_R), z0 - 6, True, '29 tra le fessure', side=-1)
    t.dim('AA', -20, 20, z0 - 6, True, 'cella 40', side=-1)
    if c.get('gap'): t.text(t.P('AA', 0, z0 - 16), c['gap'], 16, True, (20, 110, 60), 'mm')
    t.flush()
    # colonna 3: 3D e testo
    dr = ImageDraw.Draw(t.im); x3 = 1880
    dr.line([(x3 - 25, 130), (x3 - 25, CH - 90)], fill=(215, 218, 224), width=2)
    for suf, lab, y3, hh in (('', 'VISTA 3D · davanti (−Y)', 140, 420), ('b', 'VISTA 3D · dietro', 600, 420)):
        p3 = OUT / '3d' / f'{n:02d}{letter}{suf}.png'
        if p3.exists():
            im3 = Image.open(p3).convert('RGBA'); bb = im3.convert('L').point(lambda v: 255 if v < 240 else 0).getbbox()
            if bb: im3 = im3.crop((max(0, bb[0] - 10), max(0, bb[1] - 10), bb[2] + 10, bb[3] + 10))
            im3.thumbnail((940, hh)); dr.text((x3, y3), lab, fill=(70, 78, 90), font=font(19, True))
            t.im.alpha_composite(im3, (x3 + (940 - im3.width) // 2, y3 + 30))
    t.new(); y = 1070
    t.text((x3, y), f'{L:.0f} × {W:.0f} × {H:.0f} mm', 32, True); y += 50
    for lbl, ok, note in (('CARICO', c.get('load', (1,))[0], c.get('load', (1, 'tocca la piastra solo dove indicato'))[1]),
                          ('RADIO', 1 if ant_d and ant_d >= 15 else 0, f'antenna a {ant_d:.0f} mm dal metallo' if ant_d else '–'),
                          ('FILI', 1 if ads_d is not None and ads_d <= 15 else 0, f'ADS1220 a {ads_d:.0f} mm dall’uscita dei fili' if ads_d is not None else '–')):
        col = (20, 140, 70) if ok == 1 else (200, 140, 0)
        t.d.rounded_rectangle([x3, y, x3 + 140, y + 32], 8, fill=col); t.text((x3 + 70, y + 16), lbl + (' ✓' if ok == 1 else ' ⚠'), 19, True, (255, 255, 255), 'mm')
        t.text((x3 + 155, y + 5), note, 18); y += 42
    y += 6
    c = dict(c, leds_txt='finestrelle cieche (0,4 mm) sopra: ' + ', '.join(nm for *_, nm in c.get('leds', [])) + '.')
    for lbl, key in (('Come cambia', 'change'), ('LED', 'leds_txt'), ('Cella', 'cell'), ('Apertura', 'open'), ('Distinta', 'bom'), ('Opzioni', 'opt')):
        if c.get(key): t.text((x3, y), lbl, 19, True); y = t.wrap(x3 + 150, y + 1, c[key], 940 - 150, 18) + 5
    # legenda
    ly = CH - 62; lx = 60
    for st, tx in (('cell', 'cella'), ('gauge', 'estensimetri'), ('sm', 'SuperMini'), ('ads', 'ADS1220'), ('tp', 'TP4056'), ('bat', 'LiPo'), ('sw', 'interruttore'), ('shell', 'scocca'), ('conn', 'USB-C')):
        t.d.rectangle([lx, ly, lx + 26, ly + 20], fill=COL[st][0], outline=COL[st][1], width=2); t.text((lx + 34, ly - 2), tx, 18); lx += 34 + font(18).getlength(tx) + 24
    t.d.ellipse([lx, ly + 3, lx + 14, ly + 17], fill=(255, 220, 60), outline=(150, 110, 0), width=2); t.text((lx + 22, ly - 2), 'finestrella LED', 18); lx += 190
    for tx, col in (('zona antenna 15 mm', (40, 150, 220)), ('fili cella', (235, 120, 20)), ('forza', (20, 150, 60))):
        t.d.line([(lx, ly + 10), (lx + 36, ly + 10)], fill=col, width=4); t.text((lx + 44, ly - 2), tx, 18); lx += 44 + font(18).getlength(tx) + 24
    bx, by = 60, CH - 110; t.d.line([(bx, by), (bx + 10 * S, by)], fill=(25, 30, 40), width=5); t.text((bx + 10 * S + 12, by), '10 mm', 18, True, anchor='lm')
    t.flush()
    t.im.convert('RGB').save(OUT / f'{n:02d}{letter}.png', optimize=True)
    return dict(n=n, letter=letter, name=c['name'], size=f'{L:.0f} × {W:.0f} × {H:.0f}', ant=ant_d, ads=ads_d)


def render(n, letter, c):
    (OUT / '3d').mkdir(parents=True, exist_ok=True)
    txt = G.scad(c)
    for (lx, ly, nm) in c.get('leds', []):
        txt += f'color("gold") translate([{lx},{ly},{extents(c)[5] - 1.2}]) cylinder(r=1.25, h=1.4, $fn=20);\n'
    f = OUT / '3d' / f'{n:02d}{letter}.scad'; f.write_text(txt)
    for suf, rz in (('', 28), ('b', 208)):
        subprocess.run(['openscad', '-o', str(OUT / '3d' / f'{n:02d}{letter}{suf}.png'), '--imgsize=1400,1000', f'--camera=0,0,0,55,0,{rz},0', '--viewall', '--autocenter',
                        '--projection=perspective', '--colorscheme=Tomorrow', str(f)], check=True, capture_output=True)


# ---------------------------------------------------------------- la rosa: varianti delle schede rapide
BOM = ('SuperMini ESP32-C3, ADS1220 CJMCU, TP4056 USB-C protetta, LiPo 102530, KCD11 o slitta, 1N5817; '
       'fili silicone 26 AWG; schiuma 1 mm sui tamponi')


def v(n, **kw):
    c = copy.deepcopy(G.C[n - 1]); c.update(kw); return c


ROSA = []
ROSA.append((1, 'b', v(1,
    parts=[part('bat', -12.5, -16, 4, rot=True), part('ads', -10, -44, -2), part('tp', 14, -44, -2, usb='+x'), part('sm', -42, 27, 0, usb='-x'), part('sw', -32, -44, -2)],
    leds=[(-31, 36, 'acceso'), (31, -40, 'in carica'), (25, -40, 'carica')],
    change='USB-C di carica sulla testa +X (TP4056 a filo), USB dati della SuperMini verso la parete −X, raggiungibile solo aprendo. Batteria di traverso tra le due fessure.',
    open='4 viti M2 svasate da sotto nelle colonnine delle tacche; coperchio dall’alto con battuta perimetrale contro la magnesite.',
    bom=BOM + '; 4 viti M2 × 10 autofilettanti svasate.', opt='LiPo piatta 602535 → H circa 20; radio a 0 dBm → fascia +Y più stretta (W circa 80).')))
ROSA.append((2, 'b', v(2,
    parts=[part('bat', -40, 24, 0), part('sm', 18, 40, 0, usb='-x'), part('tp', -8, 24, 0, usb='+x'), part('ads', -12, -21, 4.4), part('sw', 30, 21, 0)],
    leds=[(30, 49, 'acceso'), (12, 27, 'in carica'), (6, 27, 'carica')],
    change='Tutto su un piano accanto alla piastra; una sola USB-C (TP4056) sulla faccia +Y; SuperMini con la USB dati verso l’interno e l’antenna nell’angolo lontano.',
    open='4 viti M2 svasate nelle colonnine della cella; bordo a labirinto contro la magnesite.', bom=BOM + '; 4 viti M2 × 10.',
    opt='LiPo piatta 602535 → H circa 12.')))
ROSA.append((3, 'b', v(3,
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('sm', -11, 27, 0, usb='-x'), part('tp', 14, -38, -2, usb='+x'), part('ads', -10, -42, -2)],
    leds=[(0, 36, 'acceso'), (31, -34, 'in carica'), (25, -34, 'carica')],
    change='Guscio ovale senza spigoli; una sola USB-C sulla bombatura +X; nessuna vite a vista se si usa la baionetta.',
    open='due metà con 2 viti M2 nascoste sotto, o baionetta ¼ di giro con fermo a vite.', bom=BOM + '; 2 viti M2 × 10.', opt='LiPo piatta → H circa 22.')))
ROSA.append((5, 'b', v(5,
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('sm', -11, 27, 4, usb='-x'), part('tp', 14, -38, -3, usb='+x'), part('ads', -10, -38, -3), part('sw', -38, 27, 0)],
    leds=[(0, 40, 'acceso'), (31, -34, 'in carica'), (25, -34, 'carica')],
    change='Corpo unico stampato sulla F170 con supporti solubili, tunnel a U per i moschettoni; una sola USB-C sulla testa +X; botola sotto con 2 viti.',
    open='botola inferiore con 2 viti M2 imperdibili e battuta: la cella entra dal fondo prima dell’inserto.', bom=BOM + '; 2 viti M2 × 8.', opt='LiPo piatta → H circa 24.')))
ROSA.append((7, 'b', v(7,
    parts=[part('ads', -24, -33, 4.8), part('bat', -12.5, -10, 5.2, rot=True), part('sm', 3, 27, 0, usb='-x'), part('tp', -2, -32, 4.8, usb='+x')],
    leds=[(14, 36, 'acceso'), (17, -26, 'in carica'), (11, -26, 'carica')],
    change='Il tuo kit BX con: ≥ 1 mm d’aria sulla metà libera, nessuna schiuma sopra la cella, SuperMini nella fascia +Y con la USB dati verso l’interno, una sola USB-C (TP4056) sulla faccia +X.',
    open='come il kit: 4 viti M2 × 14 svasate da sotto, rondelle stampate alle tacche −X.', bom=BOM + '; 4 viti M2 × 14; piastrina rondelle.', opt='LiPo piatta → H circa 18.')))
ROSA.append((23, 'b', v(23,
    parts=[part('ads', -22, -33, 4.8), part('bat', -30, 36, 0), part('tp', 14, 24, 0, usb='+x'), part('sm', 18, 44, 0, usb='-x'), part('flt', -38, -24, 4.8)],
    leds=[(30, 53, 'acceso'), (34, 27, 'in carica'), (28, 27, 'carica')],
    notes=[('top', -20, 30, 'JST-PH 7 poli con aggancio'), ('top', 0, 61, 'cassetto: coda di rondine + 2 viti')],
    change='La separabile più stabile: il cassetto scorre su una coda di rondine e si blocca con 2 viti, il connettore JST-PH a 7 poli ha l’aggancio; niente cavi esterni. Una sola USB-C (TP4056) sul cassetto.',
    open='2 viti M2 del cassetto; il supporto sulla cella resta montato.', bom=BOM + '; connettore JST-PH 7 poli (maschio + femmina); 4 viti M2.',
    opt='stesso cassetto su tutte e tre le tue celle: cambia solo il supporto stampato.')))

ROSA.append((35, 'b', v(35,
    leds=[(0, 13.5, 'acceso'), (6, -14, 'in carica'), (0, -14, 'carica')],
    change='Variante stretta: ~50 mm di larghezza come la Crimpdeq. La piastra corta lascia libera solo l’altezza: ADS1220 sotto la piastra, LiPo sopra, SuperMini e TP4056 su un piano in cima. La USB-C di carica si apre nella fessura +X (si carica quando non è appesa).',
    open='4 viti M2 svasate nelle colonnine delle tacche; il piano delle schede si toglie senza toccare la cella.',
    bom=BOM + '; 4 viti M2 × 10; firmware con radio a 0 dBm (una riga: TxPower::P9 → P0).',
    opt='LiPo piatta 602535 → H circa 28; antenna a filo da 31 mm invece di 0 dBm se serve portata.')))


if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    OUT.mkdir(exist_ok=True)
    for n, l, c in ROSA:
        for p in c['parts']: assert not in_slot(p['b']), (n, p['k'])
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda a: render(*a), ROSA))
    rows = [tavola(n, c, l) for n, l, c in ROSA]
    tr = ''.join(f'<tr><td><a href="{r["n"]:02d}{r["letter"]}.png"><img src="{r["n"]:02d}{r["letter"]}.png" alt="Tavola {r["n"]:02d}{r["letter"]}"></a></td><td><b>{r["n"]:02d}{r["letter"]} · {r["name"]}</b><br>{r["size"]} mm<br>antenna {r["ant"]:.0f} mm dal metallo · ADS1220 a {r["ads"]:.0f} mm dai fili</td></tr>' for r in rows)
    (OUT / 'index.html').write_text(f'''<!doctype html><html lang="it"><meta charset="utf-8"><title>Open-Crimp · tavole della rosa</title>
<style>body{{{{font:15px system-ui;margin:20px;background:#f5f5f3}}}} img{{{{width:900px;border:1px solid #ccc}}}} td{{{{vertical-align:top;padding:8px}}}}</style>
<h1>Tavole della rosa · WH-C100 (presunta)</h1><p>Una sola USB-C esterna, USB dati interna, 3 finestrelle LED. Schede rapide di tutti i concetti: <a href="../index.html">../index.html</a>.</p><table>{{tr}}</table></html>''')
    for r in rows: print(r)
