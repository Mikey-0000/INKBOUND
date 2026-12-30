"""The layers that make the Grove: sky light, far forest, middle forest and settlement."""
import math, random
from kit import *

SKY_TOP, SKY_GOLD, SKY_LOW = rgb('12333d'), rgb('f2c46a'), rgb('1b4a4c')
INK = rgb('16101c')

def sky(cv, sun_x, sun_y):
    cv.wash([(0, rgb('10293a'), 1), (.3, rgb('2c6b66'), 1), (.55, rgb('d8a957'), 1), (.75, rgb('4f7f62'), 1), (1, rgb('163a40'), 1)])
    cv.glow(sun_x, sun_y, cv.h * .9, rgb('ffe9a8'), .95)
    cv.glow(sun_x, sun_y, cv.h * .35, rgb('fff6d2'), .9)
    r = cv.r
    for _ in range(int(cv.w * cv.h / 900)):
        x, y = r.uniform(0, cv.w), r.uniform(0, cv.h)
        d = math.hypot(x - sun_x, (y - sun_y) * 1.3) / cv.h
        col = mix(rgb('ffe6a0'), rgb('2f6f6c'), min(1, d * 1.5))
        cv.stroke(x, y, -1.0 + r.uniform(-.25, .25), r.uniform(18, 60), r.uniform(3, 9), col, r.uniform(.08, .24))

def shafts(cv, sun_x, sun_y, n=11, a=.16):
    r = cv.r
    for _ in range(n):
        ang = r.uniform(1.0, 2.2); spread = r.uniform(.02, .07); ln = cv.h * 1.6
        g = cairo.LinearGradient(sun_x, sun_y, sun_x + math.cos(ang) * ln, sun_y + math.sin(ang) * ln)
        g.add_color_stop_rgba(0, 1, .92, .62, a * r.uniform(.6, 1.6)); g.add_color_stop_rgba(.75, 1, .85, .5, 0)
        cv.path([(sun_x, sun_y), (sun_x + math.cos(ang - spread) * ln, sun_y + math.sin(ang - spread) * ln), (sun_x + math.cos(ang + spread) * ln, sun_y + math.sin(ang + spread) * ln)])
        cv.c.set_source(g); cv.c.fill()

def far_forest(cv, horizon, seed=2):
    """Pale, soft trunks dissolving into the light: three ranks."""
    r = cv.r
    ranks = [(rgb('7a9a78'), rgb('5f8470'), rgb('a3b27c'), 150, 16, 34), (rgb('4d7a6e'), rgb('3a6462'), rgb('759a76'), 210, 26, 56), (rgb('2c5a59'), rgb('204648'), rgb('4f7c68'), 300, 40, 84)]
    for k, (base, dark, light, gap, w0, w1) in enumerate(ranks):
        x = r.uniform(-60, 60)
        while x < cv.w + 100:
            y = horizon + k * 70 + r.uniform(-20, 40); lean = r.uniform(-90, 90); w = r.uniform(w0, w1)
            limb(cv, [(x, y + 160), (x + lean * .1, y - 110), (x - lean * .5, y - 280), (x + lean, y - 520), (x + lean * .4, -80)], [w * 1.8, w, w * .8, w * .7, w * .5], base, dark, light, None, .35, 0, 1.4)
            for _ in range(2):
                by = r.uniform(y - 460, y - 160); s = r.choice([-1, 1])
                limb(cv, [(x, by), (x + s * r.uniform(50, 100), by - r.uniform(20, 90)), (x + s * r.uniform(110, 190), by - r.uniform(30, 160))], [w * .5, w * .24, 3], base, dark, light, None, .2, 0, 1)
                foliage(cv, x + s * r.uniform(60, 190), by - r.uniform(70, 170), r.uniform(60, 130), r.uniform(30, 60), [dark, base, light], size=9, a=.8)
            x += gap * r.uniform(.7, 1.35)
        x = 0
        while x < cv.w:
            foliage(cv, x, horizon + k * 80 + 130 + r.uniform(-20, 30), r.uniform(100, 180), r.uniform(40, 80), [dark, base], size=12)
            x += r.uniform(90, 180)

def house(cv, x, y, s, lit=True):
    """A tiny dwelling of the old woodland folk; (x, y) is the doorstep."""
    r = cv.r; c = cv.c
    wall = r.choice([rgb('8a6a4c'), rgb('a08255'), rgb('6e5a58')])
    body = [(x - 22 * s, y), (x - 19 * s, y - 34 * s), (x + 20 * s, y - 36 * s), (x + 23 * s, y)]
    cv.fill(body, wall); cv.fill([(x + 2 * s, y), (x + 4 * s, y - 35 * s), (x + 20 * s, y - 36 * s), (x + 23 * s, y)], mix(wall, INK, .45))
    cv.line(body + body[:1], INK, 1.6, .9)
    roof = r.choice([rgb('b4542f'), rgb('3f7a70'), rgb('c4893a'), rgb('7a3f52')])
    cap = [(x - 30 * s, y - 31 * s), (x - 17 * s, y - 52 * s), (x + 1 * s, y - 72 * s - r.uniform(0, 14) * s), (x + 17 * s, y - 52 * s), (x + 31 * s, y - 32 * s)]
    cv.fill(cap, roof); cv.fill(cap[2:] + [(x + 2 * s, y - 34 * s)], mix(roof, INK, .35))
    for i in range(14):
        cv.stroke(x + r.uniform(-20, 20) * s, y - r.uniform(34, 60) * s, r.choice([-.9, .9]), 8 * s, 1.6 * s, mix(roof, (1, .9, .6), .35), .8)
    cv.line(cap + cap[:1], INK, 1.8, .9)
    for wx, wy in ((-9, -20), (11, -22)):
        col = rgb('ffd670') if lit else rgb('1c2430')
        if lit: cv.glow(x + wx * s, y + wy * s, 22 * s, rgb('ffc85a'), .55)
        c.arc(x + wx * s, y + wy * s, 5 * s, 0, TAU); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(1.4); c.stroke()
    cv.fill([(x - 4 * s, y), (x - 4 * s, y - 12 * s), (x, y - 16 * s), (x + 4 * s, y - 12 * s), (x + 4 * s, y)], mix(wall, INK, .7))

def ladder(cv, a, b, s=1.0):
    d = math.dist(a, b); n = max(2, int(d / (11 * s))); ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    for side in (-6 * s, 6 * s):
        cv.line([(a[0] - uy * side, a[1] + ux * side), (b[0] - uy * side, b[1] + ux * side)], INK, 2.0)
    for i in range(n):
        t = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        cv.line([(x - uy * 6 * s, y + ux * 6 * s), (x + uy * 6 * s, y - ux * 6 * s)], rgb('c9a062'), 2.2 * s)

def village_tree(cv, x, y, s, seed=0):
    """A great hollow trunk with a hamlet built around it."""
    r = cv.r
    base, dark, light = rgb('5a5048'), rgb('2c2630'), rgb('b49058')
    for side in (-1, 1):
        limb(cv, [(x + side * 30 * s, y - 70 * s), (x + side * 110 * s, y - 14 * s), (x + side * 200 * s, y + 30 * s)], [80 * s, 40 * s, 6], base, dark, light, INK, .7)
    limb(cv, [(x, y + 40), (x - 24 * s, y - 170 * s), (x + 30 * s, y - 330 * s), (x - 20 * s, y - 520 * s), (x + 10 * s, y - 760 * s)], [210 * s, 150 * s, 118 * s, 104 * s, 80 * s], base, dark, light, INK, .8, 3)
    for dx, dy, ex, ey in ((-20, -330, -230, -420), (30, -400, 250, -520), (-10, -500, -200, -640)):
        limb(cv, [(x + dx * s, y + dy * s), (x + (dx + ex) * .5 * s, y + (dy + ey) * .5 * s + 30 * s), (x + ex * s, y + ey * s)], [56 * s, 28 * s, 8], base, dark, light, INK, .6)
        foliage(cv, x + ex * s, y + ey * s - 20 * s, 130 * s, 66 * s, [rgb('173c3a'), rgb('2f6650'), rgb('87a352')], size=10 * s + 3)
    for dx, dy in ((-86, -175), (78, -250), (-70, -340), (70, -130), (0, -60)):
        px, py = x + dx * s, y + dy * s
        cv.fill([(px - 46 * s, py), (px + 46 * s, py - 3), (px + 30 * s, py + 9 * s), (px - 34 * s, py + 11 * s)], rgb('7a5a34'))
        cv.line([(px - 46 * s, py), (px + 46 * s, py - 3)], INK, 2)
        house(cv, px, py - 1, s * .9)
    ladder(cv, (x - 80 * s, y - 170 * s), (x - 58 * s, y - 62 * s), s)
    ladder(cv, (x + 76 * s, y - 245 * s), (x + 68 * s, y - 135 * s), s)

def mid_forest(cv, floor, villages, seed=5):
    """Large twisting trunks, hamlets and giant mushrooms behind the play space."""
    r = cv.r
    base, dark, light = rgb('3d5254'), rgb('1e2c3a'), rgb('8a9a6a')
    x = r.uniform(0, 200)
    while x < cv.w + 100:
        w = r.uniform(70, 140); y = floor + r.uniform(0, 60); s = r.choice([-1, 1])
        if all(abs(x - v) > 300 for v in villages):
            limb(cv, [(x, y), (x + s * 70, y - 210), (x - s * 40, y - 400), (x + s * 110, y - 640), (x + s * 40, y - 900)], [w * 1.7, w, w * .78, w * .7, w * .6], base, dark, light, INK, .5, 2, 1.3, 2.6)
            for _ in range(2):
                by = y - r.uniform(260, 620); t = r.choice([-1, 1])
                limb(cv, [(x + s * 10, by), (x + t * 120, by - r.uniform(0, 80)), (x + t * r.uniform(200, 300), by - r.uniform(40, 200))], [w * .5, w * .24, 6], base, dark, light, INK, .4)
                foliage(cv, x + t * r.uniform(150, 290), by - r.uniform(90, 190), r.uniform(100, 180), r.uniform(46, 88), [rgb('123237'), rgb('235651'), rgb('4f8560'), rgb('9fae58')], size=13)
                twigs(cv, x + t * 160, by - 40, t * -.2 - 1.0 + (t < 0) * -1.0, 90, mix(light, (1, .9, .6), .3), 3, 3)
        x += r.uniform(300, 480)
    for v in villages:
        village_tree(cv, v, floor + 20, 1.0)
    x = r.uniform(100, 300)
    while x < cv.w:
        caps = r.choice([(rgb('c96a32'), rgb('f0c27a')), (rgb('a84438'), rgb('eeb47a')), (rgb('2f8a7c'), rgb('b8e0b0'))])
        for k in range(r.randint(2, 4)):
            mushroom(cv, x + k * r.uniform(26, 60), floor + r.uniform(10, 60), r.uniform(50, 190), r.uniform(24, 70), caps[0], mix(caps[1], INK, .4), caps[1], rgb('ffbe5a') if r.random() < .5 else None, r.uniform(-24, 24), INK)
        x += r.uniform(380, 700)
    x = 0
    while x < cv.w:
        foliage(cv, x, floor + 80, r.uniform(90, 170), r.uniform(50, 90), [rgb('0f2b30'), rgb('1f4c45'), rgb('4c7a50')], size=12)
        if r.random() < .7: fern(cv, x + r.uniform(-40, 40), floor + 50, r.uniform(60, 120), rgb('1d4a42'), rgb('37735a'))
        x += r.uniform(80, 150)
