"""The five bosses, their thrown things, and one bit of moving scenery per world."""
import math, os
from common import *
import w0, w1, w2, w3, w4
import rubber as R0
from rubber import ink, pie_eye, hose, glove, shoe, dab, INKC
import woodblock as R2
from woodblock import fs, SUMI

BW, BH, BX, BY = 360, 320, 180, 300
FRAMES = ['idle0', 'idle1', 'attack', 'open', 'hurt']

def sheet():
    s, c = canvas(BW, BH); c.translate(BX, BY); return s, c

# ---- 1: the Acorn King, rubber hose -------------------------------------
def boss0(fr):
    s, c = sheet(); sq = dict(idle0=(1, 1), idle1=(1.03, .96), attack=(.9, 1.14), open=(1.22, .64), hurt=(1.12, .86))[fr]
    for d in (-1, 1):
        hose(c, (d * 44, -44), (d * 70, -22), (d * 68, -10), 20); shoe(c, d * 68, -12, d * .1)
    c.scale(*sq)
    hy = -96 if fr == 'open' else (-150 if fr == 'attack' else -70)
    for d in (-1, 1):
        hose(c, (d * 62, -88), (d * 122, -100 if fr == 'attack' else -40), (d * 112, hy), 15); glove(c, d * 112, hy, d * (.3 if fr != 'attack' else -1.2))
    ellipse(c, 0, -90, 82, 74); ink(c, '#d29350', 8)
    dab(c, -46, -70, 16, 30, '#e8b878', .8)
    path(c, [(-98, -126), (-70, -178), (0, -198), (70, -178), (98, -126), (50, -116), (0, -128), (-50, -116)]); ink(c, '#7a5230', 8)
    for i in range(-3, 4):
        for j in range(2):
            c.arc(i * 24 + j * 12, -150 - j * 20, 11, .3, math.pi - .3); c.set_source_rgb(*INKC); c.set_line_width(3); c.stroke()
    path(c, [(-44, -184), (-52, -232), (-24, -208), (0, -244), (24, -208), (52, -232), (44, -184)]); ink(c, '#f2c23a', 7)
    for x in (-52, 0, 52):
        ellipse(c, x, -234 if x else -246, 8, 8); ink(c, '#d8402c', 4)
    if fr in ('open', 'hurt'):
        for ex in (-30, 30):
            c.save(); c.translate(ex, -96)
            for k in range(30):
                a = k * .5; rr = 20 - k * .6
                (c.move_to if k == 0 else c.line_to)(math.cos(a) * rr, math.sin(a) * rr)
            c.set_source_rgb(*INKC); c.set_line_width(5); c.stroke(); c.restore()
        ellipse(c, 4, -54, 22, 14); ink(c, '#5a1a1c', 6); path(c, [(-4, -46), (20, -46), (16, -20), (2, -24)]); ink(c, '#e8705a', 4)
    else:
        pie_eye(c, -28, -94, 19, 27, -3); pie_eye(c, 28, -94, 19, 27, -3)
        for a, b in (((-58, -138), (-8, -112)), ((8, -112), (58, -138))):
            hose(c, a, a, b, 13)
        path(c, [(-46, -46), (-20, -66), (0, -60), (20, -66), (46, -46), (20, -34), (-20, -34)]); ink(c, '#5a1a1c', 6)
        for x in (-20, 4):
            c.rectangle(x, -62, 16, 12); c.set_source_rgb(1, .97, .88); c.fill_preserve(); c.set_source_rgb(*INKC); c.set_line_width(3); c.stroke()
    return w0.finish(to_image(s), 20, amt=16)

def shot0(f, wave):
    s, c = canvas(80, 80); c.translate(40, 40)
    if wave:  # rolling dust clouds
        for dx, dy, r in ((-14, 22, 17), (8, 14, 24), (22, 26, 14)):
            ellipse(c, dx, dy + (f * 3), r, r * .9); ink(c, '#e8d4a8', 5)
    else:
        c.rotate(f * .8); ellipse(c, 0, 4, 14, 17); ink(c, '#c98a48', 5); path(c, [(-18, -4), (0, -20), (18, -4), (0, 0)]); ink(c, '#7a5230', 5)
    return w0.finish(to_image(s), 21, amt=12)

def critter0(f):  # a singing note
    s, c = canvas(70, 80); c.translate(30, 56)
    hose(c, (14, 0), (14, -26), (14, -46), 7); hose(c, (14, -46), (30, -42), (34, -26 + f * 6), 8)
    ellipse(c, 0, 4, 17, 13, -.4); ink(c, '#2a2033', 4); pie_eye(c, -3, 2, 5, 8); pie_eye(c, 9, 0, 5, 8)
    return to_image(s)

# ---- 2: Baron von Tome, gothic pixels -----------------------------------
def boss1(fr):
    im, d = w1.new(120, 107); ox, oy = 60, 100
    wing = dict(idle0=-14, idle1=6, attack=-24, open=14, hurt=2)[fr]
    for s in (-1, 1):
        pts = [(ox + s * 20, oy - 34), (ox + s * 56, oy - 40 + wing), (ox + s * 50, oy - 24 + wing // 2), (ox + s * 44, oy - 30 + wing // 2), (ox + s * 38, oy - 16), (ox + s * 32, oy - 22), (ox + s * 24, oy - 10)]
        d.polygon(pts, fill='#4a2260', outline='#12081a')
        for q in pts[1:6:2]:
            d.line([(ox + s * 20, oy - 34), q], fill='#8a5ab0')
    d.rectangle([ox - 24, oy - 44, ox + 24, oy - 4], fill='#8c1538', outline='#12081a'); d.rectangle([ox - 24, oy - 44, ox - 18, oy - 4], fill='#5a0a24')
    d.rectangle([ox - 16, oy - 10, ox + 24, oy - 6], fill='#f6e2c0')
    for cx, cy in ((ox - 16, oy - 42), (ox + 18, oy - 42), (ox - 16, oy - 16), (ox + 18, oy - 16)):
        d.rectangle([cx, cy, cx + 4, cy + 4], fill='#e8a03a', outline='#12081a')
    eye = '#ffd45a' if fr not in ('open', 'hurt') else '#7a66a8'
    for x in (ox - 11, ox + 6):
        d.polygon([(x - 2, oy - 34), (x + 8, oy - 30), (x + 6, oy - 26), (x, oy - 27)] if x < ox else [(x + 8, oy - 34), (x - 2, oy - 30), (x, oy - 26), (x + 6, oy - 27)], fill=eye, outline='#12081a')
    m = 9 if fr == 'attack' else 5
    d.rectangle([ox - 13, oy - 22, ox + 15, oy - 22 + m], fill='#12081a')
    for x in range(ox - 12, ox + 15, 5):
        d.polygon([(x, oy - 22), (x + 3, oy - 22), (x + 1, oy - 18)], fill='#ffffff'); d.polygon([(x + 2, oy - 22 + m), (x + 4, oy - 22 + m), (x + 3, oy - 25 + m)], fill='#ffffff')
    # crowned skull riding on top
    d.ellipse([ox - 13, oy - 70, ox + 13, oy - 48], fill='#e8dcc8', outline='#12081a'); d.rectangle([ox - 8, oy - 52, ox + 8, oy - 45], fill='#e8dcc8', outline='#12081a')
    for x in (ox - 9, ox + 3):
        d.ellipse([x, oy - 63, x + 6, oy - 56], fill='#12081a'); d.point((x + 3, oy - 60), fill='#7affc0')
    for x in range(ox - 6, ox + 8, 3):
        d.line([(x, oy - 49), (x, oy - 46)], fill='#6a5060')
    d.polygon([(ox - 12, oy - 68), (ox - 14, oy - 82), (ox - 6, oy - 74), (ox, oy - 86), (ox + 6, oy - 74), (ox + 14, oy - 82), (ox + 12, oy - 68)], fill='#e8a03a', outline='#12081a')
    d.point((ox, oy - 75), fill='#ff4a6a')
    if fr == 'open':
        for i, x in enumerate((ox - 26, ox, ox + 24)):
            y = oy - 92 + (i % 2) * 6
            d.line([(x - 3, y), (x + 3, y)], fill='#ffd45a'); d.line([(x, y - 3), (x, y + 3)], fill='#ffd45a')
    return w1.up(w1.outline(im))

def shot1(f, wave):
    im, d = w1.new(27, 27)
    if wave:
        for i, x in enumerate((5, 12, 19)):
            d.polygon([(x, 26), (x + 3, 8 + i * 4 - f * 4), (x + 6, 26)], fill='#b070ff', outline='#12081a')
    else:
        a = f * .9 + .3
        pts = [(13 + math.cos(a + k * math.pi / 2) * (10 if k % 2 == 0 else 7), 13 + math.sin(a + k * math.pi / 2) * (10 if k % 2 == 0 else 7)) for k in range(4)]
        d.polygon(pts, fill='#f6e2c0', outline='#12081a'); d.line([pts[0], pts[2]], fill='#8a7a6a')
    return w1.up(im)

def critter1(f):  # bat
    im, d = w1.new(24, 14); wy = -4 if f else 4
    for s in (-1, 1):
        d.polygon([(12, 7), (12 + s * 10, 7 + wy), (12 + s * 7, 9), (12 + s * 4, 8), (12 + s * 2, 10)], fill='#12081a')
    d.ellipse([9, 5, 15, 11], fill='#12081a'); d.point((11, 7), fill='#ff4a6a'); d.point((13, 7), fill='#ff4a6a')
    return w1.up(im)

# ---- 3: the Lantern Lord, woodblock -------------------------------------
def boss2(fr):
    s, c = sheet()
    red = '#c8372d' if fr != 'hurt' else '#e8806a'
    for d in (-1, 1):  # flame hair
        for k in range(3):
            x = d * (50 + k * 18); y = -190 + k * 26
            path(c, [(x - d * 20, y + 24), (x + d * 6, y - 4), (x + d * (20 + (fr == 'idle1') * 8), y - 36), (x + d * 2, y - 20), (x - d * 14, y - 8)]); fs(c, ['#d9a63c', '#e8702a', '#2a4a72'][k], 4)
    path(c, [(0, -196), (60, -182), (78, -110), (62, -34), (0, -18), (-62, -34), (-78, -110), (-60, -182)]); fs(c, red, 7)
    for y in range(-176, -20, 22):
        half = 76 - ((y + 108) / 86) ** 2 * 22
        c.move_to(-half, y); c.curve_to(-20, y + 10, 20, y + 10, half, y); c.set_source_rgba(*rgb('#6a1a20', .8)); c.set_line_width(3); c.stroke()
    for y in (-214, -28):
        path(c, [(-46, y), (46, y), (40, y + 26), (-40, y + 26)]); fs(c, SUMI, 4)
    c.move_to(0, -214); c.curve_to(0, -240, 24, -240, 22, -222); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(7); c.stroke()
    if fr in ('open', 'hurt'):
        for ex in (-32, 32):
            c.move_to(ex - 18, -134); c.line_to(ex + 18, -124); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(8); c.stroke()
        path(c, [(-30, -86), (30, -86), (24, -60), (-24, -60)]); fs(c, '#4a0a10', 5)
        path(c, [(-16, -66), (16, -66), (34, -10), (14, 14), (-8, -16)]); fs(c, '#f08a9a', 5)
    else:
        for ex, m in ((-34, -1), (34, 1)):
            path(c, [(ex - 24, -128), (ex, -150), (ex + 24, -130), (ex, -110)]); fs(c, '#f6e7c9', 4)
            ellipse(c, ex, -128, 9, 14); fs(c, SUMI, 2); ellipse(c, ex + 3, -134, 3, 4); fs(c, '#ffffff', 0)
            c.move_to(ex - m * 26, -150); c.curve_to(ex, -160, ex + m * 10, -170, ex + m * 34, -176); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(11); c.stroke()
        o = 26 if fr == 'attack' else 0
        path(c, [(-50, -92), (-16, -80), (16, -80), (50, -92), (34, -48 + o), (0, -38 + o), (-34, -48 + o)]); fs(c, '#4a0a10', 5)
        for x in (-30, -6, 18):
            path(c, [(x, -84), (x + 14, -82), (x + 7, -66)]); fs(c, '#f6e7c9', 3)
        for x in (-22, 10):
            path(c, [(x, -46 + o), (x + 14, -44 + o), (x + 7, -62 + o)]); fs(c, '#f6e7c9', 3)
    return w2.finish(to_image(s), 22, amt=18)

def shot2(f, wave):
    s, c = canvas(80, 80); c.translate(40, 40)
    if wave:
        path(c, [(-30, 40), (-22, 10), (-4, -6 + f * 6), (16, 2), (10, 14), (26, 20), (30, 40)]); fs(c, '#22486e', 4)
        for x, y in ((-6, -4), (14, 4), (-20, 14)):
            ellipse(c, x, y + f * 4, 6, 6); fs(c, '#f1e6cc', 3)
    else:
        c.rotate(f * 1.5)
        for col, r in (('#c8372d', 18), ('#e8a83c', 11)):
            path(c, [(0, -r), (r, -r * .3), (r * .7, r * .8), (-r * .5, r), (-r, 0), (-r * .4, -r * .4), (-r * .2, -r * 1.5)]); fs(c, col, 3)
    return w2.finish(to_image(s), 23, amt=14)

def critter2(f):  # one segment of a sky carp
    s, c = canvas(90, 70); c.translate(45, 35)
    ellipse(c, 0, 0, 32, 22); fs(c, '#f1e6cc' if f else '#c8372d', 4)
    for x in (-10, 6):
        c.new_sub_path(); c.arc(x, 0, 12, -1.2, 1.2); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(2.5); c.stroke()
    path(c, [(-8, -20), (10, -34), (16, -20)]); fs(c, '#d9a63c', 3)
    return w2.finish(to_image(s), 24, amt=16)

# ---- 4: the Scribble Monster, crayon ------------------------------------
def boss3(fr):
    w3.R.seed(200 + FRAMES.index(fr)); k = w3.K(BW, BH); k.ox, k.oy = BX, BY
    sq = dict(idle0=(1, 1), idle1=(1.04, .95), attack=(1.12, .86), open=(1.15, .72), hurt=(.95, 1.06))[fr]
    P = lambda pts: [(x * sq[0], y * sq[1]) for x, y in pts]
    for d in (-1, 1):
        k.line(P([(d * 46, -30), (d * 60, -4), (d * 84, -6)]), w=16)
    body = [(-92, -30), (-100, -90), (-70, -112), (-84, -150), (-40, -130), (-10, -158), (16, -130), (58, -152), (60, -116), (102, -96), (92, -34), (40, -12), (-40, -14)]
    k.solid(P(body), '#3a3050', .8, 9)
    r = random.Random(5 + (fr == 'idle1'))
    k.line(P([(r.uniform(-84, 84), r.uniform(-128, -22)) for _ in range(30)]), '#6a4a9a', 5, False, True, 1)
    for d in (-1, 1):
        k.solid(P([(d * 50, -128), (d * 108, -176), (d * 80, -108)]), '#ee4a3c', .3, 6)
    if fr in ('open', 'hurt'):
        for ex in (-32, 36):
            k.under(P(circ(ex, -88, 26, 26, 9)), '#ffffff'); k.line(P([(ex - 18, -86), (ex + 18, -86)]), w=7)
        k.line(P([(-30, -44), (-10, -52), (10, -40), (32, -50)]), '#ee4a3c', 8)
    else:
        for ex, rr in ((-34, 30), (38, 23)):
            k.under(P(circ(ex, -94, rr, rr, 9)), '#ffffff'); k.line(P(circ(ex, -94, rr, rr, 9)), w=6, closed=True); k.under(P(circ(ex + 7, -90, 10, 10, 8)), '#2a2230')
        k.line(P([(-64, -132), (-10, -112)]), '#ee4a3c', 11); k.line(P([(14, -112), (66, -130)]), '#ee4a3c', 11)
        mouth = [(-52, -58), (52, -58), (32, -24), (-32, -24)] if fr == 'attack' else [(-46, -54), (46, -56), (26, -30), (-28, -28)]
        k.solid(P(mouth), '#c02a3a', 1.2, 6)
        for x in (-34, -8, 18):
            k.under(P([(x, -56), (x + 18, -56), (x + 9, -40)]), '#ffffff'); k.line(P([(x, -56), (x + 9, -40), (x + 18, -56)]), w=4, smooth=False)
    return k.img

def shot3(f, wave):
    w3.R.seed(210 + f); k = w3.K(80, 80); k.ox = k.oy = 40
    if wave:
        k.line([(-28, 34), (-16, 2 + f * 8), (-6, 26), (6, -6 + f * 8), (16, 28), (28, 6), (32, 34)], '#3a3050', 9, False, False)
    else:
        r = random.Random(f)
        k.under(circ(0, 0, 15, 15, 9), '#3a3050'); k.line([(r.uniform(-17, 17), r.uniform(-17, 17)) for _ in range(14)], '#2a2230', 5, False, True, 1)
    return k.img

def critter3(f):  # stick bird
    w3.R.seed(220 + f); k = w3.K(70, 50); k.ox, k.oy = 35, 28
    k.line([(-28, -12 if f else 6), (-10, -2), (0, 6), (10, -2), (28, -12 if f else 6)], '#3a6ac0', 6)
    return k.img

# ---- 5: the Great Eraser, cut paper -------------------------------------
def boss4(fr):
    p = w4.Local(BW, BH, BX, BY)
    sq = dict(idle0=(1, 1), idle1=(1.02, .98), attack=(.9, 1.1), open=(1.14, .7), hurt=(1.06, .92))[fr]
    P = lambda pts: [(x * sq[0], y * sq[1]) for x, y in pts]
    for d in (-1, 1):
        a = (d * 108, -170 if fr == 'attack' else -76)
        w4.limb(p, P([(d * 80, -96)])[0], a, '#3a2320', 9, 6); p.piece(w4.disc(a[0], a[1], 26), '#fdf6e4', 9); p.brad(d * 80 * sq[0], -96 * sq[1], 9)
    p.piece(w4.torn(P([(-92, -6), (-98, -168), (-76, -188), (78, -188), (98, -166), (92, -6)]), 2.5), '#e87a96', 14, w4.dots('#f4a0b4', 26, 5))
    p.piece(w4.torn(P([(-98, -92), (98, -92), (94, -34), (-94, -34)]), 2), '#3566a0', 8, w4.stripes('#f4cd62', 36, 10, 0))
    p.piece(w4.torn(P([(-92, -6), (-93, -24), (93, -24), (92, -6)]), 3), '#c2c0b8', 5)
    if fr in ('open', 'hurt'):
        for ex in (-36, 36):
            x, y = P([(ex, -132)])[0]
            p.piece(w4.disc(x, y, 22), '#fdf6e4', 6); w4.limb(p, (x - 11, y - 11), (x + 11, y + 11), '#241818', 5, 2); w4.limb(p, (x + 11, y - 11), (x - 11, y + 11), '#241818', 5, 2)
        p.piece(w4.disc(*P([(0, -64)])[0], 14), '#8a1e30', 4)
    else:
        for ex in (-36, 36):
            x, y = P([(ex, -130)])[0]
            p.piece(w4.disc(x, y, 25), '#fdf6e4', 7); p.piece(w4.disc(x - ex * .12, y + 6, 12), '#241818', 3)
        w4.limb(p, P([(-70, -176)])[0], P([(-14, -150)])[0], '#241818', 9, 9); w4.limb(p, P([(70, -176)])[0], P([(14, -150)])[0], '#241818', 9, 9)
        p.piece(w4.torn(P([(-46, -76), (46, -76), (30, -44), (-30, -44)]), 1), '#5a1020', 4)
        for x in (-34, -10, 14):
            p.piece(w4.torn(P([(x, -76), (x + 20, -76), (x + 10, -60)]), .5), '#fdf6e4', 3)
    # the winding key on its head: stomp it
    w4.limb(p, P([(0, -186)])[0], P([(0, -214)])[0], '#8a5a2a', 7, 6)
    for d in (-1, 1):
        p.piece(w4.disc(*P([(d * 24, -222)])[0], 20), '#e8a83c', 8)
    p.brad(0, P([(0, -218)])[0][1], 8)
    return p.img

def shot4(f, wave):
    p = w4.Local(80, 80, 40, 40)
    if wave:
        for dx, h, col in ((-16, 30, '#f4a0b4'), (2, 46 - f * 8, '#e87a96'), (20, 26 + f * 8, '#f4a0b4')):
            p.piece(w4.torn([(dx - 12, 38), (dx, 38 - h), (dx + 12, 38)], 2), col, 6)
    else:
        a = f * .7
        p.piece(w4.torn(star(0, 0, 18, 9) if f else [(-14, -10), (12, -16), (16, 12), (-10, 16)], 1.5), '#f4a0b4', 8)
    return p.img

def critter4(f):  # small spinning gear
    p = w4.Local(90, 90, 45, 45)
    c = [(math.cos(i / 32 * math.tau + f * .2) * (34 if i % 4 < 2 else 27), math.sin(i / 32 * math.tau + f * .2) * (34 if i % 4 < 2 else 27)) for i in range(32)]
    def fn(cr):
        cr.move_to(*c[0]); [cr.line_to(*q) for q in c[1:]]; cr.close_path()
    p.piece(fn, '#e8a83c', 8); p.piece(w4.disc(0, 0, 13), '#8a4a20', 3); p.brad(0, 0, 7)
    return p.img

def build(world, root):
    out = f'{root}/art/w{world}'
    for fr in FRAMES:
        globals()[f'boss{world}'](fr).save(f'{out}/boss_{fr}.png')
    for f in (0, 1):
        globals()[f'shot{world}'](f, False).save(f'{out}/shot{f}.png')
        globals()[f'shot{world}'](f, True).save(f'{out}/wave{f}.png')
        globals()[f'critter{world}'](f).save(f'{out}/critter{f}.png')

if __name__ == '__main__':
    for w in range(5):
        build(w, '../..'); print('boss', w + 1)
