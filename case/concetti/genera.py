#!/usr/bin/env python3
"""Schede rapide dei 30 concetti di scocca per la cella WH-C100 (tasks/brainstorming-scocche-30-concetti.md).

python3 case/concetti/genera.py  ->  case/concetti/NN.png + index.html

Cella PRESUNTA da crimpdeq-case dimensions.scad (da misurare): piastra 80 x 40 x 4, occhielli Ø17 a x = ±25,5,
tacche Ø6 a x = ±20 sui bordi, copertura estensimetri 14 x 21 x 2,5 sotto, spostata di 4,3 verso -Y (uscita fili).
Origine al centro della piastra, X lungo la cella, -Y verso l'uscita dei fili, z = 0 faccia inferiore.
Le schede sono schemi in scala per scegliere, non CAD: le parti sono scatole, le quote sono stime.
"""
from math import hypot, cos, sin, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans'
font = lambda s, b=False: ImageFont.truetype(F + ('-Bold' if b else '') + '.ttf', s)
CW, CH = 2860, 1400
PANEL = 1440
S, TOP, SIDE, SEC = 5.0, (0, 0), (0, 0), (0, 0)   # scala e origini: calcolate per ogni scheda in layout()


def layout(ext):
    """Scala e origini delle tre viste perché il concetto riempia lo spazio senza uscire."""
    global S, TOP, SIDE, SEC
    x0, x1, y0, y1, z0, z1 = ext
    S = min(6.0, 1330 / ((x1 - x0) + (y1 - y0) + 60), 1070 / ((y1 - y0) + (z1 - z0) + 80))
    left, top = 70 + 14 * S, 190 + 14 * S
    TOP = (left - x0 * S, top + y1 * S)
    SIDE = (TOP[0], top + (y1 - y0) * S + 26 * S + 60 + z1 * S)
    SEC = (left + (x1 - x0) * S + 40 * S - y0 * S, TOP[1] - ((y1 + y0) / 2) * S + ((z1 + z0) / 2) * S)

COL = {
    'shell': ((205, 210, 220, 150), (60, 70, 85)), 'tpu': ((70, 70, 80, 120), (30, 30, 35)),
    'fabric': ((170, 140, 110, 120), (110, 80, 50)), 'host': ((230, 220, 200, 90), (150, 130, 100)),
    'metal': ((180, 185, 190, 200), (90, 95, 100)),
    'cell': ((150, 155, 160, 255), (80, 85, 90)), 'gauge': ((255, 215, 60, 255), (170, 130, 0)),
    'sm': ((60, 100, 210, 235), (25, 50, 130)), 'ads': ((120, 50, 160, 235), (70, 20, 100)),
    'tp': ((200, 40, 60, 235), (120, 15, 30)), 'bat': ((245, 175, 70, 235), (170, 100, 20)),
    'sw': ((35, 35, 40, 235), (0, 0, 0)), 'bat6': ((245, 175, 70, 235), (170, 100, 20)), 'flt': ((40, 140, 80, 235), (10, 80, 40)),
    'conn': ((120, 120, 120, 235), (40, 40, 40)),
}
PART = {'bat6': (35, 25, 6), 'sm': (22.5, 18, 4.3), 'ads': (20, 22, 2.8), 'tp': (28, 17.3, 4.5), 'bat': (32, 25, 10), 'sw': (13.6, 10.5, 8.7), 'flt': (12.7, 12.7, 4.6)}
NAMES = {'bat6': 'LiPo 602535', 'sm': 'SuperMini', 'ads': 'ADS1220', 'tp': 'TP4056', 'bat': 'LiPo', 'sw': 'interr.', 'flt': 'filtro', 'conn': 'conn.'}
EXIT = (0.0, -20.0, 0.0)                  # dove i fili della cella girano attorno al bordo -Y
EYE_X, SLOT_R = 25.5, 11.0                # fessura a U per ogni occhiello (Crimpdeq: 2,5 mm attorno a Ø17), aperta verso l'estremità


def in_slot(b):
    """La scatola b (x, y, z, dx, dy, dz) entra nella fessura di un occhiello (a qualunque altezza)?"""
    x, y, z, dx, dy, dz = b
    for sgn in (-1, 1):
        cx = sgn * EYE_X
        if hypot(max(x - cx, 0, cx - (x + dx)), max(y, 0, -(y + dy))) < SLOT_R: return True
        if (x + dx > cx if sgn > 0 else x < cx) and y < SLOT_R and y + dy > -SLOT_R: return True
    return False


def part(kind, x, y, z, rot=False, usb=None):
    """Scheda `kind` con l'angolo minimo in (x, y, z); rot = ruotata di 90°; usb = '+x' '-x' '+y' '-y'."""
    dx, dy, dz = PART[kind]
    if rot: dx, dy = dy, dx
    return {'k': kind, 'b': (x, y, z, dx, dy, dz), 'usb': usb}


def box(x0, x1, y0, y1, z0, z1, r=4, st='shell'): return {'t': 'box', 'v': (x0, x1, y0, y1, z0, z1), 'r': r, 'st': st}
def tube(x0, x1, R, yc=0, zc=2, st='shell'): return {'t': 'tube', 'v': (x0, x1, yc, zc, R), 'st': st}
def disc(R, z0, z1, xc=0, yc=0, st='shell'): return {'t': 'disc', 'v': (xc, yc, R, z0, z1), 'st': st}
def oval(rx, ry, z0, z1, xc=0, yc=0, st='shell'): return {'t': 'oval', 'v': (xc, yc, rx, ry, z0, z1), 'st': st}
def poly(top=None, side=None, sec=None, st='shell'): return {'t': 'poly', 'top': top, 'side': side, 'sec': sec, 'st': st}


def antenna(p):
    x, y, z, dx, dy, dz = p['b']
    return {'+x': (x, y + dy / 2, z + 1), '-x': (x + dx, y + dy / 2, z + 1), '+y': (x + dx / 2, y, z + 1), '-y': (x + dx / 2, y + dy, z + 1)}[p['usb']]


def dist_box(p, b):
    x, y, z = p; x0, x1, y0, y1, z0, z1 = b
    return hypot(hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)), max(z0 - z, 0, z - z1))


# ---------------------------------------------------------------- disegno
class Sheet:
    def __init__(s):
        s.im = Image.new('RGBA', (CW, CH), (250, 250, 248, 255))
        s.ov = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.ov)

    def flush(s):
        s.im = Image.alpha_composite(s.im, s.ov); s.ov = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.ov)

    @staticmethod
    def P(view, a, b):
        o = {'top': TOP, 'side': SIDE, 'sec': SEC}[view]
        return (o[0] + a * S, o[1] - b * S)

    def rect(s, view, a0, b0, a1, b1, st, r=0, w=2, dash=False):
        fill, line = COL[st] if isinstance(st, str) else st
        p0, p1 = s.P(view, a0, b1), s.P(view, a1, b0)
        box_ = [min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1])]
        if dash: s.dashed_rect(box_, line); return
        s.d.rounded_rectangle(box_, radius=max(0, min(r * S, (box_[2] - box_[0]) / 2 - 0.1, (box_[3] - box_[1]) / 2 - 0.1)), fill=fill, outline=line, width=w)

    def dashed_rect(s, b, col, w=2):
        x0, y0, x1, y1 = b
        for (a, c) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]: s.dline(a, c, col, w)

    def dline(s, a, b, col, w=2, on=9, off=6):
        L = hypot(b[0] - a[0], b[1] - a[1]) or 1; t = 0.0
        while t < L:
            e = min(L, t + on); s.d.line([(a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L), (a[0] + (b[0] - a[0]) * e / L, a[1] + (b[1] - a[1]) * e / L)], fill=col, width=w)
            t += on + off

    def ell(s, view, ca, cb, ra, rb, st, w=2, dash=False):
        fill, line = COL[st] if isinstance(st, str) else st
        c = s.P(view, ca, cb); b = [c[0] - ra * S, c[1] - rb * S, c[0] + ra * S, c[1] + rb * S]
        if dash:
            n = 48
            for i in range(0, n, 2):
                a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n
                s.d.line([(c[0] + ra * S * cos(a0), c[1] + rb * S * sin(a0)), (c[0] + ra * S * cos(a1), c[1] + rb * S * sin(a1))], fill=line, width=w)
        else: s.d.ellipse(b, fill=fill, outline=line, width=w)

    def polyg(s, view, pts, st, w=2):
        fill, line = COL[st]
        s.d.polygon([s.P(view, a, b) for a, b in pts], fill=fill, outline=line, width=w)

    def text(s, xy, t, size=20, b=False, col=(25, 30, 40), anchor='la'):
        s.d.text(xy, t, fill=col, font=font(size, b), anchor=anchor)

    def dim(s, view, a0, a1, at, horiz=True, label=None, col=(25, 30, 40)):
        if horiz: p0, p1 = s.P(view, a0, at), s.P(view, a1, at)
        else: p0, p1 = s.P(view, at, a0), s.P(view, at, a1)
        s.d.line([p0, p1], fill=col, width=2)
        for p in (p0, p1):
            if horiz: s.d.line([(p[0], p[1] - 7), (p[0], p[1] + 7)], fill=col, width=2)
            else: s.d.line([(p[0] - 7, p[1]), (p[0] + 7, p[1])], fill=col, width=2)
        t = label or f'{abs(a1 - a0):.0f}'
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        if horiz: s.text((m[0], m[1] - 6), t, 19, True, col, 'ms')
        else: s.text((m[0] + 10, m[1]), t, 19, True, col, 'lm')

    def arrow(s, view, a, b, col=(20, 150, 60), w=5):
        p0, p1 = s.P(view, *a), s.P(view, *b)
        s.d.line([p0, p1], fill=col, width=w)
        L = hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1; ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        s.d.polygon([p1, (p1[0] - 16 * ux + 8 * uy, p1[1] - 16 * uy - 8 * ux), (p1[0] - 16 * ux - 8 * uy, p1[1] - 16 * uy + 8 * ux)], fill=col)

    def wrap(s, x, y, t, w, size=19, col=(55, 62, 72), b=False, lh=None):
        f = font(size, b); lh = lh or int(size * 1.32); line = ''
        for word in t.split():
            cand = (line + ' ' + word).strip()
            if f.getlength(cand) > w and line: s.text((x, y), line, size, b, col); y += lh; line = word
            else: line = cand
        if line: s.text((x, y), line, size, b, col); y += lh
        return y


def draw_shell(sh, g):
    t, st = g['t'], g['st']
    if t == 'box':
        x0, x1, y0, y1, z0, z1 = g['v']; r = g['r']
        sh.rect('top', x0, y0, x1, y1, st, r); sh.rect('side', x0, z0, x1, z1, st, min(r, 3)); sh.rect('sec', y0, z0, y1, z1, st, min(r, 3))
    elif t == 'tube':
        x0, x1, yc, zc, R = g['v']
        sh.rect('top', x0, yc - R, x1, yc + R, st, 3); sh.rect('side', x0, zc - R, x1, zc + R, st, 3); sh.ell('sec', yc, zc, R, R, st)
    elif t == 'disc':
        xc, yc, R, z0, z1 = g['v']
        sh.ell('top', xc, yc, R, R, st); sh.rect('side', xc - R, z0, xc + R, z1, st, 4); sh.rect('sec', yc - R, z0, yc + R, z1, st, 4)
    elif t == 'oval':
        xc, yc, rx, ry, z0, z1 = g['v']; h = (z1 - z0) / 2
        sh.ell('top', xc, yc, rx, ry, st); sh.rect('side', xc - rx, z0, xc + rx, z1, st, h); sh.rect('sec', yc - ry, z0, yc + ry, z1, st, h)
    elif t == 'poly':
        for v in ('top', 'side', 'sec'):
            if g[v]:
                for pts in (g[v] if isinstance(g[v][0][0], (tuple, list)) else [g[v]]): sh.polyg(v, pts, st)


def extents(c):
    xs, ys, zs = [-40, 40], [-20, 20], [-2.5, 4]
    for g in c['shell']:
        t = g['t']
        if t == 'box': x0, x1, y0, y1, z0, z1 = g['v']; xs += [x0, x1]; ys += [y0, y1]; zs += [z0, z1]
        elif t == 'tube': x0, x1, yc, zc, R = g['v']; xs += [x0, x1]; ys += [yc - R, yc + R]; zs += [zc - R, zc + R]
        elif t == 'disc': xc, yc, R, z0, z1 = g['v']; xs += [xc - R, xc + R]; ys += [yc - R, yc + R]; zs += [z0, z1]
        elif t == 'oval': xc, yc, rx, ry, z0, z1 = g['v']; xs += [xc - rx, xc + rx]; ys += [yc - ry, yc + ry]; zs += [z0, z1]
        elif t == 'poly':
            for v, (A, B) in (('top', (xs, ys)), ('side', (xs, zs)), ('sec', (ys, zs))):
                if g[v]:
                    for pts in (g[v] if isinstance(g[v][0][0], (tuple, list)) else [g[v]]):
                        A += [p[0] for p in pts]; B += [p[1] for p in pts]
    if c.get('ext'): (x0, x1, y0, y1, z0, z1) = c['ext']; xs, ys, zs = [x0, x1], [y0, y1], [z0, z1]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def sheet(n, c):
    layout(extents(c))
    sh = Sheet(); d = sh.d
    # titolo
    sh.text((50, 28), f'{n:02d} · {c["name"]}', 46, True)
    sh.text((52, 92), f'Famiglia {c["fam"]} · scheda rapida in scala (barra 10 mm in basso) · cella WH-C100 PRESUNTA 80 × 40 × 4, da misurare', 20, False, (90, 96, 106))
    ex = extents(c)
    sh.text((70, 140), 'VISTA DALL’ALTO', 20, True, (70, 78, 90))
    sh.text((70, SIDE[1] - ex[5] * S - 14 * S - 34), 'VISTA LATERALE da −Y', 20, True, (70, 78, 90))
    sh.text((SEC[0] + ex[2] * S - 10 * S, 140), 'SEZIONE A-A a x = 0', 20, True, (70, 78, 90))
    # host / gusci
    for g in c['shell']: draw_shell(sh, g)
    bg = (250, 250, 248, 255)
    for sgn in (-1, 1):   # fessure a U degli occhielli: la scocca non copre mai i fori
        sh.ell('top', sgn * EYE_X, 0, SLOT_R, SLOT_R, (bg, bg), 1)
        sh.rect('top', min(sgn * EYE_X, sgn * 90), -SLOT_R, max(sgn * EYE_X, sgn * 90), SLOT_R, (bg, bg), 0, 1)
    sh.flush(); d = sh.d
    # cella
    sh.rect('top', -40, -20, 40, 20, 'cell', 1.5)
    for x in (-20, 20):
        for y in (-20, 20): sh.ell('top', x, y, 3, 3, ((250, 250, 248, 255), (80, 85, 90)))
    for x in (-25.5, 25.5): sh.ell('top', x, 0, 8.5, 8.5, ((250, 250, 248, 255), (80, 85, 90)))
    sh.rect('top', -7, -14.8, 7, 6.2, 'gauge', 1, dash=True)
    sh.rect('side', -40, 0, 40, 4, 'cell'); sh.rect('side', -7, -2.5, 7, 0, 'gauge')
    for x in (-25.5, 25.5): sh.rect('side', x - 8.5, 0, x + 8.5, 4, ((250, 250, 248, 255), (80, 85, 90)), dash=True)
    sh.rect('sec', -20, 0, 20, 4, 'cell'); sh.rect('sec', -14.8, -2.5, 6.2, 0, 'gauge')
    # parti
    for p in c['parts']:
        x, y, z, dx, dy, dz = p['b']; st = p['k']
        for v, (a0, b0, a1, b1) in (('top', (x, y, x + dx, y + dy)), ('side', (x, z, x + dx, z + dz)), ('sec', (y, z, y + dy, z + dz))):
            if v == 'sec' and not (x <= 0 <= x + dx): continue
            sh.rect(v, a0, b0, a1, b1, st, 0.6)
        u = p.get('usb')
        if u and st in ('sm', 'tp'):
            out = 1.9 if st == 'sm' else 1.0; uz = z + dz - 3.3
            if u in ('+x', '-x'):
                ux0 = x + dx - 7.35 + out if u == '+x' else x - out; sh.rect('top', ux0, y + dy / 2 - 4.5, ux0 + 7.35, y + dy / 2 + 4.5, 'conn', 0.5)
            else:
                uy0 = y + dy - 7.35 + out if u == '+y' else y - out; sh.rect('top', x + dx / 2 - 4.5, uy0, x + dx / 2 + 4.5, uy0 + 7.35, 'conn', 0.5)
        if dx * dy > 200:
            sh.text(sh.P('top', x + dx / 2, y + dy / 2), NAMES[st], 17, True, (255, 255, 255), 'mm')
    # fili della cella: dall'uscita al ADS1220
    ads = [p for p in c['parts'] if p['k'] == 'ads']
    wire_ok = True; ads_d = None
    if ads:
        x, y, z, dx, dy, dz = ads[0]['b']
        tgt = (min(max(0, x), x + dx), min(max(-20, y), y + dy), z)
        ads_d = dist_box(EXIT, (x, x + dx, y, y + dy, z, z + dz)); wire_ok = ads_d <= 15 or c.get('remote_ads_ok')
        col = (235, 120, 20)
        for v, a, b in (('top', (0, -14.8), (tgt[0], tgt[1])), ('side', (0, -1), (tgt[0], tgt[2]))):
            sh.d.line([sh.P(v, *a), sh.P(v, *b)], fill=col, width=5)
        sh.d.line([sh.P('sec', -14.8, -1.2), sh.P('sec', -21.5, -1.2), sh.P('sec', -21.5, tgt[2]), sh.P('sec', max(tgt[1], y), tgt[2])], fill=col, width=5)
    # antenna: zona 15 mm
    sm = [p for p in c['parts'] if p['k'] == 'sm' and p.get('usb')]
    ant_d = None
    if sm:
        a = antenna(sm[0]); ant_d = dist_box(a, (-40, 40, -20, 20, 0, 4))
        for v, (pa, pb) in (('top', (a[0], a[1])), ('side', (a[0], a[2]))):
            sh.ell(v, pa, pb, 15, 15, ((0, 0, 0, 0), (40, 150, 220)), 3, dash=True)
            sh.ell(v, pa, pb, 1.6, 1.6, ((40, 150, 220, 255), (40, 150, 220)))
    if c.get('ant_note'): ant_d = c['ant_note'][0]
    # moschettoni e forza
    ex0 = extents(c)
    for sgn in (-1, 1):
        tip = (ex0[1] if sgn > 0 else -ex0[0]) + 3
        sh.arrow('top', (sgn * 25.5, 0), (sgn * tip, 0)); sh.arrow('side', (sgn * 25.5, 2), (sgn * tip, 2))
        if not c.get('no_carabiner'): sh.ell('top', sgn * 25.5, 0, 14.5, 14.5, ((0, 0, 0, 0), (200, 50, 50)), 2, dash=True)
    for kind, pts in (('fix', c.get('fix', [])), ('float', c.get('float', []))):
        for (x, y) in pts:
            p = sh.P('top', x, y)
            if kind == 'fix': d.polygon([(p[0], p[1] - 10), (p[0] - 9, p[1] + 7), (p[0] + 9, p[1] + 7)], fill=(20, 30, 40))
            else: d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], outline=(20, 30, 40), width=3)
    for e in c.get('extra', []):   # dettagli che distinguono il concetto: cerniere, strati, magneti, O-ring, cavi
        k, v = e[0], e[1]
        if k == 'rect': sh.rect(v, *e[2:6], e[6] if len(e) > 6 else ((60, 60, 70, 220), (20, 20, 25)), 0.5)
        elif k == 'ell': sh.ell(v, e[2], e[3], e[4], e[4], e[5] if len(e) > 5 else ((120, 120, 130, 255), (30, 30, 35)))
        elif k == 'line':
            pts = [sh.P(v, a, b) for a, b in e[2]]; col = e[3] if len(e) > 3 else (40, 40, 50); w = e[4] if len(e) > 4 else 3
            if len(e) > 5 and e[5] == 'dash':
                for a, b in zip(pts, pts[1:]): sh.dline(a, b, col, w)
            else: sh.d.line(pts, fill=col, width=w)
    for (v, a, b, t) in c.get('notes', []): sh.text(sh.P(v, a, b), t, 17, True, (90, 60, 20), 'mm')
    # quote
    x0, x1, y0, y1, z0, z1 = extents(c)
    sh.dim('top', x0, x1, y1 + 6, True, f'L {x1 - x0:.0f}'); sh.dim('top', y0, y1, x1 + 8, False, f'W {y1 - y0:.0f}')
    sh.dim('side', z0, z1, x1 + 8, False, f'H {z1 - z0:.0f}'); sh.dim('side', -25.5, 25.5, z0 - 6, True, '51 tra gli occhielli')
    sh.dim('sec', -20, 20, z0 - 6, True, 'cella 40')
    # barra 10 mm
    bx, by = 70, CH - 130; d.line([(bx, by), (bx + 10 * S, by)], fill=(25, 30, 40), width=5)
    for q in (bx, bx + 10 * S): d.line([(q, by - 9), (q, by + 9)], fill=(25, 30, 40), width=3)
    sh.text((bx + 10 * S + 14, by), '10 mm', 19, True, (25, 30, 40), 'lm')
    if c.get('gap'): sh.text(sh.P('sec', 0, -16), c['gap'], 17, True, (20, 110, 60), 'mm')
    # pannello
    x, y, W = PANEL, 150, 2070 - PANEL
    L, Wd, H = x1 - x0, y1 - y0, z1 - z0
    sh.text((x, y), f'{L:.0f} × {Wd:.0f} × {H:.0f} mm', 34, True); y += 52
    def flag(lbl, ok, note):
        nonlocal y
        col = (20, 140, 70) if ok == 1 else (200, 140, 0) if ok == 0 else (200, 40, 40)
        d.rounded_rectangle([x, y, x + 150, y + 34], 8, fill=col); sh.text((x + 75, y + 17), lbl + (' ✓' if ok == 1 else ' ⚠'), 20, True, (255, 255, 255), 'mm')
        y2 = sh.wrap(x + 165, y + 4, note, W - 165, 18); y = max(y + 44, y2 + 6)
    lf = c.get('load', (1, 'tocca la piastra solo dove indicato'))
    flag('CARICO', lf[0], lf[1])
    if ant_d is None: flag('RADIO', 0, 'antenna fuori disegno')
    else: flag('RADIO', 1 if ant_d >= 15 else 0, c['ant_note'][1] if c.get('ant_note') else f'antenna a {ant_d:.0f} mm dal metallo della cella (regola ≥ 15)')
    if ads_d is not None: flag('FILI', 1 if wire_ok else 0, c.get('wire_note') or f'ADS1220 a {ads_d:.0f} mm dall’uscita dei fili (regola ≤ 15)')
    y += 8
    for lbl, key in (('Idea', 'idea'), ('Cella', 'cell'), ('Elettronica', 'elec'), ('Apertura', 'open'), ('Stampa', 'print'),
                     ('Pro', 'pro'), ('Rischi', 'risk'), ('La favorisce', 'fav'), ('La esclude', 'excl')):
        if c.get(key):
            sh.text((x, y), lbl, 20, True, (25, 30, 40)); y = sh.wrap(x + 150, y + 1, c[key], W - 150, 19) + 6
    # legenda
    ly = CH - 80; lx = 50
    for st, t in (('cell', 'cella'), ('gauge', 'estensimetri'), ('sm', 'SuperMini'), ('ads', 'ADS1220'), ('tp', 'TP4056'), ('bat', 'LiPo'), ('sw', 'interruttore'), ('shell', 'scocca')):
        d.rectangle([lx, ly, lx + 26, ly + 20], fill=COL[st][0], outline=COL[st][1], width=2); sh.text((lx + 34, ly - 2), t, 18); lx += 34 + font(18).getlength(t) + 26
    for t, col, dash, w in (('zona antenna 15 mm', (40, 150, 220), True, 3), ('fili cella', (235, 120, 20), False, 5), ('forza', (20, 150, 60), False, 5), ('moschettone', (200, 50, 50), True, 2)):
        (sh.dline((lx, ly + 10), (lx + 40, ly + 10), col, w) if dash else d.line([(lx, ly + 10), (lx + 40, ly + 10)], fill=col, width=w))
        sh.text((lx + 48, ly - 2), t, 18); lx += 48 + font(18).getlength(t) + 26
    d.polygon([(lx + 10, ly), (lx + 1, ly + 18), (lx + 19, ly + 18)], fill=(20, 30, 40)); sh.text((lx + 28, ly - 2), 'fisso', 18); lx += 90
    d.ellipse([lx + 2, ly + 2, lx + 18, ly + 18], outline=(20, 30, 40), width=3); sh.text((lx + 28, ly - 2), 'flottante', 18)
    sh.text((50, CH - 40), 'Schema di scelta: parti come scatole, quote stimate. Le misure vere vengono dopo la cella misurata e le specifiche.', 18, False, (110, 116, 126))
    sh.flush()
    # colonna 3D a destra: due viste, scocca trasparente
    dr = ImageDraw.Draw(sh.im); x3 = 2110
    dr.line([(x3 - 25, 130), (x3 - 25, CH - 110)], fill=(215, 218, 224), width=2)
    for k, (suf, t, y3) in enumerate((('', 'VISTA 3D · davanti (lato fili −Y)', 140), ('b', 'VISTA 3D · dietro', 700))):
        p3 = OUT / '3d' / f'{n:02d}{suf}.png'
        if not p3.exists(): continue
        im3 = Image.open(p3).convert('RGBA'); bb = im3.convert('L').point(lambda v: 255 if v < 240 else 0).getbbox()
        if bb: im3 = im3.crop((max(0, bb[0] - 10), max(0, bb[1] - 10), bb[2] + 10, bb[3] + 10))
        im3.thumbnail((720, 510))
        dr.text((x3, y3), t, fill=(70, 78, 90), font=font(20, True))
        sh.im.alpha_composite(im3, (x3 + (720 - im3.width) // 2, y3 + 34 + (510 - im3.height) // 2))
    sh.im.convert('RGB').save(OUT / f'{n:02d}.png', optimize=True)
    return {'n': n, 'name': c['name'], 'fam': c['fam'], 'size': f'{L:.0f} × {Wd:.0f} × {H:.0f}', 'ant': ant_d, 'ads': ads_d, 'load': lf[0], 'idea': c['idea']}


# ---------------------------------------------------------------- vista 3D (OpenSCAD)
SC = {'bat6': '"orange"', 'shell': '[0.62,0.68,0.78,0.30]', 'tpu': '[0.25,0.25,0.30,0.35]', 'fabric': '[0.66,0.52,0.38,0.35]', 'host': '[0.85,0.78,0.62,0.22]', 'metal': '[0.7,0.72,0.75,0.5]',
      'sm': '"royalblue"', 'ads': '"purple"', 'tp': '"crimson"', 'bat': '"orange"', 'sw': '"#222"', 'flt': '"seagreen"', 'conn': '"grey"'}


def scad(c):
    """Il concetto in OpenSCAD: stesse scatole delle viste 2D; i gusci 'poly' come intersezione delle tre estrusioni."""
    L = ['$fn = 48;',
         'module rbox(x0, x1, y0, y1, z0, z1, r) { r2 = max(0.01, min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)); hull() for (x = [x0 + r2, x1 - r2], y = [y0 + r2, y1 - r2]) translate([x, y, z0]) cylinder(r = r2, h = z1 - z0); }',
         'module pr(pts, a, b, h0, h1) { if (a == "top") translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); '
         'else if (a == "side") rotate([90, 0, 0]) translate([0, 0, -h1]) linear_extrude(h1 - h0) polygon(pts); '
         'else rotate([90, 0, 90]) translate([0, 0, h0]) linear_extrude(h1 - h0) polygon(pts); }']
    ex = extents(c)
    S3 = []   # gusci per ultimi: la trasparenza di OpenSCAD mostra solo ciò che è già disegnato
    for g in c['shell']:
        col = SC[g['st']]; t = g['t']
        if t == 'box': x0, x1, y0, y1, z0, z1 = g['v']; S3.append(f'color({col}) rbox({x0},{x1},{y0},{y1},{z0},{z1},{g["r"]});')
        elif t == 'tube': x0, x1, yc, zc, R = g['v']; S3.append(f'color({col}) translate([{x0},{yc},{zc}]) rotate([0,90,0]) cylinder(r={R}, h={x1 - x0});')
        elif t == 'disc': xc, yc, R, z0, z1 = g['v']; S3.append(f'color({col}) translate([{xc},{yc},{z0}]) cylinder(r={R}, h={z1 - z0});')
        elif t == 'oval': xc, yc, rx, ry, z0, z1 = g['v']; S3.append(f'color({col}) translate([{xc},{yc},{z0}]) scale([{rx},{ry},1]) cylinder(r=1, h={z1 - z0});')
        elif t == 'poly':
            parts = []
            for v, (h0, h1) in (('top', (ex[4] - 1, ex[5] + 1)), ('side', (ex[2] - 1, ex[3] + 1)), ('sec', (ex[0] - 1, ex[1] + 1))):
                if g[v]:
                    polys = g[v] if isinstance(g[v][0][0], (tuple, list)) else [g[v]]
                    parts.append('union() {' + ' '.join(f'pr({[list(p) for p in q]}, "{v}", 0, {h0}, {h1});' for q in polys) + '}')
            S3.append(f'color({col}) intersection() {{ {" ".join(parts)} }}')
    # cella, occhielli, tacche, estensimetri
    L.append('color("#8a8f96") difference() { translate([-40,-20,0]) cube([80,40,4]); for (x = [-25.5, 25.5]) translate([x,0,-1]) cylinder(r=8.5, h=6); '
             'for (x = [-20, 20], y = [-20, 20]) translate([x,y,-1]) cylinder(r=3, h=6); }')
    L.append('color("gold") translate([-7,-14.8,-2.5]) cube([14,21,2.5]);')
    for p in c['parts']:
        x, y, z, dx, dy, dz = p['b']; L.append(f'color({SC[p["k"]]}) translate([{x},{y},{z}]) cube([{dx},{dy},{dz}]);')
        u = p.get('usb')
        if u and p['k'] in ('sm', 'tp'):
            out = 1.9 if p['k'] == 'sm' else 1.0; uz = z + dz - 3.3
            if u == '+x': b = (x + dx - 7.35 + out, y + dy / 2 - 4.5, uz, 7.35, 9, 3.3)
            elif u == '-x': b = (x - out, y + dy / 2 - 4.5, uz, 7.35, 9, 3.3)
            elif u == '+y': b = (x + dx / 2 - 4.5, y + dy - 7.35 + out, uz, 9, 7.35, 3.3)
            else: b = (x + dx / 2 - 4.5, y - out, uz, 9, 7.35, 3.3)
            L.append(f'color("silver") translate([{b[0]},{b[1]},{b[2]}]) cube([{b[3]},{b[4]},{b[5]}]);')
    sm = [p for p in c['parts'] if p['k'] == 'sm' and p.get('usb')]
    if sm: a = antenna(sm[0]); L.append(f'color([0.15,0.6,0.9]) translate([{a[0]},{a[1]},{a[2]}]) sphere(r=2.2); color([0.15,0.6,0.9,0.12]) translate([{a[0]},{a[1]},{a[2]}]) sphere(r=15);')
    ads = [p for p in c['parts'] if p['k'] == 'ads']
    if ads:
        x, y, z, dx, dy, dz = ads[0]['b']; t = (min(max(0, x), x + dx), min(max(-21.5, y), y + dy), z)
        L.append(f'color("darkorange") for (s = [[[0,-14.8,-1.2],[0,-21.5,-1.2]], [[0,-21.5,-1.2],[{t[0]},{min(-21.5, t[1])},{t[2]}]], [[{t[0]},{min(-21.5, t[1])},{t[2]}],[{t[0]},{t[1]},{t[2]}]]]) hull() for (q = s) translate(q) sphere(r=0.9, $fn=10);')
    for sgn in (-1, 1):
        tip = (ex[1] if sgn > 0 else -ex[0]) + 8
        L.append(f'color("forestgreen") {{ translate([{sgn * 25.5},0,2]) rotate([0,{90 * sgn},0]) cylinder(r=1.2, h={tip - 25.5 - 4}); translate([{sgn * (tip - 4)},0,2]) rotate([0,{90 * sgn},0]) cylinder(r1=3, r2=0, h=5); }}')
    slots = 'for (sg = [-1, 1]) { translate([sg * 25.5, 0, -60]) cylinder(r = 11, h = 120); translate([sg > 0 ? 25.5 : -125.5, -11, -60]) cube([100, 22, 120]); }'
    S3 = [f'difference() {{ {x} {slots} }}' for x in S3]
    return '\n'.join(L + S3) + '\n'


def render3d(n, c):
    import subprocess
    (OUT / '3d').mkdir(exist_ok=True)
    f = OUT / '3d' / f'{n:02d}.scad'; f.write_text(scad(c))
    for suf, rz in (('', 28), ('b', 208)):   # davanti-sinistra (lato fili, -Y) e dietro-destra
        png = OUT / '3d' / f'{n:02d}{suf}.png'
        subprocess.run(['openscad', '-o', str(png), '--imgsize=1300,1000', f'--camera=0,0,0,55,0,{rz},0', '--viewall', '--autocenter',
                        '--projection=perspective', '--colorscheme=Tomorrow', str(f)], check=True, capture_output=True)


# ---------------------------------------------------------------- i 30 concetti
# pezzi comuni
def deck_three(z, ant='+y', y_ads=-22):   # SuperMini, TP4056, ADS1220 su un piano sopra la piastra
    return [part('ads', -38, y_ads, z), part('tp', -16, -10, z, usb='-y' if False else '+x'), part('sm', 14, -8, z, usb='-x' if ant == '+x' else '+x')]

C = []
C.append(dict(name='Capsula flottante', fam='A · scocca intera, cella flottante',
    shell=[box(-44, 44, -46, 48, -5.5, 18, 6)],
    parts=[part('bat', -12.5, -16, 4, rot=True), part('ads', -10, -44, -2), part('tp', 14, -44, -2, usb='+x'), part('sm', -42, 27, 0, usb='-x'), part('sw', -32, -44, -2)],
    fix=[], float=[(-20, -20), (-20, 20), (20, -20), (20, 20)],
    gap='pattini 0,3 · colonnine nelle tacche ±0,1 · coperchio +0,6',
    idea='Erede Crimpdeq: la piastra appoggia su 4 pattini, colonnine nelle 4 tacche con 0,1 mm di gioco; batteria sulla faccia nuda, non premuta; occhielli fuori da fessure a U.',
    cell='4 pattini + colonnine nelle tacche (gioco radiale 0,1), coperchio 0,6 sopra.', elec='ADS1220 e TP4056 nella fascia −Y vicino all’uscita fili; SuperMini nella fascia +Y, antenna a 16 mm dal bordo della piastra (la fascia allarga la scocca).',
    open='4 viti svasate nelle colonnine, coperchio dall’alto.', print='base e coperchio piatti, senza supporti; F170 o PETG.',
    pro='metodo provato su questa cella; regole chiare di gioco.', risk='il moschettone che preme sulle fessure spinge la scocca sulla piastra; la fascia +Y per l’antenna allarga la scocca a ~94 mm.',
    fav='bassa probabilità di sorprese, uso con moschettone.', excl='altezza < 25 mm.'))
C.append(dict(name='Carta piatta', fam='A · scocca intera, cella flottante',
    shell=[box(-46, 46, -22, 60, -4.5, 12, 5)],
    parts=[part('bat', -40, 24, 0), part('sm', 21, 40, 0, usb='+x'), part('tp', -8, 24, 0, usb='+y'), part('ads', -12, -21, 4.4), part('sw', 30, 21, 0)],
    fix=[(-20, -20), (-20, 20)], float=[(20, -20), (20, 20)],
    gap='lato libero: colonnine con 0,5 di gioco',
    idea='Come il Frez Dyno: tutto sullo stesso piano, batteria e schede di fianco alla piastra. Si porta in tasca.',
    cell='pattini; una coppia di tacche fa da guida, l’altra ha gioco.', elec='schede nella metà +Y, SuperMini con l’antenna nell’angolo lontano dal metallo; ADS1220 sopra l’uscita fili.',
    open='4 viti o bordo a scatto.', print='due gusci piatti; ottima su F170 con pareti da 1,6.', pro='piattissima; la batteria non pesa sulla piastra.', risk='larga; il coperchio grande può flettere sulla piastra.',
    fav='piatta, da tasca.', excl='larghezza massima < 60 mm.'))
C.append(dict(name='Ciottolo', fam='A · scocca intera, cella flottante',
    shell=[oval(50, 46, -6, 20, 0, 2)],
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('sm', -11, 27, 0, usb='+x'), part('tp', 14, -38, -2, usb='+x'), part('ads', -10, -42, -2)],
    float=[(-20, -20), (-20, 20), (20, -20), (20, 20)], gap='flottante come la 01',
    idea='Guscio ovale senza spigoli, occhielli da due fessure assiali. In mano è morbido, nello zaino non si impiglia.',
    cell='flottante su pattini e colonnine.', elec='SuperMini nella bombatura +Y, ADS1220 nella bombatura −Y sopra l’uscita fili.', open='baionetta ¼ di giro o 2 viti.',
    print='cupola: supporti o stampa in due metà; ASA/PETG.', pro='cadute e zaino; bello in mano.', risk='fessure grandi: entra magnesite; baionetta da tarare.', fav='cadute, estetica.', excl='tempo di stampa ridotto.'))
C.append(dict(name='Tubo con tappi', fam='A · scocca intera, cella flottante',
    shell=[tube(-46, 46, 26, 0, 4)],
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('sm', -11, -9, 15.2, usb='+x'), part('tp', -14, -8.6, 19.8, usb='+x'), part('ads', -10, -11, -13.5)],
    float=[(-20, -20), (-20, 20), (20, -20), (20, 20)], notes=[('side', -43, 26, 'tappo'), ('side', 43, 26, 'tappo')],
    gap='guide interne, piastra libera',
    idea='Tubo Ø52 coassiale alla cella con tappi filettati; per corde e carrucole, scivola sugli spigoli.',
    cell='due guide interne; la piastra scorre libera nel tubo.', elec='batteria sulla piastra, schede su mezzaluna sopra; ADS1220 sotto, vicino all’uscita fili.',
    open='tappi a vite con fessura per la cella.', print='tubo stampato in verticale senza supporti; filetti in PETG/ASA, non PLA.', pro='rotondo, chiuso, scorre su corde.', risk='antenna vicina alla piastra; i tappi ostacolano il moschettone.',
    fav='carrucola, blocco con corda.', excl='uso con moschettone diretto.'))
C.append(dict(name='Monoscocca a tunnel', fam='A · scocca intera, cella flottante',
    shell=[poly(top=[(-47, -40), (47, -40), (47, 48), (-47, 48)], side=[(-47, -6), (47, -6), (47, 16), (30, 22), (-30, 22), (-47, 16)], sec=[(-40, -6), (48, -6), (48, 14), (30, 22), (-25, 22), (-40, 16)])],
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('sm', -11, 27, 4, usb='+x'), part('tp', 14, -38, -3, usb='+x'), part('ads', -10, -38, -3), part('sw', -38, 27, 0)],
    float=[(-20, -20), (20, -20), (-20, 20), (20, 20)], notes=[('top', -38, -32, 'botola'), ('top', 0, 36, 'colmo')], gap='inserto con gioco, botola sotto',
    idea='Un corpo solo con due tunnel a U per i moschettoni; si monta da una botola sotto. Poche giunzioni per la magnesite.',
    cell='inserto scorrevole fissato a un’estremità, piastra flottante.', elec='SuperMini alta nel colmo +Y, ADS1220 basso a −Y.', open='botola imperdibile sotto.',
    print='serve F170 con supporti solubili (cavità chiusa).', pro='liscia, poche fessure.', risk='supporti da sciogliere; rimontaggio difficile.', fav='F170 disponibile, chiusura alla polvere.', excl='solo FDM senza supporti solubili.'))
C.append(dict(name='Tonda a baionetta', fam='A · scocca intera, cella flottante',
    shell=[disc(47, -6, 18)],
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('sm', -11, 26, 0, usb='+x'), part('tp', 12, -40, -2, usb='+x'), part('ads', -10, -42, -2)],
    float=[(-20, -20), (20, -20), (-20, 20), (20, 20)], gap='coperchio girevole, cella flottante',
    idea='Disco Ø92 con coperchio a quarto di giro; giunzione circolare chiusa, fessure per i due occhielli.',
    cell='flottante.', elec='SuperMini sul bordo +Y, ADS1220 e TP4056 sulla mezzaluna −Y.', open='¼ di giro con scatto.', print='alette precise: ideale F170.', pro='giunzione chiusa, gira senza viti.', risk='in che posizione chiude rispetto alle fessure; tolleranze.', fav='F170, aperture frequenti.', excl='FDM grossolana.'))
# B
C.append(dict(name='Mezza calotta v2', fam='B · pod fissato a un’estremità',
    shell=[box(-46, 28, -34, 48, -3, 19, 5)],
    parts=[part('ads', -24, -33, 4.8), part('bat', -12.5, -10, 5.2, rot=True), part('sm', 3, 27, 0, usb='+x'), part('tp', -2, -32, 4.8, usb='+x')],
    fix=[(-20, -20), (-20, 20)], float=[], gap='lato libero ≥ 1,0 mm, niente schiuma sulla metà libera',
    idea='Il kit BX migliorato: pod stretto solo sulle tacche a x = −20, guscio rigido sopra estensimetri e metà libera con almeno 1 mm d’aria.',
    cell='rondella/morsa solo alla coppia di tacche −X.', elec='ADS1220 sopra l’uscita fili, SuperMini nella fascia +Y con l’antenna a 16 mm dal bordo della piastra; TP4056 e SuperMini con la USB-C sulla stessa faccia +X.', open='4 M2 svasate, coperchio dall’alto.',
    print='flusso di lavoro esistente, controlli e pezzo di prova.', pro='riusa CAD, controlli e pezzo di prova; prova diretta dell’ipotesi dello zero.', risk='lo zero che si sposta va dimostrato risolto; la fascia +Y allarga il pod.',
    fav='riuso, velocità.', excl='—'))
C.append(dict(name='Sella a scatto', removed='tolta: la sella sta sull’occhiello −X e copre il foro del moschettone; nei due rebbi ai lati del foro (13 mm) le schede non entrano'))
C.append(dict(name='Sidecar', fam='B · pod fissato a un’estremità',
    shell=[box(-44, 48, -68, -22, -2, 14, 5), box(-28, -12, -24, 24, -3, 8, 2)],
    parts=[part('ads', -10, -45, 0), part('tp', 16, -40, 0, usb='+x'), part('bat', 14, -66, 0), part('sm', -42, -65, 0, usb='-x'), part('sw', -38, -40, 0)],
    fix=[(-20, 20), (-20, -20)], gap='piastra libera tranne il manicotto a x = −20',
    idea='Pod lungo il bordo −Y, dove escono i fili; la piastra resta tutta libera tranne un manicotto attorno alla coppia di tacche −X.',
    cell='manicotto su una coppia di tacche.', elec='tutta l’elettronica fuori dalla piastra; ADS1220 proprio davanti all’uscita dei fili, SuperMini nell’angolo lontano con l’antenna a ~40 mm dal metallo.', open='2 viti.',
    print='piatta, ottima su F170.', pro='radio migliore in un pezzo solo; sottile.', risk='asimmetrica; leva sul manicotto.', fav='sottile e radio pulita.', excl='larghezza massima < 90.'))
C.append(dict(name='Pinna', fam='B · pod fissato a un’estremità',
    shell=[box(-26, 16, -35, 24, -3, 17, 4), poly(side=[(-14, 17), (12, 17), (6, 47), (-8, 47)], sec=[(-6, 17), (6, 17), (4, 47), (-4, 47)], top=[(-14, -6), (12, -6), (12, 6), (-14, 6)])],
    parts=[part('ads', -10, -33, 4.8), part('bat', -12.5, -10.9, 4.8, rot=True), part('tp', -14, -33, 8.2, usb='+x'), part('sm', -12, -2.2, 20, usb='+x')],
    fix=[(-20, -20), (-20, 20)], ant_note=(26, 'SuperMini in piedi nella pinna: antenna ~26 mm sopra la piastra (schematizzata orizzontale)'),
    idea='Pod al centro, fissato alle tacche −X, con una pinna verticale da ~30 mm che porta la SuperMini in alto, lontana dal metallo; gli occhielli restano liberi.',
    cell='morsa a x = −20.', elec='ADS1220 e batteria nel pod basso; SuperMini in piedi nella pinna.', open='2 viti + pinna a incastro.', print='pinna stampata in verticale.',
    pro='grande margine radio, LED ben visibile.', risk='si impiglia; sbilanciata.', fav='problemi radio che non spariscono.', excl='zaino, cadute.'))
C.append(dict(name='Pod gemelli', removed='tolta: i due pod stanno sugli occhielli e li coprono; ai lati dei fori non c’è posto per batteria e schede'))
C.append(dict(name='Sci', fam='B · pod fissato a un’estremità',
    shell=[box(-44, 44, -42, -18, -3, 14, 4), box(-44, 44, 18, 48, -3, 14, 4), box(-30, -10, -18, 18, 4.5, 8, 1)],
    parts=[part('ads', -10, -42, 0), part('tp', 14, -40, 0, usb='+x'), part('bat', -42, 22, 0), part('sm', 18, 28, 0, usb='+x'), part('sw', -34, -40, 0)],
    fix=[(-20, -20), (-20, 20)], gap='vita da 32 mm sopra la piastra; x = +20 libero',
    idea='Due pattini piatti ai lati della piastra, uniti da una vita stretta all’estremità −X; occhielli tutti scoperti.',
    cell='scarpette sulle tacche a x = −20; metà +X libera.', elec='ADS1220 e TP4056 nel pattino −Y, batteria e SuperMini nel pattino +Y.', open='4 M2.',
    print='base e coperchio piatti.', pro='bassa, semplice, occhielli liberi.', risk='la vita stretta flette; fili che attraversano la vita.', fav='altezza minima, cordino.', excl='larghezza massima < 85.'))
C.append(dict(name='Chiglia', fam='B · pod fissato a un’estremità',
    shell=[poly(top=[(-46, -24), (46, -24), (46, 48), (-46, 48)], side=[(-46, 18), (46, 18), (46, 0), (30, -12), (-30, -12), (-46, 0)], sec=[(-24, 18), (48, 18), (48, 4), (20, -12), (0, -12), (-24, 0)])],
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('ads', -10, -23, -10), part('tp', -14, 2, -10, usb='+x'), part('sm', 6, 27, 4, usb='+x')],
    fix=[(-20, -20), (-20, 20)], notes=[('side', 0, -9, 'chiglia sacrificabile')],
    idea='Sezione a barca: tetto sottile e una chiglia a V sotto che protegge il fondo e fa da pattino.',
    cell='scarpa fissa a un’estremità; la chiglia non tocca la metà libera.', elec='ADS1220 sotto il bordo −Y, TP4056 nella chiglia, SuperMini su un braccio +Y.', open='slitta sotto con vite imperdibile.',
    print='cuneo PETG + pattino TPU.', pro='il fondo si consuma, non la scocca.', risk='sporco e acqua sotto.', fav='protezione del fondo, appoggio a terra.', excl='blocco con cavità stretta.'))
# C
C.append(dict(name='Gabbia anti-urto', fam='C · protezione e accesso',
    shell=[poly(top=[[(-50, -44), (50, -44), (50, -38), (-50, -38)], [(-50, 38), (50, 38), (50, 44), (-50, 44)], [(-50, -44), (-44, -44), (-44, 44), (-50, 44)], [(44, -44), (50, -44), (50, 44), (44, 44)]],
               side=[[(-50, -5), (50, -5), (50, -1), (-50, -1)], [(-50, 22), (50, 22), (50, 26), (-50, 26)], [(-50, -5), (-46, -5), (-46, 26), (-50, 26)], [(46, -5), (50, -5), (50, 26), (46, 26)]],
               sec=[[(-44, -5), (44, -5), (44, -1), (-44, -1)], [(-44, 22), (44, 22), (44, 26), (-44, 26)], [(-44, -5), (-40, -5), (-40, 26), (-44, 26)], [(40, -5), (44, -5), (44, 26), (40, 26)]]), box(-30, 10, -36, 30, -3, 20, 3)],
    parts=[part('ads', -28, -35, 4.8), part('bat', -12.5, -12, 5, rot=True), part('tp', 10.5, -38, -3, usb='+x'), part('sm', -22, 20, 15.5, usb='-x')],
    fix=[(-20, -20), (-20, 20)], notes=[('top', 30, 41, 'costole da 4 mm sostituibili')],
    idea='Binari aperti attorno a tutto il dinamometro con costole da 4 mm che si rompono al posto della scocca; al centro un “mattone” elettronico estraibile.',
    cell='culla fissata a un’estremità; la gabbia gira attorno all’occhiello libero senza toccarlo.', elec='mattone centrale: ADS1220 al lato −Y, SuperMini sul bordo +Y.', open='mattone a perno.', print='binari piatti PETG/ASA, costole a parte.',
    pro='urti assorbiti dai ricambi.', risk='si impiglia, magnesite tra le costole.', fav='cadute frequenti.', excl='tasca, superficie liscia.'))
C.append(dict(name='Lunchbox incernierata', fam='C · protezione e accesso',
    extra=[('rect', 'top', -47, 46.5, 47, 49.5), ('rect', 'sec', 45.5, 18, 50, 21), ('line', 'sec', [(48, 20), (48, 60), (44, 60), (44, 20)], (60, 70, 85), 2, 'dash')],
    shell=[box(-47, 47, -42, 48, -5, 20, 5)],
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('ads', -10, -41, -3), part('tp', 14, -41, -3, usb='+x'), part('sm', 12, 27, 0, usb='+x'), part('sw', -38, -36, -3)],
    fix=[(-20, -20), (-20, 20)], notes=[('top', -24, 44, 'cerniera'), ('top', -24, -39, 'gancio')],
    idea='Coperchio a scatola da pranzo che si apre a 90° con cerniera e gancio: si guarda dentro senza staccare niente.',
    cell='sede fissa a un’estremità; il gancio è del coperchio, non stringe la piastra.', elec='base fissa con tutte le schede, SuperMini nell’angolo +Y.', open='cerniera con perno + 1 gancio.', print='ASA; cerniera stampata a parte con perno in plastica.',
    pro='controllo e riparazione al volo.', risk='gancio e cerniera si usurano, polvere.', fav='aperture frequenti.', excl='massima compattezza.'))
C.append(dict(name='Torta a strati', fam='C · protezione e accesso',
    extra=[('line', 'side', [(-46, z), (46, z)], (90, 96, 106), 1) for z in range(-2, 20, 3)] + [('line', 'sec', [(-44, z), (48, z)], (90, 96, 106), 1) for z in range(-2, 20, 3)] + [('ell', 'top', x, y, 2) for x in (-42, 42) for y in (-40, 44)],
    shell=[box(-46, 46, -44, 48, -5, 20, 1)],
    parts=[part('bat', -12.5, -16, 4.6, rot=True), part('ads', -10, -42, -2), part('tp', 14, -39, -2, usb='+x'), part('sm', 12, 27, 0, usb='+x')],
    fix=[(-38, -36), (-38, 36), (38, -36), (38, 36)], notes=[('side', 0, 20, 'lastre da 3 mm impilate'), ('top', 0, 37, 'bulloni fuori dalla zona antenna')],
    load=(0, 'bulloni passanti solo all’estremità −X sulla cella; le lastre attorno non toccano la metà libera'),
    idea='Lastre piatte da 2–3 mm con le tasche tagliate strato per strato, impilate e strette da bulloni passanti.',
    cell='bulloni a un’estremità.', elec='come la 01, ma ogni strato ha le sue tasche.', open='bulloni.', print='solo strati piatti: qualunque stampante o taglio laser.',
    pro='modifiche velocissime.', risk='molte giunzioni per la polvere.', fav='taglio laser disponibile, iterare in fretta.', excl='ergonomia morbida.'))
C.append(dict(name='Paraurti TPU', fam='C · protezione e accesso',
    shell=[box(-52, 52, -50, 52, -9, 22, 9, 'tpu'), box(-44, 44, -46, 48, -5.5, 18, 6)],
    parts=[part('bat', -12.5, -16, 4, rot=True), part('ads', -10, -44, -2), part('tp', 14, -44, -2, usb='+x'), part('sm', -42, 27, 0, usb='-x')],
    float=[(-20, -20), (-20, 20), (20, -20), (20, 20)],
    idea='Telaio rigido (la 01 o la 07) con angoli e testate in TPU agganciati solo alla scocca; imbottisce anche i bordi delle fessure.',
    cell='come la base.', elec='come la base.', open='come la base; i paraurti si sfilano.', print='due materiali: PETG/ASA + TPU 95A.',
    pro='cadute e colpi del moschettone.', risk='più pezzi, +4 mm per lato.', fav='cadute, moschettone che sbatte.', excl='ingombro minimo.'))
C.append(dict(name='Stivale in TPU', fam='C · protezione e accesso',
    shell=[box(-48, 30, -38, 52, -7, 22, 10, 'tpu'), box(-44, 26, -34, 48, -3, 19, 5)],
    parts=[part('ads', -24, -33, 4.8), part('bat', -12.5, -10, 5.2, rot=True), part('sm', 2, 27, 0, usb='+x'), part('tp', -2, -32, 4.8, usb='+x')],
    fix=[(-20, -20), (-20, 20)], load=(0, 'la pelle non deve stringere né unire le due metà: si ferma prima dell’occhiello +X'),
    idea='Pelle elastica in TPU sopra un pod rigido; presa morbida, silenziosa nello zaino, si lava.',
    cell='culla rigida interna a un’estremità.', elec='come la 07, sotto la pelle; antenna sotto TPU sottile, mai sotto parti metalliche.', open='si sfila la pelle, poi una vite.', print='TPU lento da stampare + PETG.',
    pro='presa, silenzio, pulizia.', risk='la pelle migra o stringe le porte.', fav='urti, pulizia.', excl='zero perfetto, se la pelle non è trattenuta.'))
C.append(dict(name='Cassaforte asciutta', fam='C · protezione e accesso',
    shell=[box(-46, 48, -70, -22, -3, 16, 5), box(-30, -8, -24, 22, -3, 9, 2)],
    parts=[part('ads', -10, -42, 0), part('bat', -16, -69, 0), part('tp', 18, -42, 0, usb='+x'), part('sm', -44, -68, 0, usb='-x')],
    fix=[(-20, -20), (-20, 20)], notes=[('top', 0, -68, 'guarnizione'), ('top', -19, -26, 'membrana fili')],
    wire_note='i fili entrano da una membrana morbida subito nella camera dell’ADS1220',
    idea='Scatola con guarnizione accanto al bordo −Y della piastra; gli occhielli restano fuori dal volume chiuso; i fili entrano da una membrana.',
    cell='flangia a un’estremità; ansa dei fili senza pressacavo sulla resina.', elec='camera chiusa: ADS1220 vicino all’ingresso fili, SuperMini nell’angolo libero.', open='4 viti con battute che limitano la compressione.', print='ABS-M30/ASA, piano della guarnizione pulito.',
    pro='magnesite fuori.', risk='tiro sulla membrana; calore in carica; nessuna promessa IP.', fav='polvere, uso raro della USB dati.', excl='USB dati usata ogni giorno.'))
C.append(dict(name='Coperchio magnetico', fam='C · protezione e accesso',
    extra=[('ell', 'top', x, y, 3, ((90, 90, 100, 255), (20, 20, 25))) for x in (-40, 40) for y in (-42, 44)],
    shell=[box(-44, 44, -46, 48, -5.5, 18, 6)],
    parts=[part('bat', -12.5, -16, 4, rot=True), part('ads', -10, -44, -2), part('tp', 14, -44, -2, usb='+x'), part('sm', -42, 27, 0, usb='-x')],
    float=[(-20, -20), (-20, 20), (20, -20), (20, 20)], fix=[(-40, -42), (40, -42), (-40, 44), (40, 44)], notes=[('top', 0, -36, 'magneti Ø6 × 2 negli angoli')],
    idea='Come la 01, ma il coperchio è tenuto da 4 magneti Ø6 × 2 negli angoli: si apre all’istante.',
    cell='flottante.', elec='come la 01; magneti a ≥ 15 mm dall’antenna.', open='si stacca tirando.', print='pausa di stampa per inserire i magneti.', pro='accesso alla batteria immediato.', risk='trucioli di ferro; coperchio perso in una caduta.', fav='aperture frequenti.', excl='cadute.'))
C.append(dict(name='Conchiglia con O-ring', fam='C · protezione e accesso',
    extra=[('rect', 'top', x - 1.6, -47, x + 1.6, 49, ((40, 40, 45, 230), (0, 0, 0))) for x in (-33, 33)] + [('rect', 'side', x - 1.6, -7, x + 1.6, 19.5, ((40, 40, 45, 230), (0, 0, 0))) for x in (-33, 33)],
    shell=[box(-44, 44, -46, 48, -5.5, 18, 8)],
    parts=[part('bat', -12.5, -16, 4, rot=True), part('ads', -10, -44, -2), part('tp', 14, -44, -2, usb='+x'), part('sm', -42, 27, 0, usb='-x')],
    float=[(-20, -20), (-20, 20), (20, -20), (20, 20)], notes=[('top', -33, -8, 'O-ring'), ('top', 33, -8, 'O-ring')],
    load=(0, 'battute rigide fermano i gusci prima della piastra: l’O-ring non deve precaricare la cella'),
    idea='Due metà tenute da 2 O-ring in silicone nelle gole; si apre sfilando gli anelli, senza attrezzi.',
    cell='flottante; battute che fermano i gusci.', elec='come la 01.', open='si sfilano gli O-ring.', print='due pezzi piatti.', pro='senza attrezzi, apertura facile.', risk='precarico degli O-ring; scorrimento nel tempo.', fav='aperture frequenti.', excl='uso lungo sotto tensione.'))
# D
C.append(dict(name='Pod a cavo', fam='D · elettronica modulare o staccata',
    extra=[('line', 'top', [(-12, 22), (-12, 26), (-6, 28), (-14, 30), (-8, 32), (-12, 34)], (40, 40, 50), 4)],
    shell=[box(-44, 2, -35, 22, -4, 12, 4), box(-30, 40, 34, 60, -2, 20, 5)],
    parts=[part('ads', -20, -33, 4.6), part('flt', -38, -24, 4.6), part('bat', -28, 35, 0), part('sm', 8, 36, 6, usb='+x'), part('tp', -26, 42, 10.5, usb='-x')],
    fix=[(-20, -20), (-20, 20)], notes=[('top', -10, 28, '≈ cavo digitale 15–30 cm (accorciato)')],
    ant_note=(40, 'pod lontano 15–30 cm: antenna lontana da cella e fili analogici'),
    idea='Sulla cella solo un guscio sugli estensimetri con l’ADS1220; un cavo digitale porta SPI e alimentazione a un pod in tasca o appeso.',
    cell='guscio su una coppia di tacche.', elec='fili analogici cortissimi; nel cavo solo SPI e 3V3; pod con SuperMini, batteria e TP4056.', open='pod a 2 viti.', print='due pezzi piccoli.',
    pro='radio migliore; banco di diagnosi per zero e picchi.', risk='cavo che si impiglia; SPI su cavo lungo (rallentare il clock).', fav='diagnosi, banco.', excl='pezzo unico.'))
C.append(dict(name='Cartuccia', fam='D · elettronica modulare o staccata',
    extra=[('rect', 'top', -24, 21, -14, 24, ((40, 40, 45, 255), (0, 0, 0))), ('line', 'top', [(46, 58), (60, 58)], (40, 40, 50), 4)],
    shell=[box(-44, 0, -35, 22, -3, 12, 4), box(-44, 44, 22, 64, -2, 20, 5)],
    parts=[part('ads', -22, -33, 4.8), part('bat', -30, 36, 0), part('tp', 14, 24, 0, usb='+x'), part('sm', 18, 44, 0, usb='+x'), part('flt', -38, -24, 4.8)],
    fix=[(-20, -20), (-20, 20)], notes=[('top', -20, 30, 'connettore 7 poli'), ('top', 30, 61, 'cassetto estraibile →')],
    idea='Cassetto estraibile con SuperMini, TP4056 e batteria; sulla cella resta un supporto con l’ADS1220 e un connettore.',
    cell='supporto su una coppia di tacche.', elec='ADS1220 fisso all’uscita fili; antenna sul bordo esterno del cassetto.', open='cassetto a scatto (c’è già la slitta nel repo).', print='slitta a coda di rondine: pezzo di prova.',
    pro='la stessa cartuccia su WH-C100 e WH-C06; si ripara.', risk='rumore e gioco del connettore.', fav='due celle, manutenzione.', excl='meno pezzi possibile.'))
C.append(dict(name='Mattone batteria', fam='D · elettronica modulare o staccata',
    extra=[('rect', 'top', -14, 46.5, 14, 49.5, ((200, 160, 40, 255), (120, 90, 0)))],
    shell=[box(-44, 44, -46, 48, -4, 14, 5), box(-22, 22, 48, 81, -4, 18, 4)],
    parts=[part('ads', -10, -44, -2), part('sm', -42, 27, 0, usb='-x'), part('bat', -16, 52, -2), part('tp', -14, 52, 8.5, usb='+x'), part('sw', 14, -40, -2)],
    float=[(-20, -20), (-20, 20), (20, -20), (20, 20)], notes=[('top', 0, 60, 'pacco staccabile con la sua USB-C')],
    idea='Batteria e caricatore in un pacco 44 × 33 × 22 che si stacca e si ricarica da solo; se ne tiene uno di scorta.',
    cell='dorsale fissata a un’estremità / flottante.', elec='ADS1220 all’uscita fili; SuperMini sul bordo +X; pacco con contatti.', open='contatti + gancio.', print='PETG/ASA, guide.',
    pro='ricambio istantaneo, nessun cavo da scocca.', risk='contatti; più ingombro.', fav='ricarica fuori dal dinamometro.', excl='un solo pezzo, niente connettori.'))
C.append(dict(name='Duplex', fam='D · elettronica modulare o staccata',
    extra=[('line', 'side', [(-30, -16), (30, -16)], (200, 40, 40), 4), ('line', 'sec', [(-16, -16), (16, -16)], (200, 40, 40), 4)],
    shell=[box(-44, 44, -34, 48, -16, 14, 5)],
    parts=[part('bat', -12.5, -16, -14, rot=True), part('ads', -24, -33, 5.2), part('tp', -2, -32, 5.2, usb='+x'), part('sm', 18, 27, 0, usb='+x')],
    fix=[(-20, -20), (-20, 20)], notes=[('side', 0, -10, 'vano batteria con sportello sotto')],
    load=(0, 'batteria sotto la piastra: il suo vano non deve toccare la copertura degli estensimetri'),
    idea='Due vani sovrapposti: sopra la piastra e la radio, sotto la batteria con il suo sportello. Si cambia la batteria senza toccare la cella.',
    cell='forcella a un’estremità, nessun appoggio sulla metà libera.', elec='ADS1220 sull’uscita fili, SuperMini in alto +Y.', open='sportello sotto + viti sopra.', print='gusci piatti PETG.', pro='batteria accessibile.', risk='più spessa.', fav='batteria da sostituire sul campo.', excl='altezza ≤ 30.'))
# E
C.append(dict(name='Blocco da trazione', fam='E · integrata nell’uso',
    shell=[box(-60, 60, -42, 52, -24, 26, 6, 'host'), box(-44, 30, -34, 48, -4, 20, 4)],
    parts=[part('ads', -24, -33, 4.8), part('bat', -12.5, -10, 5, rot=True), part('sm', 5, 27, 0, usb='+x'), part('tp', -2, -32, 4.8, usb='+x')],
    fix=[(-20, -20), (-20, 20)], notes=[('top', 45, -36, 'presa 20 mm'), ('side', 50, -18, 'bullone in acciaio → occhiello')],
    load=(0, 'la forza deve andare dall’occhiello a un bullone o fettuccia d’acciaio, mai attraverso la plastica'),
    idea='La scocca è anche un blocco da trazione con presa da 20 mm o a pinza; il pod sta in una nicchia.',
    cell='pod a un’estremità; il blocco è collegato all’occhiello con acciaio.', elec='antenna lontana dalla mano.', open='viti.', print='riempimento pieno nel blocco.',
    pro='un solo attrezzo per i no-hang.', risk='plastica vicino alla catena di carico: sicurezza.', fav='allenamento con blocco.', excl='carico di persone (mai).'))
C.append(dict(name='Stazione a muro', fam='E · integrata nell’uso',
    extra=[('line', 'top', [(-20, 22), (-20, 30)], (40, 40, 50), 4), ('rect', 'top', -24, 26, -16, 30, ((40, 40, 45, 255), (0, 0, 0)))],
    shell=[box(-70, 70, 30, 60, -10, 30, 6, 'host'), box(-44, 2, -35, 22, -4, 12, 4)],
    parts=[part('ads', -20, -33, 4.6), part('sm', -30, 40, 5, usb='+x'), part('bat', 0, 33, 0), part('tp', 36, 38, 0, usb='+x')],
    fix=[(-20, -20), (-20, 20)], notes=[('top', 0, 56, 'scatola a muro o sotto la trave'), ('top', -20, 27, 'connettore JST 4 poli')],
    ant_note=(30, 'antenna nella scatola a muro, lontana dalla cella'),
    idea='Scatola dell’elettronica fissa al muro o alla trave; la cella con il suo ADS1220 si collega con un connettore.',
    cell='coperchio sull’ADS1220 a un’estremità.', elec='scatola fissa; sulla cella solo l’analogico.', open='viti.', print='qualunque.',
    pro='casa: cambio cella al volo, ricarica fissa.', risk='non si porta in giro; rumore del connettore.', fav='postazione fissa a casa.', excl='portatile.'))
C.append(dict(name='Fodero in tessuto', fam='E · integrata nell’uso',
    shell=[box(-48, 40, -44, 50, -6, 26, 10, 'fabric'), box(-44, 26, -34, 22, -3, 12, 3)],
    parts=[part('ads', -24, -33, 4.8), part('bat', -16, 23, 0), part('sm', -10, 25, 12, usb='+x'), part('tp', -44, 24, 0, usb='-x')],
    fix=[(-20, -20), (-20, 20)], load=(0, 'il fodero è cucito solo alla visiera; nessuna cinghia tra gli occhielli'),
    idea='Fodero imbottito con una visiera rigida sugli estensimetri e una tasca per la batteria; si stacca dallo zaino al volo.',
    cell='visiera rigida su un’estremità.', elec='ADS1220 nella visiera; SuperMini sul rinforzo esterno.', open='velcro.', print='visiera PETG + tessuto cucito.', pro='silenzioso, morbido.', risk='trattiene magnesite, la tasca cede.', fav='zaino, comfort.', excl='lavabile o rigido.'))
# F
C.append(dict(name='Scocca originale WH-C100', fam='F · riuso e fabbricazione diversa',
    shell=[box(-52, 52, -40, 45, -12, 28, 10)],
    parts=[part('bat', -16, 20, 4.6), part('ads', -12, -38, -6), part('tp', 18, 24, 6, usb='+x'), part('sm', -42, 22, 12, usb='+y')],
    fix=[(-20, -20), (-20, 20), (20, -20), (20, 20)], notes=[('top', 0, 38, 'ex vano pile e display'), ('top', 0, -32, 'misure dalla scocca vera')],
    load=(0, 'interfaccia di fabbrica: va verificato che non stringa le due metà'),
    idea='Guscio WH-C100 di fabbrica; un vassoio stampato prende il posto di pile e display. Variante: modulo “zainetto” sul retro.',
    cell='fissaggio di fabbrica.', elec='SuperMini girata verso la finestra del display, lontano dalla piastra.', open='viti originali.', print='solo il vassoio.',
    pro='zero CAD della scocca; tensr lo fa (80 Hz).', risk='non sappiamo se la LiPo ci sta; antenna vicina al metallo.', fav='hai già la scocca, vuoi fare subito.', excl='compattezza, 1000 Hz con margine radio.'))
C.append(dict(name='Scatola elettrica da negozio', fam='F · riuso e fabbricazione diversa',
    shell=[box(-48, 48, -76, -22, -6, 32, 3), box(-28, -8, -24, 22, -3, 9, 2)],
    parts=[part('ads', -10, -42, 0), part('bat', -16, -74, 0), part('tp', 18, -44, 0, usb='+x'), part('sm', -46, -74, 0, usb='-x')],
    fix=[(-20, -20), (-20, 20)], notes=[('top', 0, -72, 'scatola di derivazione ~96 × 54 × 38'), ('top', -18, 12, 'adattatore stampato')],
    idea='Una scatola di derivazione da negozio accanto alla cella, fissata con un adattatore stampato a un’estremità.',
    cell='adattatore su una coppia di tacche.', elec='scatola sul lato −Y, dove escono i fili: ADS1220 subito all’ingresso, antenna nell’angolo esterno.', open='coperchio a viti di serie.', print='solo l’adattatore.',
    pro='pochi pezzi stampati, ricambi a pochi euro.', risk='grossa; misure della scatola da trovare.', fav='niente stampa lunga, attrezzi semplici.', excl='aspetto integrato, poca larghezza.'))

# G · i disegni dell'utente (case/*.scad), portati sulla WH-C100 così come sono: dove non rispettano le regole lo dicono i bollini
C.append(dict(name='Il tuo kit BX + KCD11, adattato', fam='G · i tuoi disegni sulla WH-C100',
    shell=[poly(top=[(-37, -34), (43, -34), (43, 34), (-37, 34)], side=[(-37, -3), (43, -3), (43, 19.7), (16, 19.7), (4, 25.2), (-37, 25.2)], sec=[(-34, -3), (34, -3), (34, 25.2), (-34, 25.2)])],
    parts=[part('bat', -12.5, -16, 6, rot=True), part('ads', -34, -33, 6), part('sw', -34, 12, 4), part('sm', 19.5, 11.5, 6, usb='+x'), part('tp', 14, -28.8, 6, usb='+x')],
    fix=[(-20, -20), (-20, 20)], notes=[('side', -16, 22, 'gobba: batteria + KCD11'), ('side', 30, 16, 'coda: due USB-C')],
    gap='dal kit BX: piano 0,5 sopra la cella; qui ≥ 1 mm sulla metà libera',
    idea='Il kit che hai stampato (case/open-crimp-bx-kcd11.scad): forma a onda, alta sopra batteria e KCD11, coda bassa con le due USB-C; fissato solo alle tacche −X. Sulla piastra corta della WH-C100 la scatola copre entrambi gli occhielli: servono le fessure a U, e le due schede della coda vanno spostate fuori dalla fessura (|y| > 11).',
    cell='perni nelle tacche a x = −20 + rondelle, come nel kit BX; metà libera con ≥ 1 mm d’aria.', elec='come nel kit: SuperMini e TP4056 affiancate nella coda, ADS1220 al lato −X; ma qui l’ADS1220 va sul lato −Y per stare vicino all’uscita dei fili.',
    open='4 M2×14 svasate da sotto, come ora.', print='stesso flusso del kit: base, piano, coperchio, prova.', pro='CAD, controlli e pezzo di prova già pronti; lo conosci.',
    risk='l’antenna della SuperMini resta sopra il bordo della piastra (lo stesso difetto di oggi); copre entrambi gli occhielli.', fav='riuso immediato.', excl='radio pulita senza filtro.'))
C.append(dict(name='Il tuo slitta + filtro, adattato', fam='G · i tuoi disegni sulla WH-C100',
    shell=[poly(top=[(-37, -36), (43, -36), (43, 34), (-37, 34)], side=[(-37, -3), (43, -3), (43, 19.7), (16, 19.7), (4, 24), (-37, 24)], sec=[(-36, -3), (34, -3), (34, 24), (-36, 24)])],
    parts=[part('bat', -12.5, -16, 6, rot=True), part('flt', -34, -35, 6), part('ads', -34, -35, 11), part('sm', 19.5, 11.5, 6, usb='+x'), part('tp', 14, -28.8, 6, usb='+x'), part('sw', -34, 21, 6)],
    fix=[(-20, -20), (-20, 20)], notes=[('top', -27, 30, 'levetta a slitta nella nicchia +Y'), ('side', -26, 9, 'filtro sotto l’ADS1220')],
    idea='La versione a slitta con il posto per il filtro (case/open-crimp-slitta.scad e open-crimp-wh-c06.scad): levetta SS12D00 incassata nel fianco, filtro su millefori sotto l’ADS1220 rialzato.',
    cell='come il kit BX: perni e rondelle alle tacche −X.', elec='ADS1220 rialzato sopra il filtro, sul lato −Y vicino all’uscita fili; coda con le due USB-C.', open='4 M2 svasate.', print='come il kit; la torretta della slitta è già provata nel CAD.',
    pro='interruttore che non si accende nello zaino; filtro già previsto.', risk='antenna sopra il bordo della piastra, come nel kit; copre gli occhielli (fessure a U).', fav='zaino, prova del filtro.', excl='radio pulita senza filtro.'))
C.append(dict(name='Il tuo sottile, adattato', fam='G · i tuoi disegni sulla WH-C100',
    shell=[poly(top=[(-37, -34), (43, -34), (43, 36), (-37, 36)], side=[(-37, -3), (43, -3), (43, 15.7), (-37, 15.7)], sec=[(-34, -3), (36, -3), (36, 15.7), (-34, 15.7)])],
    parts=[part('bat6', -12.5, -17.5, 5.5, rot=True), part('ads', -34, -33, 5.5), part('sm', 19.5, 13, 5.5, usb='+x'), part('tp', 14, -28.8, 5.5, usb='+x'), part('sw', -34, 23, 3)],
    fix=[(-20, -20), (-20, 20)],
    idea='La versione sottile (case/open-crimp-sottile.scad): LiPo piatta 602535 (6 × 25 × 35, 500 mAh) al posto della 102530, scatola quasi piatta, interruttore a slitta.',
    cell='perni e rondelle alle tacche −X.', elec='come la slitta, ma senza posto per il filtro; LiPo piatta sulla piastra.', open='4 M2 svasate.', print='come il kit.',
    pro='la più bassa dei tuoi: ~16 mm.', risk='500 mAh invece di 700; antenna sopra il bordo; niente filtro.', fav='altezza minima.', excl='autonomia lunga, filtro necessario.'))
C.append(dict(name='I tuoi studi di forma: fascia centrale', fam='G · i tuoi disegni sulla WH-C100',
    shell=[box(-24, 16, -46, 44, -6, 24, 8)],
    parts=[part('bat', -12.5, -10, 5, rot=True), part('ads', -23, -33, 5), part('tp', -2, -44, 5, rot=True, usb='-y'), part('sm', -9, 20, 15.5, rot=True, usb='+y')],
    fix=[(-20, -20), (-20, 20)], notes=[('top', -4, 40, 'profilo A/B/C dei tuoi studi')],
    idea='Dai tuoi studi (case/mockups.scad, capsula-fume.scad): una fascia stretta (~32–40 mm) che abbraccia la piastra tra i due occhielli, con le prese sui lati lunghi; tre profili: arrotondato (A), ottagonale con scanalature (B), pillola (C). Qui allungata fino alle tacche −X per avere un punto fisso.',
    cell='fissata alle tacche −X; la fascia passa attorno al centro della piastra con ≥ 1 mm d’aria (mai appoggiata sugli estensimetri).', elec='batteria al centro, ADS1220 e TP4056 sul lato −Y, SuperMini in alto verso +Y.', open='due metà a viti o a scatto.', print='superfici curve: supporti o stampa in due metà.',
    pro='gli occhielli sono completamente liberi; la più corta (40 mm); bella in mano.', risk='alta e larga (90 mm); l’antenna resta sopra il bordo della piastra; la fascia attorno agli estensimetri non deve toccarli.', fav='occhielli liberi, estetica.', excl='larghezza < 80.'))

C.append(dict(name='Impilata sopra la piastra', fam='H · stretta, tutto sopra e sotto la piastra',
    shell=[box(-44, 44, -25, 25, -8.5, 23.5, 6)],
    parts=[part('ads', -10, -11, -6.3), part('bat', -12.5, -16, 4, rot=True), part('tp', -14, -22.5, 14.6, usb='+x'), part('sm', -11.25, 4.5, 14.6, usb='-x'), part('sw', -42, 12, 4.6)],
    float=[(-20, -20), (-20, 20), (20, -20), (20, 20)], ant_note=(11.6, 'antenna a ~12 mm sopra la piastra: serve la radio a 0 dBm (o un’antenna a filo)'),
    notes=[('side', 0, -7.5, 'ADS1220 sotto la piastra, sopra l’uscita dei fili')],
    gap='sotto: ADS1220 a 1 mm dagli estensimetri · sopra: piano a 0,6 dalla LiPo',
    idea='Larga quanto la cella più le pareti (~50 mm), come la Crimpdeq: l’ADS1220 sotto la piastra proprio dove escono i fili, la LiPo appoggiata sulla piastra tra le due fessure, SuperMini e TP4056 su un piano sopra la LiPo.',
    cell='flottante come la 01: pattini, colonnine nelle tacche con 0,1 di gioco, niente che prema.', elec='tre piani: ADS1220 sotto, LiPo sulla piastra, schede sopra; fili della cella cortissimi.',
    open='4 viti M2 svasate nelle colonnine; coperchio dall’alto.', print='base e coperchio piatti; F170 o PETG.',
    pro='la più stretta e comoda in tasca; fili della cella cortissimi.', risk='più alta (~32, ~28 con la LiPo piatta); antenna sopra il metallo: va abbassata la potenza radio; la USB-C di carica si apre nella fessura +X.',
    fav='tasca, larghezza minima, uso vicino al telefono.', excl='radio a piena potenza lontano dal telefono.'))

assert len(C) == 35, len(C)


# dopo le risposte dell'utente (tasks/brainstorming-scocche-30-concetti.md): la rosa e perché gli altri sono esclusi
ROSA = {1, 2, 3, 5, 7, 23, 35}
ESCLUSI = {4: 'tubo: alto 52, i tappi ostacolano il moschettone', 6: 'tonda: larga 94, nessun vantaggio sulla 03',
           9: 'sidecar: larga 92 e asimmetrica', 10: 'pinna: si impiglia', 12: 'sci: giunzioni aperte alla magnesite', 13: 'chiglia: trattiene sporco sotto',
           14: 'gabbia: si impiglia, magnesite tra le costole', 15: 'lunchbox: pensata per aprire spesso', 16: 'torta a strati: molte giunzioni',
           17: 'paraurti: più grande (104 × 102)', 18: 'stivale TPU: la pelle può stringere la cella', 19: 'cassaforte: larga 92, membrana sui fili',
           20: 'magneti: pensata per aprire spesso, si apre cadendo', 21: 'O-ring: precarico sulla cella', 22: 'pod a cavo: cavo che si impiglia',
           24: 'mattone: contatti di potenza, più ingombro', 25: 'duplex: alta', 26: 'blocco: grande, plastica nella catena di carico',
           27: 'stazione: non si porta in giro', 28: 'fodero: trattiene magnesite', 29: 'scocca originale: grande, antenna vicina al metallo',
           30: 'scatola da negozio: grande', 31: 'tuo kit così com’è: antenna a 3 mm (migliorato nella 07)', 32: 'tuo slitta: antenna come la 31',
           33: 'tuo sottile: antenna come la 31 (la LiPo piatta resta un’opzione)', 34: 'tuoi studi a fascia: larga 90, antenna a 12 mm'}


def index(rows):
    fl = lambda v, good: '–' if v is None else (f'<b class="ok">{v:.0f}</b>' if good(v) else f'<b class="wa">{v:.0f}</b>')
    rows = sorted(rows, key=lambda r: (r['n'] not in ROSA, bool(r.get('removed')), r['n']))
    tag = lambda r: '<span class="ok">● ROSA</span> · ' if r['n'] in ROSA else (f'<span class="wa">esclusa: {ESCLUSI[r["n"]]}</span> · ' if r['n'] in ESCLUSI else '')
    cls = lambda r: '' if r['n'] in ROSA else ' class="x"'
    tr = ''.join((f'<tr{cls(r)}><td colspan="2"></td><td><b>{r["n"]:02d} · {r["name"]}</b><p>{r["removed"]}</p></td><td colspan="4"></td></tr>' if r.get('removed') else f'<tr{cls(r)}><td><a href="{r["n"]:02d}.png"><img src="{r["n"]:02d}.png" alt="Scheda {r["n"]:02d} {r["name"]}"></a></td><td><a href="3d/{r["n"]:02d}.png"><img class="d" src="3d/{r["n"]:02d}.png" alt="3D {r["n"]:02d} {r["name"]}"></a></td><td>{tag(r)}<b>{r["n"]:02d} · {r["name"]}</b><br><span>{r["fam"]}</span><p>{r["idea"]}</p></td>'
                 f'<td>{r["size"]}</td><td>{fl(r["ant"], lambda v: v >= 15)}</td><td>{fl(r["ads"], lambda v: v <= 15)}</td><td>{"✓" if r["load"] == 1 else "⚠"}</td></tr>') for r in rows)
    html = f'''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Open-Crimp · 30 concetti di scocca WH-C100</title>
<style>body{{font:15px/1.4 system-ui,sans-serif;margin:0;background:#f5f5f3;color:#1d232b}} .w{{max-width:1300px;margin:auto;padding:20px}}
table{{border-collapse:collapse;width:100%}} td,th{{border-bottom:1px solid #d9dbe0;padding:8px;vertical-align:top;text-align:left}} img{{width:380px;border:1px solid #ccc}} img.d{{width:230px;border:0}}
span{{color:#6b7380;font-size:13px}} p{{margin:6px 0 0;max-width:60ch}} .ok{{color:#14864a;font-weight:700}} .wa{{color:#b57600}} tr.x{{opacity:.45}} tr.x:hover{{opacity:1}}</style>
<div class="w"><h1>Concetti di scocca · cella WH-C100 (presunta 80 × 40 × 4)</h1>
<p>Schede rapide in scala con due viste 3D, stesso stile per tutte; i file <code>3d/NN.scad</code> si aprono in OpenSCAD e si girano a mano. Piano: <code>tasks/brainstorming-scocche-30-concetti.md</code>. Generate da <code>case/concetti/genera.py</code>. Antenna→metallo: regola ≥ 15 mm; ADS1220→uscita fili: regola ≤ 15 mm. Tutte hanno le fessure a U per gli occhielli: nessuna scocca o scheda copre i fori del moschettone. 31–34 sono i tuoi disegni portati sulla WH-C100.</p>
<p><b>Rosa scelta (7): 01, 02, 03, 05, 07, 23 e 35 impilata</b> · tavole complete: <a href="tavole/index.html">tavole/index.html</a>. Gli altri concetti restano sotto, sbiaditi, con il motivo dell’esclusione.</p><table><tr><th>Scheda</th><th>3D</th><th>Concetto</th><th>L × W × H mm</th><th>Antenna→metallo</th><th>ADS→fili</th><th>Carico</th></tr>{tr}</table></div></html>'''
    (OUT / 'index.html').write_text(html)


def controlla():
    """Coerenza dei 2D/3D: nessuna parte fuori dalla scocca, sovrapposta a un'altra, sulla cella/estensimetri o nella fessura di un occhiello."""
    ov = lambda a, b: all(min(a[i] + a[i + 3], b[i] + b[i + 3]) - max(a[i], b[i]) > 0.05 for i in range(3))
    errs = []
    for n, c in enumerate(C, 1):
        if c.get('removed'): continue
        bs = [(p['k'], p['b']) for p in c['parts']]; ex = extents(c)
        for i, (k, b) in enumerate(bs):
            if in_slot(b): errs.append(f'{n:02d} {k} nella fessura di un occhiello')
            if ov(b, (-40, -20, 0, 80, 40, 4)) or ov(b, (-7, -14.8, -2.5, 14, 21, 2.5)): errs.append(f'{n:02d} {k} sulla cella')
            errs += [f'{n:02d} {k} sopra {k2}' for k2, b2 in bs[i + 1:] if ov(b, b2)]
            x, y, z, dx, dy, dz = b
            if x < ex[0] - .1 or x + dx > ex[1] + .1 or y < ex[2] - .1 or y + dy > ex[3] + .1 or z < ex[4] - .1 or z + dz > ex[5] + .1: errs.append(f'{n:02d} {k} fuori dalla scocca')
    assert not errs, '\n'.join(errs)


if __name__ == '__main__':
    controlla()
    from concurrent.futures import ThreadPoolExecutor
    live = [(i + 1, c) for i, c in enumerate(C) if not c.get('removed')]
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda a: render3d(*a), live))
    for i, c in enumerate(C):
        if c.get('removed'):
            for f in (OUT / f'{i + 1:02d}.png', OUT / '3d' / f'{i + 1:02d}.png', OUT / '3d' / f'{i + 1:02d}b.png', OUT / '3d' / f'{i + 1:02d}.scad'): f.unlink(missing_ok=True)
    rows = [sheet(n, c) for n, c in live]
    rows += [{'n': i + 1, 'name': c['name'], 'removed': c['removed']} for i, c in enumerate(C) if c.get('removed')]
    rows.sort(key=lambda r: r['n'])
    index(rows)
    for r in rows: print(f'{r["n"]:02d} {r["name"]:34s}', r.get('removed') or f'{r["size"]:16s} ant {r["ant"]:.0f} ads {r["ads"]:.0f}' if not r.get('removed') else '')
