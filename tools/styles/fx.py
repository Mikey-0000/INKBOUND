"""Drawn effect animations. White with an ink line, so the game can tint them per world."""
import math, random, os
from common import *

INK_ = (0.08, 0.05, 0.08)

def cell(w=160, h=160):
    s, c = canvas(w, h); c.translate(w / 2, h / 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); return s, c

def stroke(c, w, fill=(1, 1, 1)):
    c.set_source_rgb(*fill); c.fill_preserve(); c.set_source_rgb(*INK_); c.set_line_width(w); c.stroke()

def puff(k):  # dust cloud that swells, breaks into curls, and thins
    s, c = cell(); r = random.Random(4); t = k / 5
    lobes = [(math.cos(a) * (16 + 46 * t), math.sin(a) * (8 + 26 * t) - 10 * t, (24 - 4 * abs(math.sin(a))) * (1 - t * .75)) for a in [i / 6 * math.tau for i in range(6)]]
    for x, y, rr in lobes:
        c.new_sub_path(); c.arc(x, y, max(3, rr + 4), 0, math.tau); c.set_source_rgb(*INK_); c.fill()
    for x, y, rr in lobes:
        c.new_sub_path(); c.arc(x, y, max(2, rr), 0, math.tau); c.set_source_rgb(1, 1, 1); c.fill()
    for x, y, rr in lobes[::2]:
        if rr > 9:
            c.new_sub_path(); c.arc(x, y, rr * .5, .3, 2.4); c.set_source_rgba(*INK_, .6); c.set_line_width(3); c.stroke()
    return to_image(s)

def impact(k):  # spiky burst
    s, c = cell(200, 200); t = k / 4; R1 = 40 + 55 * t; R0 = 14 + 64 * t
    n = 10
    for i in range(n):
        a = i / n * math.tau + .2; L = R1 * (1.0 if i % 2 else .72); w = .22 * (1 - t * .7)
        path(c, [(math.cos(a - w) * R0, math.sin(a - w) * R0), (math.cos(a) * L, math.sin(a) * L), (math.cos(a + w) * R0, math.sin(a + w) * R0)]); stroke(c, 5 * (1 - t * .5))
    if k < 2:
        c.arc(0, 0, 24 + 16 * k, 0, math.tau); stroke(c, 6)
    return to_image(s)

def splash(k):  # ink thrown outwards in teardrops
    s, c = cell(220, 220); t = k / 5; r = random.Random(8)
    if k < 3:
        pts = [(math.cos(i / 16 * math.tau) * (34 + 20 * t) * (1.35 if i % 2 else .8), math.sin(i / 16 * math.tau) * (34 + 20 * t) * (1.35 if i % 2 else .8)) for i in range(16)]
        path(c, pts); c.set_source_rgb(1, 1, 1); c.fill()
    for i in range(11):
        a = i / 11 * math.tau + r.uniform(-.2, .2); d = 26 + 76 * t * r.uniform(.7, 1.15); rr = r.uniform(6, 13) * (1 - t * .8)
        x, y = math.cos(a) * d, math.sin(a) * d + 26 * t * t
        c.save(); c.translate(x, y); c.rotate(a)
        c.move_to(-rr * 2.6, 0); c.curve_to(-rr, -rr, rr, -rr, rr, 0); c.curve_to(rr, rr, -rr, rr, -rr * 2.6, 0); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill(); c.restore()
    return to_image(s)

def twinkle(k):
    s, c = cell(120, 120); t = k / 5; sz = math.sin(min(1, t * 1.15) * math.pi) * 34 + 6
    for dx, dy, q in ((0, 0, 1), (30 * t + 6, -26 * t - 4, .5), (-30 * t - 6, 18 * t + 6, .4)):
        L = sz * q
        c.move_to(dx, dy - L); c.curve_to(dx + 3, dy - 6, dx + 6, dy - 3, dx + L, dy); c.curve_to(dx + 6, dy + 3, dx + 3, dy + 6, dx, dy + L); c.curve_to(dx - 3, dy + 6, dx - 6, dy + 3, dx - L, dy); c.curve_to(dx - 6, dy - 3, dx - 3, dy - 6, dx, dy - L); c.close_path(); stroke(c, 3.5)
    if 0 < k < 4:
        c.arc(0, 0, 16 + 36 * t, 0, math.tau); c.set_source_rgba(1, 1, 1, 1 - t); c.set_line_width(5); c.stroke()
    return to_image(s)

def smear(k):  # dash streak
    s, c = cell(240, 90); t = k / 3
    for y, L, w in ((-22, 150, 11), (0, 210, 17), (22, 130, 10)):
        L *= 1 - t * .5; w *= 1 - t * .7
        c.move_to(100, y); c.curve_to(60, y - w, 40, y - w, 100 - L, y); c.curve_to(40, y + w * .6, 60, y + w * .8, 100, y); c.close_path(); stroke(c, 3)
    return to_image(s)

SETS = dict(puff=(puff, 6), impact=(impact, 5), splash=(splash, 6), twinkle=(twinkle, 6), smear=(smear, 4))

def build(out):
    os.makedirs(out, exist_ok=True)
    for name, (fn, n) in SETS.items():
        for k in range(n):
            fn(k).save(f'{out}/{name}{k}.png')

if __name__ == '__main__':
    build('../../art/fx')
