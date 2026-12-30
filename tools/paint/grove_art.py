"""Paints page 1 from the geometry in tools/grove.py: parallax layers, tiled terrain
(collision and picture come from the same lines) and the loose props."""
import json, math, os, random, shutil
import numpy as np
from PIL import ImageDraw, ImageChops, Image, ImageFilter
from kit import *
from scenery import *
import grove

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'art', 'grove')
VW, VH = 1280, 720
FAR, MID, NEAR = .15, .35, .6
TRUNK = (rgb('6e4a40'), rgb('271a30'), rgb('d99a52'))
TILE = 512

def layer_size(f, w=grove.W, h=grove.H):
    return int(VW + (w - VW) * f) + 8, int(VH + (h - VH) * f) + 8

def draw(w, h, seed, fn):
    cv = Canvas(w, h, seed); fn(cv); return cv.image()

def save(img, name, q=88):
    img.save(f'{OUT}/{name}.webp', quality=q, method=4)

# ---------------------------------------------------------------- distance

def paint_sky():
    def fn(cv):
        sky(cv, 800, 300); shafts(cv, 800, 190, 14, .22)
    save(gouache(draw(VW, VH, 1, fn), 1, .7), 'sky', 90)

def paint_far(name, w, h, seed):
    img = draw(w, h, seed, lambda cv: far_forest(cv, h - 230, seed)).filter(ImageFilter.GaussianBlur(1.5))
    save(gouache(haze(img, rgb('c9b871'), .14), 2, .8), name)

def waterfall_wall(cv, x, top, bottom, w):
    r = cv.r
    rock(cv, x - w * .9, top + 30, w * .7, 80, rgb('3c4a55'), rgb('17222e'), rgb('8a9a7a'), INK)
    rock(cv, x + w * .9, top + 46, w * .75, 96, rgb('3c4a55'), rgb('17222e'), rgb('8a9a7a'), INK)
    cv.fill([(x - w / 2, top), (x + w / 2, top), (x + w * .72, bottom), (x - w * .72, bottom)], rgb('7fc4bb'), .85)
    for _ in range(int(w * (bottom - top) / 260)):
        t = r.random(); px = x + r.uniform(-.5, .5) * w * (1 + .44 * t)
        cv.stroke(px, top + t * (bottom - top), math.pi / 2, r.uniform(16, 60), r.uniform(1, 3.4), r.choice([rgb('d8f4ea'), rgb('4f9a98'), rgb('a8ded2')]), r.uniform(.4, .9))
    cv.glow(x, bottom, w * 1.3, rgb('e8fff6'), .6, .4)
    foliage(cv, x - w * 1.2, top - 6, w * .9, 34, [rgb('123237'), rgb('2a5c50'), rgb('7a9a56')], size=10)
    foliage(cv, x + w * 1.25, top + 2, w, 40, [rgb('123237'), rgb('2a5c50'), rgb('7a9a56')], size=10)

def paint_mid(name, w, h, seed, villages, falls=()):
    def fn(cv):
        for x, top, wd in falls:
            waterfall_wall(cv, x, top, h - 120, wd)
        mid_forest(cv, h - 130, villages, seed)
    img = gouache(haze(draw(w, h, seed, fn), rgb('6f9a86'), .08), 3)
    save(img, name)
    return img

def paint_near(name, w, h, seed):
    """Sparse dark trunks and hanging vines between the hamlet and the path."""
    def fn(cv):
        r = cv.r; x = 120
        base, dark, light = rgb('2f3440'), rgb('15121f'), rgb('7d6a4c')
        while x < cv.w:
            wd = r.uniform(70, 120); s = r.choice([-1, 1])
            limb(cv, [(x + s * 40, h + 40), (x - s * 30, h * .72), (x + s * 50, h * .45), (x - s * 20, h * .2), (x, -60)], [wd * 1.8, wd, wd * .8, wd * .85, wd], base, dark, light, INKC, .6, 2)
            limb(cv, [(x, h * .3), (x + s * 130, h * .24), (x + s * 270, h * .1)], [wd * .5, 26, 5], base, dark, light, INKC, .5)
            foliage(cv, x + s * 200, h * .08, 190, 100, [rgb('0b1f27'), rgb('15383a'), rgb('2c5c48'), rgb('6f8a3e')], size=14)
            for _ in range(5):
                vx = x + r.uniform(-260, 260); vy = r.uniform(0, h * .2); ln = r.uniform(90, 300)
                pts = [(vx + math.sin(k * .8 + vx) * 9, vy + ln * k / 8) for k in range(9)]
                cv.line(pts, rgb('17302c'), 3)
                for p in pts[2:]:
                    for side in (-1, 1): cv.stroke(p[0] + side * 7, p[1], side * .5 + .3, 13, 4, r.choice([rgb('1f4a3c'), rgb('3f7048')]), 1)
            x += r.uniform(900, 1300)
    save(gouache(draw(w, h, seed, fn), 4), name)

def paint_front(name):
    """Out-of-focus plants right against the lens, repeated along the bottom."""
    def fn(cv):
        r = cv.r
        dark = [rgb('091a1e'), rgb('102a2a'), rgb('173830')]
        for x in (90, 560, 1010, 1420):
            foliage(cv, x, cv.h - 10, r.uniform(90, 160), r.uniform(46, 70), dark, size=17)
            fern(cv, x + r.uniform(-80, 80), cv.h - 8, r.uniform(90, 135), dark[1], dark[2])
        for x in (330, 1230):
            mushroom(cv, x, cv.h + 20, r.uniform(70, 110), r.uniform(34, 52), rgb('3a2230'), rgb('150e1a'), rgb('2a2a30'))
    save(draw(1536, 200, 9, fn).filter(ImageFilter.GaussianBlur(2.0)), name)

# ---------------------------------------------------------------- the play space

def great_trunk(cv):
    """The hollow tree of the middle section."""
    base, dark, light = TRUNK
    # the hollow back wall, darker, behind the climb
    inside = [(1300, 1200), (1330, 800), (1400, 520), (1520, 380), (1690, 420), (1760, 640), (1800, 900), (1830, 1200)]
    cv.fill(inside, rgb('2a1d2c'))
    cv.c.save(); cv.path(inside); cv.c.clip()
    r = cv.r
    for _ in range(900):
        x, y = r.uniform(1290, 1840), r.uniform(380, 1200)
        cv.stroke(x, y, math.pi / 2 + r.uniform(-.15, .15), r.uniform(20, 70), r.uniform(1.5, 5), r.choice([rgb('3f2a36'), rgb('1a1222'), rgb('5a3a34')]), r.uniform(.3, .8))
    for x, y, s in ((1500, 770, .7), (1680, 872, .6), (1560, 1140, .8), (1690, 620, .55), (1430, 975, .55)):
        cv.fill([(x - 40 * s, y), (x + 40 * s, y), (x + 30 * s, y + 8), (x - 30 * s, y + 8)], rgb('6a4a30'))
        house(cv, x, y, s)
    cv.c.restore()
    limb(cv, [(1250, 1320), (1300, 1040), (1210, 820), (1240, 560), (1360, 380), (1330, 120), (1400, -60)], [300, 170, 120, 130, 150, 100, 90], base, dark, light, INKC, 1.0, 4, 1, 2.4)
    limb(cv, [(1900, 1320), (1850, 1040), (1880, 820), (1790, 600), (1720, 400), (1800, 200), (1760, -60)], [260, 120, 100, 110, 140, 96, 80], base, dark, light, INKC, 1.0, 3, 1, 2.4)
    for pts, ws in (([(1300, 420), (1100, 330), (960, 190), (800, 150)], [110, 66, 34, 8]), ([(1780, 250), (1990, 170), (2180, 200), (2360, 90)], [90, 56, 30, 8]),
                    ([(1280, 1150), (1150, 1185), (1090, 1250)], [90, 44, 16]), ([(1880, 1120), (2050, 1190), (2140, 1260)], [80, 40, 14]), ([(1350, 430), (1540, 330), (1720, 390)], [130, 100, 120])):
        limb(cv, pts, ws, base, dark, light, INKC, .9, 1 if ws[0] > 100 else 0)
    cv.glow(1540, 760, 340, rgb('ffc85a'), .16)

def village_backdrop(cv):
    """Lanterns, ladders and dwellings strung between the bridges."""
    r = cv.r
    for x, y, s in ((3000, 1100, 1.0), (3175, 728, .7), (3440, 854, 1.0), (3360, 854, .7), (2760, 1120, .0)):
        if s: house(cv, x, y + 6, s)
    for a, b in (((2990, 1112), (3000, 1360)), ((3440, 866), (3452, 1340)), ((3150, 744), (3060, 1108))):
        limb(cv, [(b[0] + 10, b[1]), ((a[0] + b[0]) / 2 - 16, (a[1] + b[1]) / 2), (a[0], a[1] + 10)], [44, 26, 20], *TRUNK, INKC, .8, 0, .4)
    for x0, y0, x1, y1 in ((2600, 820, 3000, 880), (3000, 880, 3480, 640), (3480, 640, 3960, 920)):
        pts = [(x0 + (x1 - x0) * t / 20, y0 + (y1 - y0) * t / 20 + math.sin(t / 20 * math.pi) * 80) for t in range(21)]
        cv.line(pts, rgb('1c1620'), 2.4)
        for i in range(2, 20, 3):
            x, y = pts[i]
            col = r.choice([rgb('ffc24a'), rgb('ff8a4a'), rgb('8ae8c8')])
            cv.glow(x, y + 16, 34, col, .5)
            cv.line([(x, y), (x, y + 8)], INKC, 1.5)
            cv.fill([(x - 7, y + 10), (x, y + 7), (x + 7, y + 10), (x + 5, y + 24), (x - 5, y + 24)], col)
            cv.line([(x - 7, y + 10), (x + 7, y + 10), (x + 5, y + 24), (x - 5, y + 24), (x - 7, y + 10)], INKC, 1.6)

def terrain():
    cv = Canvas(grove.W, grove.H, 21)
    r = cv.r
    great_trunk(cv)
    village_backdrop(cv)
    # framing trees
    for x, lean, wd in ((-20, 1, 150), (2420, -1, 110), (3880, 1, 90), (5080, 1, 100), (6330, -1, 150)):
        limb(cv, [(x, 1500), (x + lean * 30, 1100), (x - lean * 40, 800), (x + lean * 40, 500), (x - lean * 10, 200), (x + lean * 60, -60)], [wd * 2, wd, wd * .72, wd * .8, wd * .6, wd * .5], *TRUNK, INKC, .9, 3, 1, 2.6)
        limb(cv, [(x, 420), (x + lean * 160, 300), (x + lean * 340, 330), (x + lean * 440, 230)], [wd * .5, 46, 24, 4], *TRUNK, INKC, .8)
    for line in grove.EARTH:
        earth(cv, line, min(560, 1440 - min(p[1] for p in line)))
    # gate platform rests on a wall of roots
    for x, lean in ((5880, -1), (6080, 1), (6250, -1)):
        limb(cv, [(x + lean * 60, 1500), (x - lean * 30, 1180), (x + lean * 30, 900), (x, 672)], [190, 110, 96, 120], *TRUNK, INKC, 1.0, 1)
    # supports: every bough grows from something
    grow = {0: (250, 1180), 1: (940, 1180), 2: (1270, 900), 3: (1330, 1100), 4: (1810, 990), 5: (1350, 860), 6: (1830, 750), 7: (1340, 640),
            8: (1800, 520), 9: (2420, 640), 10: (1230, 720), 11: (4080, 1200), 12: (4860, 760), 13: (5760, 980), 14: (5300, 860), 15: (5850, 700)}
    for i, (line, thick) in enumerate(grove.BRANCHES):
        gx, gy = grow[i]
        ax = line[0] if abs(line[0][0] - gx) < abs(line[-1][0] - gx) else line[-1]
        a = (ax[0], ax[1] + thick * .6)
        if i not in (10,):
            limb(cv, [(gx, gy), ((gx + a[0]) / 2, (gy + a[1]) / 2 + 30), (a[0], a[1])], [thick * 1.5, thick, thick * .85], *TRUNK, INKC, .8, 0, .5)
    nook = [(1198, 716), (1188, 652), (1210, 604), (1252, 574), (1318, 566), (1384, 588), (1424, 630), (1436, 684), (1420, 722), (1310, 732)]
    cv.fill(nook, rgb('20141f'))
    cv.c.save(); cv.path(nook); cv.c.clip(); cv.glow(1262, 660, 110, rgb('ffd680'), .55); cv.c.restore()
    limb(cv, [(1190, 730), (1180, 640), (1220, 580), (1300, 556), (1390, 578), (1440, 640), (1436, 730)], [34, 26, 22, 24, 22, 26, 34], *TRUNK, INKC, .9, 0, .5)
    for line, thick in grove.BRANCHES:
        branch(cv, line, thick)
    for i, line in enumerate(grove.DECKS):
        planks(cv, line, i)
    for line in grove.STONES:
        (x0, y0), (x1, y1) = line
        rock(cv, (x0 + x1) / 2, y0 + 34, (x1 - x0) * .62, 40, rgb('667074'), rgb('2a3442'), rgb('b8b488'), INKC)
        cv.line([(x0 + 2, y0 + 3), (x1 - 2, y1 + 3)], rgb('6aa344'), 8); cv.line([(x0 + 2, y0), (x1 - 2, y1)], rgb('d2cc66'), 2)
    x, y, w, h = grove.CEILINGS[0]
    limb(cv, [(x - 110, 1190), (x - 30, y + 40), (x + 90, y + h / 2), (x + w - 70, y + h / 2), (x + w + 30, y + 30), (x + w + 100, 1190)], [70, h + 16, h + 14, h + 6, h + 16, 70], *TRUNK, INKC, 1.2, 2, .6)
    cv.line([(x + i, y + 1) for i in range(0, w + 1, 12)], rgb('5c9444'), 8)
    for i in range(26):
        px = x + r.uniform(0, w); cv.line([(px, y + h - 4), (px + r.uniform(-6, 6), y + h + r.uniform(8, 44))], rgb('2d5a38'), 2)
    # plants and mushrooms along the ground, kept low so they never hide footing
    for line in grove.EARTH:
        xs, ys = [p[0] for p in line], [p[1] for p in line]
        x = xs[0] + 40
        while x < xs[-1] - 30:
            y = float(np.interp(x, xs, ys))
            pick = r.random()
            if pick < .35:
                cap = r.choice([(rgb('d4702c'), rgb('6e3340'), rgb('f2d9a2')), (rgb('b8483c'), rgb('5a2434'), rgb('f0cfa0')), (rgb('2f9a86'), rgb('153f44'), rgb('d8ecc4'))])
                for k in range(r.randint(1, 3)):
                    mushroom(cv, x + k * 24, y + 6, r.uniform(20, 62) / (k * .4 + 1), r.uniform(11, 27), *cap, rgb('ffb84a') if r.random() < .6 else None, r.uniform(-9, 9), INKC)
            elif pick < .72:
                fern(cv, x, y + 8, r.uniform(34, 76), rgb('245a46'), rgb('6ea84e'))
            else:
                rock(cv, x, y + 6, r.uniform(16, 34), r.uniform(9, 18), rgb('6a7076'), rgb('2a3442'), rgb('b8ae80'), INKC)
            x += r.uniform(80, 190)
    # canopy along the top of the world and over the trunk
    for x in range(-80, grove.W + 200, 250):
        foliage(cv, x + r.uniform(-60, 60), r.uniform(-30, 50), r.uniform(140, 230), r.uniform(70, 130), [rgb('0c2229'), rgb('17403c'), rgb('2f6a4c'), rgb('a9a840')], size=16)
    for x, y, rx, ry in ((1360, 300, 190, 100), (1800, 180, 220, 110), (1560, 110, 260, 120), (60, 300, 200, 110), (820, 170, 130, 70), (2350, 100, 150, 80), (6260, 300, 220, 120)):
        foliage(cv, x, y, rx, ry, [rgb('0c2229'), rgb('1a4640'), rgb('3a7a50'), rgb('c0b446')], size=14)
    for _ in range(int(grove.W / 26)):
        x = r.uniform(0, grove.W); y = r.uniform(120, 1150)
        cv.glow(x, y, 8, rgb('fff2a8'), .65); cv.c.arc(x, y, 1.3, 0, TAU); cv.c.set_source_rgba(1, .97, .75, .9); cv.c.fill()
    return gouache(cv.image(), 5)

def secret_cover():
    """Bark that hides the hollow until the courier steps in."""
    def fn(cv):    # a curtain of moss and hanging leaves
        r = cv.r
        for _ in range(70):
            x = r.uniform(50, 250); ln = r.uniform(60, 150)
            cv.line([(x, 20), (x + r.uniform(-10, 10), 20 + ln * .5), (x + r.uniform(-14, 14), 20 + ln)], rgb('1f4632'), r.uniform(2, 5))
        for _ in range(520):
            x, y = r.gauss(150, 58), r.uniform(20, 170)
            cv.stroke(x, y, math.pi / 2 + r.uniform(-.7, .7), r.uniform(12, 26), r.uniform(5, 9), r.choice([rgb('17403a'), rgb('2f6a4e'), rgb('4c8a52'), rgb('a2b355')]), .97)
    img = gouache(draw(300, 190, 31, fn), 6).convert('RGBA')
    soft = Image.new('L', img.size, 0)
    ImageDraw.Draw(soft).ellipse((26, 6, 274, 200), fill=255)
    soft = soft.filter(ImageFilter.GaussianBlur(14))
    img.putalpha(ImageChops.multiply(img.getchannel('A'), soft))
    save(img, 'cover')

def erase_masks(img, spots, scale=1.0, dx=0.0, dy=0.0):
    w, h = img.size
    m = blob_mask(w, h, [((x * scale) + dx, (y * scale) + dy, rx * scale, ry * scale) for x, y, rx, ry in spots])
    return erased(img, m)

def tiles(img, name):
    index = []
    for ty in range(0, img.height, TILE):
        for tx in range(0, img.width, TILE):
            t = img.crop((tx, ty, min(img.width, tx + TILE), min(img.height, ty + TILE)))
            if t.getbbox() and t.getchannel('A').getextrema()[1] > 8:
                save(t, f'{name}_{tx}_{ty}', 90)
                index.append([tx, ty])
    return index

# ---------------------------------------------------------------- props

def prop(name, w, h, seed, fn, grain=True):
    img = draw(w, h, seed, fn)
    save(gouache(img, seed, .7) if grain else img, name, 92)

def props():
    def lantern(lit):
        def fn(cv):
            if lit: cv.glow(45, 34, 45, rgb('ffcf6a'), .85)
            limb(cv, [(30, 118), (26, 70), (34, 30), (52, 20)], [16, 11, 9, 6], *TRUNK, INKC, .8, 0, .3)
            cv.line([(52, 20), (52, 30)], INKC, 2)
            col = rgb('ffd978') if lit else rgb('3c5054')
            body = [(42, 32), (52, 27), (62, 32), (59, 56), (45, 56)]
            cv.fill(body, col); cv.line(body + body[:1], INKC, 2.4)
            cv.line([(52, 31), (52, 55)], INKC, 1.2, .7); cv.fill([(44, 56), (60, 56), (57, 62), (47, 62)], rgb('5a3c34'))
        return fn
    prop('lantern_off', 90, 120, 1, lantern(False)); prop('lantern_on', 90, 120, 1, lantern(True))
    def board(cv):   # storybook safety boards, stretched along their length
        planks_only = [(2, 10), (318, 10)]
        r = cv.r; x = 2
        while x < 316:
            w = min(r.uniform(20, 30), 318 - x)
            q = [(x, 9), (x + w - 2, 9), (x + w - 3, 23), (x + 1, 23)]
            cv.fill(q, r.choice([rgb('a4743e'), rgb('8c5f36'), rgb('b88a4c')])); cv.line(q + q[:1], INKC, 1.8)
            x += w
        cv.line([(2, 26), (318, 26)], rgb('caa15e'), 3)
    prop('board', 320, 34, 2, board)
    def bough(cv):
        branch(cv, [(14, 12), (146, 12)], 28)
    prop('phantom', 160, 70, 3, bough)
    img = draw(160, 70, 3, bough)
    save(erased(img, np.ones((70, 160), np.float32)), 'phantom_faded', 90)
    def mover(cv):
        branch(cv, [(14, 14), (116, 14)], 30)
        cv.line([(65, 44), (62, 96)], rgb('2d5a38'), 2.4)
    prop('mover', 130, 100, 4, mover)
    def thorns(cv):
        r = cv.r
        for i in range(30):
            x = r.uniform(6, 122); ang = -math.pi / 2 + r.uniform(-.7, .7); ln = r.uniform(16, 34)
            tip = (x + math.cos(ang) * ln, 40 + math.sin(ang) * ln)
            cv.fill([(x - 5, 40), tip, (x + 5, 40)], r.choice([rgb('4a2448'), rgb('6e2c4c'), rgb('331a36')]))
            cv.line([(x - 5, 40), tip, (x + 5, 40)], INKC, 1.6)
        cv.line([(2, 36), (30, 30), (62, 38), (96, 30), (126, 36)], rgb('2e1c32'), 7)
    prop('thorns', 128, 44, 5, thorns)
    def gate(cv):
        cv.glow(150, 170, 150, rgb('ffd680'), .75)
        cv.fill([(92, 300), (92, 160), (120, 92), (150, 74), (182, 94), (208, 160), (208, 300)], rgb('1a1020'))
        cv.glow(150, 230, 76, rgb('ffb84a'), .7)
        limb(cv, [(52, 320), (84, 230), (70, 140), (104, 70), (170, 52)], [74, 46, 40, 36, 24], *TRUNK, INKC, 1.2, 1)
        limb(cv, [(250, 320), (218, 220), (236, 130), (200, 66), (128, 48)], [74, 46, 40, 36, 24], *TRUNK, INKC, 1.2, 1)
        foliage(cv, 150, 52, 110, 42, [rgb('0c2229'), rgb('2f6a4c'), rgb('c0b446')], size=10)
        for x, y in ((96, 118), (206, 116)):
            cv.glow(x, y, 26, rgb('ffcf6a'), .9); cv.c.arc(x, y, 6, 0, TAU); cv.c.set_source_rgb(1, .9, .6); cv.c.fill()
    prop('gate', 300, 320, 6, gate)
    def seal(cv):
        cv.glow(30, 30, 30, rgb('ffe9a8'), .7)
        pts = [(30 + math.cos(i * TAU / 16) * (20 if i % 2 else 16), 30 + math.sin(i * TAU / 16) * (20 if i % 2 else 16)) for i in range(16)]
        cv.fill(pts, rgb('b4402f')); cv.line(pts + pts[:1], INKC, 2)
        for q, col in ((11, rgb('d8603c')), (6, rgb('f2b45a'))):
            cv.c.arc(30, 30, q, 0, TAU); cv.c.set_source_rgb(*col); cv.c.fill()
    prop('seal', 60, 60, 7, seal, False)
    def bouncer(cv):
        mushroom(cv, 80, 118, 62, 62, rgb('b93a2c'), rgb('8a5a3a'), rgb('f2dcae'), rgb('ffb060'), 0, INKC)
        for x, h, q in ((28, 22, 16), (134, 16, 13)):
            mushroom(cv, x, 118, h, q, rgb('b93a2c'), rgb('8a5a3a'), rgb('f2dcae'), None, 0, INKC)
    prop('bouncer', 160, 120, 8, bouncer)

def arena():
    w, h = grove.gate(0)['width'], 720
    paint_far('gate_far', *layer_size(FAR, w, h), 41)
    paint_mid('gate_mid', *layer_size(MID, w, h), 43, [200])
    cv = Canvas(w, h, 45); r = cv.r
    base, dark, light = TRUNK
    for x, lean in ((20, 1), (1260, -1)):
        limb(cv, [(x, 800), (x + lean * 20, 600), (x - lean * 30, 380), (x + lean * 40, 160), (x + lean * 90, -60)], [320, 150, 120, 130, 160], base, dark, light, INKC, 1.0, 3, 1, 2.6)
    # a palace grown out of the roots behind the king
    for x, y, s in ((820, 440, 1.3), (900, 372, 1.0), (985, 452, 1.15), (1060, 390, .9)):
        limb(cv, [(x, 640), (x - 14, (y + 640) / 2), (x, y + 8)], [54 * s, 40 * s, 34 * s], base, dark, light, INKC, .8)
        house(cv, x, y, s)
    for pts, ws in (([(60, 240), (300, 70), (640, 36), (900, 80), (1220, 230)], [110, 70, 52, 70, 110]), ([(30, 420), (190, 330), (330, 190), (430, 40)], [70, 40, 24, 6]), ([(1250, 420), (1090, 320), (980, 180), (860, 40)], [70, 40, 24, 6])):
        limb(cv, pts, ws, base, dark, light, INKC, 1.0, 1)
    for x in (260, 560, 860):
        cv.line([(x, 70), (x, 118)], INKC, 2); cv.glow(x, 132, 70, rgb('ffc24a'), .55)
        cv.fill([(x - 14, 120), (x, 112), (x + 14, 120), (x + 10, 152), (x - 10, 152)], rgb('ffd36a')); cv.line([(x - 14, 120), (x + 14, 120), (x + 10, 152), (x - 10, 152), (x - 14, 120)], INKC, 2)
    earth(cv, [(0, 600), (1280, 600)], 160)
    for x in range(-60, 1400, 230):
        foliage(cv, x, r.uniform(-30, 20), r.uniform(130, 200), r.uniform(60, 100), [rgb('0c2229'), rgb('17403c'), rgb('2f6a4c'), rgb('a9a840')], size=15)
    return tiles(gouache(cv.image(), 46), 'gate_t')

def build():
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    paint_sky(); print('sky')
    paint_far('far', *layer_size(FAR), 2)
    mw, mh = layer_size(MID)
    def mid_xy(x, y): return x * MID + VW / 2 * (1 - MID), y * MID + VH / 2 * (1 - MID)
    falls = [(mid_xy(3060, 0)[0], mh - 520, 60), (mid_xy(4560, 0)[0], mh - 420, 40)]
    img = draw(mw, mh, 7, lambda cv: ([waterfall_wall(cv, x, top, mh - 110, wd) for x, top, wd in falls], mid_forest(cv, mh - 130, [260, int(mid_xy(2950, 0)[0]), mw - 260], 7)))
    img = gouache(haze(img, rgb('6f9a86'), .08), 3)
    save(erase_masks(img, grove.ERASED, MID, VW / 2 * (1 - MID), VH / 2 * (1 - MID)), 'mid')
    print('mid')
    paint_near('near', *layer_size(NEAR), 13)
    paint_front('front')
    t = terrain()
    t = erase_masks(t, grove.ERASED)
    index = tiles(t, 't')
    print('terrain', len(index))
    secret_cover(); props()
    gate_index = arena()
    json.dump(dict(tile=TILE, factors=[FAR, MID, NEAR], tiles={'1': index, '2': gate_index}, falls=[[mid_xy(3060, 0)[0], mh - 520, mh - 110, 60], [mid_xy(4560, 0)[0], mh - 420, mh - 110, 40]]),
              open(f'{OUT}/index.json', 'w'))

if __name__ == '__main__':
    build()
