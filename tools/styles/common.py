"""Shared helpers and the courier's skeleton, so he stays the same in every style."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from paint import *
from PIL import ImageChops, ImageDraw

W, H = 1280, 720
LW = 2560           # parallax layer width
HW_, HH_ = 420, 360  # hero canvas
AX, AY = 230, 330    # feet anchor inside it

def path(c, pts, closed=True):
    n = len(pts)
    c.move_to(*pts[0])
    for i in range(n if closed else n - 1):
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if closed:
        c.close_path()

def vgrad(c, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops:
        g.add_color_stop_rgba(o, *rgb(col))
    c.set_source(g)

def circ(x, y, rx, ry, n=12):
    return [(x + math.cos(i / n * math.tau) * rx, y + math.sin(i / n * math.tau) * ry) for i in range(n)]

def star(x, y, a, b):
    return [(x + math.cos(i * math.pi / 5 - math.pi / 2) * (a if i % 2 == 0 else b), y + math.sin(i * math.pi / 5 - math.pi / 2) * (a if i % 2 == 0 else b)) for i in range(10)]

def wrapped(c, x, fn, width=LW):
    for dx in (-width, 0, width):
        c.save(); c.translate(x + dx, 0); fn(c); c.restore()

POSES = dict(idle=4, run=8, jump=1, fall=1, dash=1, wall=1, glide=1, hurt=1)

def pose(name, f):
    p = dict(feet=[(-36, -10), (30, -10)], hands=[(-70, -58), (68, -64)], bob=0, lean=0, sx=1, sy=1, wave=0, lift=0, eyes='open', mouth='smile', tail=1.0, glide=False)
    if name == 'idle':
        p.update(bob=math.sin(f / 4 * math.tau) * 5, wave=math.sin(f / 4 * math.tau) * 8, eyes='blink' if f == 3 else 'open', tail=.75)
    elif name == 'run':
        t = f / 8 * math.tau
        p.update(bob=-abs(math.sin(t)) * 16, lean=.13, wave=math.sin(t * 2) * 12,
                 feet=[(-math.cos(t) * 58, -10 - max(0, -math.sin(t)) * 46), (math.cos(t) * 58, -10 - max(0, math.sin(t)) * 46)],
                 hands=[(math.cos(t) * 80, -72 + abs(math.sin(t)) * 10), (-math.cos(t) * 80, -80)])
    elif name == 'jump':
        p.update(sx=.9, sy=1.1, feet=[(-46, -34), (40, -52)], hands=[(-84, -104), (82, -142)], mouth='o', lift=14)
    elif name == 'fall':
        p.update(sx=1.05, sy=.95, feet=[(-44, -16), (46, -24)], hands=[(-92, -122), (88, -124)], mouth='o', lift=-40)
    elif name == 'dash':
        p.update(sx=1.25, sy=.8, lean=.32, feet=[(-96, -34), (-62, -12)], hands=[(-92, -70), (100, -94)], tail=1.25, mouth='o')
    elif name == 'wall':
        p.update(lean=-.12, feet=[(46, -30), (52, 2)], hands=[(-62, -60), (66, -140)])
    elif name == 'glide':
        p.update(feet=[(-24, -16), (22, -8)], hands=[(-46, -214), (56, -214)], glide=True, mouth='o', lift=10)
    elif name == 'hurt':
        p.update(lean=-.3, feet=[(-48, -38), (50, -22)], hands=[(-96, -130), (94, -128)], eyes='x', mouth='o')
    return p

def body_frame(c, p):
    """Apply the upper-body bob, lean and squash around the hips."""
    c.translate(0, -60 + p['bob']); c.rotate(p['lean']); c.scale(p['sx'], p['sy']); c.translate(0, 60)

def body_point(p, x, y):
    x, y = x * p['sx'], (y + 60) * p['sy']
    ca, sa = math.cos(p['lean']), math.sin(p['lean'])
    return (x * ca - y * sa, x * sa + y * ca - 60 + p['bob'])

def inv_body_point(p, x, y):
    x, y = x, y + 60 - p['bob']
    ca, sa = math.cos(-p['lean']), math.sin(-p['lean'])
    return ((x * ca - y * sa) / p['sx'], (x * sa + y * ca) / p['sy'] - 60)

def tail_pts(p):
    t, w, l = p['tail'], p['wave'], p['lift']
    return [(-20, -112), (-86 * t, -132 + w * .6 - l), (-146 * t, -108 - w - l * 1.4), (-176 * t, -128 - w - l * 1.6), (-164 * t, -90 - w - l * 1.4), (-108 * t, -80 + w * .4 - l), (-30, -90)]
