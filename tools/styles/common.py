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

POSES = dict(idle=9, start=2, run=12, turn=2, skid=3, antic=1, jump=3, apex=2, fall=3, land=4, wall=3, dash=3, glide=4, hurt=3, victory=8, ride=4)

def pose(name, f):
    """One drawn key per frame. The cape is not drawn here: the game simulates it."""
    p = dict(feet=[(-36, -10), (30, -10)], hands=[(-70, -58), (68, -64)], bob=0, lean=0, sx=1, sy=1, wave=0, lift=0, eyes='open', mouth='smile', tail=1.0, glide=False)
    T = math.tau
    if name == 'idle':
        k = (f % 8) / 8 * T; br = math.sin(k)
        p.update(bob=br * 5, sx=1 - br * .018, sy=1 + br * .028, hands=[(-70 - br * 4, -58 + br * 5), (68 + br * 4, -64 + br * 6)], eyes='blink' if f == 8 else 'open')
    elif name == 'start':
        p.update(lean=[.3, .24][f], sx=[1.12, 1.04][f], sy=[.86, .96][f], bob=[14, 2][f], mouth='grit' if f == 0 else 'smile',
                 feet=[[(-52, -10), (-6, -10)], [(-74, -30), (30, -12)]][f], hands=[[(-96, -96), (44, -50)], [(56, -92), (-78, -62)]][f])
    elif name == 'run':
        t = f / 12 * T
        step = abs(math.sin(t))
        p.update(bob=-step * 18 + 4, lean=.15, sx=1 + (1 - step) * .06, sy=1 - (1 - step) * .08 + step * .04, mouth='grin' if f % 6 == 3 else 'smile',
                 feet=[(-math.cos(t) * 62, -10 - max(0, -math.sin(t)) * 52), (math.cos(t) * 62, -10 - max(0, math.sin(t)) * 52)],
                 hands=[(math.cos(t) * 86, -70 - max(0, math.cos(t)) * 22), (-math.cos(t) * 86, -78 - max(0, -math.cos(t)) * 22)])
    elif name == 'turn':
        p.update(lean=[-.16, -.04][f], sx=[.72, .9][f], sy=[1.1, 1.04][f], eyes='squint', hands=[(-50, -96), (48, -100)], feet=[(-18, -10), (26, -18)])
    elif name == 'skid':
        p.update(lean=-.26 + f * .05, sx=1.06, sy=.93, eyes='wide' if f == 0 else 'squint', mouth='grit', feet=[(20, -10), (70 - f * 6, -16)], hands=[(-90 + f * 6, -118 + f * 10), (84 - f * 4, -112 + f * 10)])
    elif name == 'antic':
        p.update(sx=1.28, sy=.72, bob=20, eyes='squint', mouth='grit', feet=[(-48, -10), (44, -10)], hands=[(-92, -38), (88, -40)])
    elif name == 'jump':
        p.update(sx=[.78, .86, .93][f], sy=[1.26, 1.15, 1.07][f], feet=[[(-22, -2), (18, -8)], [(-38, -22), (32, -40)], [(-46, -36), (42, -52)]][f],
                 hands=[[(-58, -40), (64, -178)], [(-78, -84), (80, -160)], [(-86, -108), (84, -140)]][f], mouth='o' if f else 'grin')
    elif name == 'apex':
        p.update(sx=1.04, sy=.97, lean=.04 * f, eyes='happy', mouth='grin', feet=[(-50, -40 - f * 4), (46, -44 + f * 4)], hands=[(-96, -112 - f * 8), (94, -118 - f * 8)])
    elif name == 'fall':
        w = (-1) ** f
        p.update(sx=[.96, .92, .94][f], sy=[1.06, 1.1, 1.07][f], eyes='wide', mouth='o', feet=[(-40, -16 + w * 6), (42, -26 - w * 6)], hands=[(-90, -140 + w * 12), (86, -146 - w * 12)])
    elif name == 'land':
        k = [1.0, .66, -.22, .06][f]
        p.update(sx=1 + .34 * k, sy=1 - .34 * k, bob=20 * max(0, k), eyes='squint' if f < 2 else 'open', mouth='grit' if f == 0 else 'smile',
                 feet=[(-44 - 14 * max(0, k), -10), (40 + 14 * max(0, k), -10)], hands=[(-82 - 16 * k, -46 - 40 * (1 - k)), (80 + 16 * k, -48 - 40 * (1 - k))])
    elif name == 'wall':
        w = [0, 6, 12][f]
        p.update(lean=-.14, sy=1.02 + f * .02, eyes='wide' if f == 0 else 'squint', mouth='grit', feet=[(44, -34 + w), (52, -2 + w * .5)], hands=[(-60 - w, -66), (66, -148 + w)])
    elif name == 'dash':
        p.update(sx=[1.6, 1.38, 1.18][f], sy=[.62, .74, .88][f], lean=[.42, .34, .2][f], eyes='squint', mouth='o',
                 feet=[(-112 + f * 22, -34), (-74 + f * 16, -14)], hands=[(-104 + f * 10, -68), (118 - f * 16, -96)])
    elif name == 'glide':
        w = math.sin(f / 4 * T)
        p.update(lean=w * .07, feet=[(-24 + w * 12, -16 - w * 6), (22 + w * 12, -8 + w * 6)], hands=[(-46, -214), (56, -214)], glide=True, eyes='happy', mouth='grin', bob=w * 4)
    elif name == 'hurt':
        p.update(lean=[-.42, -.3, -.14][f], sx=[1.2, .9, 1.04][f], sy=[.8, 1.14, .96][f], eyes='x', mouth='o',
                 feet=[(-48, -44 + f * 14), (52, -26 + f * 6)], hands=[(-100, -140 + f * 22), (96, -136 + f * 22)])
    elif name == 'victory':
        # crouch, leap, pose with one arm up, bounce, settle
        hop = [0, 0, -46, -70, -34, 0, 0, 0][f]
        sy = [.76, 1.22, 1.08, 1.0, .98, .8, 1.06, 1.0][f]
        p.update(bob=hop + (18 if f in (0, 5) else 0), sy=sy, sx=2 - sy, lean=[0, 0, -.1, -.14, -.08, 0, .04, 0][f], eyes='happy' if f > 1 else 'squint', mouth='grin',
                 feet=[(-44, -10 + hop), (40, -10 + hop * (1.3 if f in (2, 3, 4) else 1))],
                 hands=[[(-84, -40), (84, -40)], [(-70, -90), (60, -190)], [(-96, -100), (54, -222)], [(-100, -110), (48, -234)],
                        [(-92, -96), (58, -220)], [(-86, -60), (70, -170)], [(-70, -70), (56, -212)], [(-66, -62), (52, -216)]][f])
    elif name == 'ride':
        w = math.sin(f / 4 * T)
        p.update(lean=w * .08, bob=10 + w * 3, sx=1.05, sy=.95, feet=[(-56, -10), (52, -10)], hands=[(-108, -96 + w * 22), (104, -96 - w * 22)], mouth='grin')
    return p

def cape_anchor(name, f):
    p = pose(name, f)
    return body_point(p, -18, -106)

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
