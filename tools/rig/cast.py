"""Everyone else in the showcase: drawn frame by frame with the same ink and paint."""
import json, math, os
from multiprocessing import Pool
import cairo
from PIL import Image
from anim import Anim
from draw import Pen, INK, hexc, shade, spline
from courier import glove, shoe
import bake

ROOT = bake.ROOT
TAU = math.tau

def clamp01(v):
    return max(0.0, min(1.0, v))

def ramp(t, a, b):
    u = clamp01((t - a) / (b - a))
    return u * u * (3 - 2 * u)

def pie(pen, x, y, rx, ry, look=(2, 3), open_=1.0):
    c = pen.c
    if open_ < .2:
        pen.line([(x - rx, y), (x, y + 5), (x + rx, y)], 5.5); return
    pen.oval(x, y, rx, ry * open_, '#fffef6', 4)
    px, py, pr = x + look[0], y + look[1], rx * .58
    pen.dot(px, py, pr, min(ry * .66, ry * open_ * .72))
    c.move_to(px, py); c.arc(px, py, pr * 1.2, -1.0, -.3); c.close_path(); c.set_source_rgba(*hexc('#fffef6')); c.fill()

def sparkle(pen, x, y, r, col='#ffd23a'):
    pts = [(x + math.cos(i * math.pi / 5 - math.pi / 2) * (r if i % 2 == 0 else r * .4), y + math.sin(i * math.pi / 5 - math.pi / 2) * (r if i % 2 == 0 else r * .4)) for i in range(10)]
    pen.line(pts + [pts[0]], 7); pen.shape(pts, col, 0, 0)

# ---------------------------------------------------------------- acorn grunt
ACORN = dict(st=1.0, lean=0.0, y=0.0, eyes='pie', mouth='grump', brow=1.0, lf=(-26.0, -7.0), rf=(26.0, -7.0), lh=(-56.0, -46.0), rh=(56.0, -46.0), cap=0.0, wheel=0.0, marks='', flat=0.0)

def acorn(c, p, seed):
    pen = Pen(c, seed)
    flat = p['flat']
    sx, sy = (1 / math.sqrt(p['st'])) * (1 + flat * .7), p['st'] * (1 - flat * .72)
    hip = -26 * (1 - flat * .7) + p['y']
    for side, foot in ((-1, p['lf']), (1, p['rf'])):
        if p['wheel']:
            continue
        pen.hose((side * 18 * sx, hip), (side * 30 * sx, (hip + foot[1]) / 2), (foot[0], foot[1] - 4), 13)
        shoe(pen, foot[0], foot[1], 0, .72)
    if p['wheel']:
        for k in range(4):
            a = p['wheel'] + k * TAU / 4
            c.save(); c.translate(0, -14); c.scale(1.3, .62); c.arc(0, 0, 30, a, a + 1.0); c.restore(); c.set_source_rgba(*INK, .7); c.set_line_width(4); c.stroke()
        for k in range(2):
            a = p['wheel'] * 1 + k * math.pi
            shoe(pen, math.cos(a) * 36, -14 + math.sin(a) * 18, a + math.pi / 2, .7)
    c.save(); c.translate(0, hip); c.rotate(p['lean']); c.scale(sx, sy)
    for side, hand in ((-1, p['lh']), (1, p['rh'])):
        hx, hy = hand[0] / sx, (hand[1] - hip) / sy
        pen.hose((side * 40, -34), (side * 62, (hy - 34) / 2), (hx, hy), 12)
        glove(pen, hx, hy, 0 if side > 0 else math.pi, 'fist', .62)
    pen.shape([(0, 8), (38, -6), (50, -40), (42, -70), (0, -80), (-42, -70), (-50, -40), (-38, -6)], '#cd8c46', 7, .74, (-8, -8))
    pen.oval(-26, -34, 6, 16, '#eab36c', 0)
    e, look = p['eyes'], (4, 3)
    for ex, side in ((-6, -1), (26, 1)):
        if e == 'pie': pie(pen, ex, -44, 12, 16, look)
        elif e == 'wide': pie(pen, ex, -46, 15, 22, (2, 1))
        elif e == 'x':
            pen.line([(ex - 9, -52), (ex + 9, -36)], 6); pen.line([(ex + 9, -52), (ex - 9, -36)], 6)
        elif e == 'spiral':
            pen.line([(ex + math.cos(t) * t * 1.2, -44 + math.sin(t) * t * 1.2) for t in [i * .7 for i in range(1, 14)]], 4)
        else:
            pen.line([(ex - 10, -52), (ex + 8, -44), (ex - 10, -36)] if side < 0 else [(ex + 10, -52), (ex - 8, -44), (ex + 10, -36)], 6)
        b = p['brow']
        pen.line([(ex - 14, -62 - b * 4 * (side < 0) + (0 if side < 0 else -b * 4)), (ex + 14, -62 - b * 4 * (side > 0) + (0 if side > 0 else -b * 4))] if False else
                 [(ex - 14, -63 - (6 * b if side < 0 else -5 * b)), (ex + 14, -63 - (-5 * b if side < 0 else 6 * b))], 7)
    m = p['mouth']
    if m == 'grump': pen.line([(-8, -14), (10, -24), (28, -12)], 6)
    elif m == 'o': pen.oval(10, -16, 9, 12, '#5e1b1e', 4.5)
    elif m == 'roar':
        pen.shape([(-12, -24), (10, -30), (36, -24), (28, 0), (10, 4), (-6, -2)], '#5e1b1e', 4.5, 0)
        pen.shape([(-8, -22), (0, -14), (8, -25), (16, -15), (24, -25), (32, -21), (10, -28)], '#fffef6', 0, 0)
    else: pen.line([(-10, -14), (0, -22), (10, -12), (20, -22), (30, -14)], 5)
    c.save(); c.translate(0, -68); c.rotate(p['cap']); c.translate(0, 68)
    pen.shape([(-56, -64), (-40, -96), (0, -108), (42, -96), (58, -64), (28, -70), (0, -66), (-28, -70)], '#7b5330', 7, .72, (-6, -8))
    for x, y in ((-30, -82), (-6, -92), (20, -86), (36, -76), (-14, -76)):
        pen.line([(x - 6, y), (x, y + 6), (x + 7, y)], 3)
    pen.hose((0, -106), (2, -128), (20, -126), 12)
    c.restore(); c.restore()
    top = hip - 108 * sy
    if 'bang' in p['marks']:
        pen.shape([(58, top - 30), (78, top - 34), (70, top + 4), (62, top + 4)], '#ffd23a', 5, 0); pen.oval(66, top + 20, 8, 8, '#ffd23a', 5)
    if 'stars' in p['marks']:
        for k in range(3):
            a = p['cap'] * 14 + k * TAU / 3
            sparkle(pen, math.cos(a) * 56, top - 8 + math.sin(a) * 14, 13)
    if 'dust' in p['marks']:
        for k, (x, r) in enumerate(((-62, 13), (-84, 10), (-100, 7))):
            pen.oval(x, -14 - k * 7, r, r * .85, '#fdf3da', 4)

def K(t, ease='io', **o):
    return (t, o, ease)

ACORN_ANIMS = {
    'idle': Anim(12, [K(0), K(6, st=.93, y=2.0, lh=(-58, -40), rh=(58, -40), cap=.03)], fps=9, loop=True),
    'walk': Anim(10, [K(0, lf=(-34, -7), rf=(30, -7), y=0.0, lean=.08), K(3, lf=(-4, -24), rf=(4, -7), y=-7.0, st=1.06), K(5, lf=(30, -7), rf=(-34, -7), y=0.0, st=1.0, lean=-.08), K(8, lf=(4, -7), rf=(-4, -24), y=-7.0, st=1.06)], fps=12, loop=True),
    'notice': Anim(10, [K(0, 'snap'), K(1, st=.82, y=4.0, eyes='wide', mouth='o'), K(3, 'over', y=-40.0, st=1.3, lf=(-30, -34), rf=(30, -30), lh=(-70, -96), rh=(70, -96), brow=-.8, marks='bang'), K(6, y=0.0, st=.8, lf=(-30, -7), rf=(30, -7), lh=(-62, -50), rh=(62, -50), cap=-.12), K(9, st=1.0, eyes='pie', mouth='grump', brow=1.0, cap=0.0, marks='')], fps=14),
    'antic': Anim(12, [K(0, lean=0.0), K(3, lean=-.3, st=.86, lh=(-62, -70), rh=(30, -40), rf=(44, -18), mouth='roar', brow=1.5), K(5, rf=(20, -7), marks='dust'), K(7, rf=(44, -18), marks=''), K(9, rf=(20, -7), marks='dust'), K(11, lean=-.42, st=.74, y=4.0, lf=(-40, -7), rf=(34, -7), lh=(-74, -60), rh=(40, -36))], fps=12),
    'charge': Anim(6, [K(f, 'lin', lean=.42, st=1.06 + .05 * (f % 2), y=-6.0 - 5 * (f % 2), wheel=.01 + f / 6 * TAU, lh=(-74, -76), rh=(-50, -60), mouth='roar', brow=1.5, cap=-.1, marks='dust') for f in range(6)], fps=18, loop=True),
    'skid': Anim(8, [K(0, lean=-.4, st=.9, rf=(58, -10), lf=(26, -7), lh=(-78, -90), rh=(78, -92), eyes='wide', mouth='o', brow=-.8, marks='dust'), K(4, lean=-.55, st=.82, lh=(-70, -106), rh=(84, -80), cap=-.2), K(7, lean=-.35, lh=(-84, -84), rh=(70, -104), cap=.1)], fps=14),
    'dizzy': Anim(14, [K(f, 'lin', lean=.2 * math.sin(f / 14 * TAU), st=.96, eyes='spiral', mouth='wobble', brow=-.6, cap=.14 * math.sin(f / 14 * TAU - 1.2), lf=(-32, -7), rf=(32, -7), lh=(-60, -20), rh=(60, -20), marks='stars') for f in range(14)], fps=12, loop=True),
    'squash': Anim(14, [K(0, 'snap', flat=1.0, eyes='x', mouth='wobble', brow=-.5, lf=(-56, -7), rf=(56, -7), lh=(-80, -12), rh=(80, -12), marks='stars'), K(4, flat=.92), K(6, 'over', flat=.0, st=1.5, y=-24.0, lf=(-24, -20), rf=(24, -20), lh=(-60, -110), rh=(60, -110), eyes='wide', mouth='o', marks=''), K(9, st=.75, y=2.0, lf=(-34, -7), rf=(34, -7), lh=(-66, -30), rh=(66, -30), eyes='squint'), K(13, st=1.0, y=0.0, eyes='squint', mouth='grump', brow=.2, lh=(-50, -30), rh=(50, -30))], fps=15),
}

# ---------------------------------------------------------------- the old tree
PALMS = [(140.0, -120.0), (275.0, -210.0)]   # tops of the two branch steps

def leaves(pen, x, y, r, col, seed):
    pts = []
    for i in range(14):
        a = i / 14 * TAU
        k = 1.16 if i % 2 else .9
        pts.append((x + math.cos(a) * r * k, y + math.sin(a) * r * .72 * k))
    pen.shape(pts, col, 7, .78, (-12, -12))
    import random
    rr = random.Random(seed)
    for _ in range(int(r / 6)):
        lx, ly = x + rr.uniform(-.7, .7) * r, y + rr.uniform(-.45, .45) * r
        pen.line([(lx - 9, ly), (lx, ly + 7), (lx + 10, ly - 1)], 3.5, INK, .45)

def branch(pen, start, palm, grow, seed):
    """A limb that unfurls from the trunk and ends in a flat leafy hand you can stand on."""
    px, py = palm
    fold = (start[0] + 40, start[1] - 150)          # tucked up among the leaves
    ex, ey = fold[0] + (px - fold[0]) * grow, fold[1] + (py + 16 - fold[1]) * grow
    bow = (1 - grow) * -60 + 34
    mid = ((start[0] + ex) / 2, max(start[1], ey) + bow)
    pen.hose(start, mid, (ex, ey), 40, '#8b6240')
    w = 34 + 52 * grow
    for k in (-1, 0, 1):
        pen.hose((ex, ey), (ex + k * w * .5, ey + 6), (ex + k * w * .9, ey + 2), 22, '#8b6240')
    pen.shape([(ex - w, ey - 8), (ex - w * .5, ey - 17), (ex, ey - 12), (ex + w * .55, ey - 18), (ex + w, ey - 7), (ex + w * .5, ey + 1), (ex - w * .45, ey + 3)], '#93b45c', 6, .76, (-4, -6))
    leaves(pen, ex + w * .9, ey + 14, 24 * grow + 8, '#6f9a52', seed)

def tree(c, state, f, seed):
    """state: asleep, wake, awake, worried. Frame f drives the performance."""
    pen = Pen(c, seed, 1.3)
    wake = dict(asleep=0.0, wake=f / 27.0, awake=1.0, worried=1.0)[state]
    breathe = math.sin(f / 8 * TAU) if state == 'asleep' else (math.sin(f / 8 * TAU) * .4 if state == 'awake' else 0)
    eyes = ramp(wake, .08, .3)
    yawn = ramp(wake, .28, .42) * (1 - ramp(wake, .55, .68))
    stretch = ramp(wake, .3, .48) * (1 - ramp(wake, .55, .75))
    grow = ramp(wake, .62, .95)
    if state in ('awake', 'worried'):
        grow = 1.0
    quake = math.sin(wake * 70) * ramp(wake, 0, .12) * (1 - ramp(wake, .14, .3)) * 5
    c.save(); c.translate(quake, 0)
    hi = 1.0 + stretch * .07 + breathe * .012
    top = lambda x, y: (x, y * hi)
    for k, (dx, dy, r) in enumerate(((-120, -385, 98), (130, -395, 90), (10, -470, 118))):
        leaves(pen, dx + stretch * (dx * .14), top(0, dy)[1] - breathe * 4, r, ['#5c8a4e', '#659352', '#73a158'][k], 40 + k)
    # far arm, stretching in the yawn
    ax = -168 - stretch * 30
    ay = -150 - stretch * 190
    pen.hose((-56, -230), (-150, -190 - stretch * 40), (ax, ay), 34, '#7c5636')
    for k in (-.8, 0, .8):
        pen.hose((ax, ay), (ax - 20 + k * 14, ay - 12 + k * 8), (ax - 34 + k * 24, ay - 24 + k * 22), 17, '#7c5636')
    pen.shape([(-112, 8), (-64, -26), (-60, -130), (-70, -250), top(-44, -352), top(0, -340), top(48, -356), (74, -250), (62, -130), (68, -30), (118, 6), (46, -2), (8, 14), (-34, -4)], '#946944', 8, .74, (-14, -6))
    for x0, y0, y1 in ((-40, -40, -118), (32, -30, -96), (-8, -12, -58), (46, -110, -150)):
        pen.line([(x0, y0), (x0 - 7, (y0 + y1) / 2), (x0 + 3, y1)], 4.5, hexc('#543420'), .8)
    pen.oval(-40, -150, 13, 20, '#5d3b24', 5); pen.oval(-40, -150, 5, 9, '#3a2416', 0)
    # face
    fy = -250 * hi
    worried = state == 'worried'
    for ex, side in ((-26, -1), (34, 1)):
        if eyes < .15:
            pen.line([(ex - 20, fy - 2), (ex, fy + 11), (ex + 20, fy - 2)], 7.5)
        elif yawn > .4:
            pen.line([(ex - 18, fy - 8), (ex, fy + 4), (ex + 18, fy - 8)], 8)
        else:
            pen.oval(ex, fy, 21, 28 * eyes, '#fffaf0', 5)
        lift = 14 * eyes + (10 if worried else 0)
        slant = (-9 if worried else 3) * side
        pen.line([(ex - 26, fy - 30 - lift + slant), (ex, fy - 36 - lift), (ex + 26, fy - 30 - lift - slant)], 14, hexc('#543420'))
    pen.shape([(-4, fy + 6), (16, fy + 12), (22, fy + 46), (4, fy + 54), (-12, fy + 40)], '#8a5f3d', 6, .8, (-4, -4))
    my = fy + 82
    if yawn > .05:
        pen.oval(6, my + yawn * 8, 20 + yawn * 16, 6 + yawn * 40, '#3a1512', 6); pen.oval(8, my + yawn * 34, yawn * 20, yawn * 11, '#d0665a', 0)
    elif worried:
        pen.oval(6, my + 4, 14, 18, '#3a1512', 6)
    elif eyes > .6:
        pen.shape([(-30, my - 10), (6, my - 2), (44, my - 12), (30, my + 16), (6, my + 24), (-18, my + 14)], '#3a1512', 6, 0)
        pen.oval(8, my + 13, 15, 7, '#d0665a', 0)
    else:
        pen.line([(-20, my), (6, my + 7), (30, my - 2)], 7)
    pen.dot(-58, fy + 40, 17, 10, hexc('#e0775a'), .5); pen.dot(66, fy + 40, 17, 10, hexc('#e0775a'), .5)
    branch(pen, (44, -170), PALMS[0], grow, 61)
    branch(pen, (52, -290), PALMS[1], ramp(grow, .2, 1.0) if state == 'wake' else grow, 62)
    for k, (dx, dy, r) in enumerate(((-72, -425, 74), (80, -440, 70), (-2, -395, 60))):
        leaves(pen, dx + stretch * (dx * .2), top(0, dy)[1] - breathe * 5, r, ['#7fae60', '#76a65a', '#88b766'][k], 50 + k)
    if state == 'asleep':
        for k in range(3):
            x, y, s = 96 + k * 30 + f % 8 * 2, -300 - k * 34 - f % 8 * 4, 8 + k * 4
            pen.line([(x - s, y - s), (x + s, y - s), (x - s, y + s), (x + s, y + s)], 6)
    c.restore()

# ---------------------------------------------------------------- small folk
PETALS = ['#f2889c', '#f6c34a', '#9fb6ee']

def flower(c, state, f, seed, hue):
    pen = Pen(c, seed, .8)
    t = f / 16 * TAU
    hop = head = sway = arm = 0.0; st = 1.0; face = 'calm'
    if state == 'sway':
        sway = math.sin(f / 8 * TAU) * 7; head = math.sin(f / 8 * TAU - .9) * .12; arm = math.sin(f / 8 * TAU) * 6
    else:
        beat = abs(math.sin(t))
        hop = -beat * 22; st = .8 + beat * .36; sway = math.sin(t) * 20; head = math.sin(t - .8) * .42; arm = 30 + math.sin(t * 2) * 24; face = 'joy'
    base = (0, hop * .4)
    top = (sway, -62 * st + hop)
    pen.hose(base, (-sway * .8, -30 * st + hop), top, 14, '#6f9a44')
    for side in (-1, 1):
        a = (sway * .2, -28 * st + hop)
        b = (side * 34 + sway * .5, -36 * st + hop - arm * (1 if side > 0 or face == 'joy' else -1) * .7)
        pen.shape([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 12), b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 9)], '#8ab858', 4.5, .78, (-3, -4))
    if hop < -2:
        for side in (-1, 1):
            pen.hose(base, (side * 14, hop * .1), (side * 16, -4), 9)
    c.save(); c.translate(*top); c.rotate(head)
    for k in range(7):
        a = k / 7 * TAU - math.pi / 2 + (t * .25 if state == 'dance' else 0)
        pen.oval(math.cos(a) * 22, -18 + math.sin(a) * 22, 16, 11, PETALS[hue], 4.5, a)
    pen.oval(0, -18, 21, 20, '#fff0c2', 5)
    if face == 'joy':
        for ex in (-8, 9):
            pen.line([(ex - 5, -19), (ex, -26), (ex + 5, -19)], 4)
        pen.shape([(-10, -13), (0, -10), (11, -14), (6, -3), (-4, -3)], '#5e1b1e', 3.5, 0)
    else:
        blink = f % 8 == 6
        for ex in (-7, 8):
            pie(pen, ex, -23, 5.5, 8, (1, 1), .1 if blink else 1.0)
        pen.line([(-8, -10), (0, -6), (9, -11)], 3.5)
    c.restore()

def bird(c, state, f, seed):
    pen = Pen(c, seed, .7)
    look, lift, flap, st = 1.0, 0.0, None, 1.0
    if state == 'perch':
        look = [1, 1, 1, .3, -1, -1, -1, -1, -.3, 1, 1, 1][f]; st = 1 + (.06 if f in (2, 9) else 0)
    elif state == 'startle':
        lift = [0, 4, -20, -30, -34][f]; st = [1, .7, 1.4, 1.25, 1.15][f]; flap = [None, None, -1.0, .8, -1.0][f]
    else:
        lift = -30 + math.sin(f / 6 * TAU) * 5; flap = math.cos(f / 6 * TAU)
    y = -22 + lift
    if state == 'perch':
        for x in (-6, 8):
            pen.line([(x, y + 14), (x, -3)], 3.5); pen.line([(x - 6, -2), (x + 7, -2)], 3.5)
    pen.shape([(-20, y + 2), (-42, y - 8), (-38, y + 6), (-44, y + 14), (-18, y + 12)], '#2f5578', 4.5, 0)
    pen.oval(0, y, 22 / math.sqrt(st), 18 * st, '#5b93c4', 5, cel=.76)
    pen.oval(3 * look, y + 7, 13, 9, '#f6e8c4', 0)
    hx = 8 * look
    pen.shape([(hx + 14 * look, y - 16), (hx + 34 * look, y - 11), (hx + 14 * look, y - 6)], '#f2a63a', 4, 0)
    wide = state == 'startle' and f > 0
    for k in ((hx - 3, hx + 11) if look > 0 else (hx - 11, hx + 3)):
        pie(pen, k, y - 16, 6.5 if wide else 5.5, 10 if wide else 8, (1.5 * look, 1))
    pen.line([(hx - 6, y - 34 * st + 6), (hx - 1, y - 30 * st + 4), (hx + 1, y - 38 * st + 6)], 4)
    if flap is None:
        pen.shape([(-14, y - 2), (6, y + 2), (-2, y + 13), (-22, y + 8)], '#41739f', 4.5, 0)
    else:
        pen.shape([(-8, y - 2), (8, y), (-6, y - 30 * flap), (-30, y - 26 * flap), (-20, y - 2)], '#41739f', 4.5, 0)

def bigbird(c, state, f, seed):
    pen = Pen(c, seed, 1.2)
    t = f / 12 * TAU
    flap = math.cos(t); bob = math.sin(t - .5) * 10
    by = -130 + bob
    def wing(side, col, dx):
        tipx, tipy = -40 + dx - flap * 14, by - 20 - flap * 120
        pen.shape([(dx + 34, by - 14), (dx - 20, by - 34 - flap * 66), (tipx - 40, tipy - 14), (tipx - 70, tipy + 18), (tipx - 42, tipy + 22), (tipx - 56, tipy + 50), (tipx - 26, tipy + 46), (dx - 40, by + 6 - flap * 30), (dx - 10, by + 14)], col, 7, .76, (-8, -8))
    wing(-1, '#356486', 26)
    for k in (-1, 0, 1):
        pen.shape([(-70, by + 6), (-150, by - 6 + k * 24 + math.sin(t + k) * 8), (-176, by + 14 + k * 30 + math.sin(t + k) * 10), (-136, by + 22 + k * 20), (-66, by + 24)], ['#2f5578', '#41739f', '#2f5578'][k + 1], 6, 0)
    pen.oval(0, by, 88, 52, '#5b93c4', 8, -.08, .76)
    pen.oval(12, by + 18, 56, 28, '#f6e8c4', 0)
    hx, hy = 84, by - 46 + math.sin(t - 1.2) * 7
    pen.hose((48, by - 18), (78, by - 20), (hx, hy), 42, '#5b93c4')
    pen.oval(hx + 6, hy - 8, 40, 36, '#5b93c4', 7, cel=.78)
    pen.shape([(hx + 36, hy - 16), (hx + 90, hy - 2), (hx + 58, hy + 6), (hx + 34, hy + 8)], '#f2a63a', 6, .8, (-3, -4))
    pen.shape([(hx + 36, hy + 6), (hx + 68, hy + 12), (hx + 34, hy + 18)], '#d9852c', 5, 0)
    pie(pen, hx + 6, hy - 18, 10, 16, (3, 2)); pie(pen, hx + 27, hy - 17, 9, 14, (3, 2))
    pen.line([(hx - 6, hy - 40), (hx + 6, hy - 37), (hx + 16, hy - 42)], 6)
    for k in range(3):
        pen.hose((hx - 2 - k * 6, hy - 36), (hx - 18 - k * 12, hy - 60 - k * 4), (hx - 38 - k * 14 - math.sin(t) * 6, hy - 52 - k * 2), 13)
    pen.shape([(30, by - 30), (64, by - 10), (40, by + 4)], '#dc3f2c', 5, 0)     # a postal neckerchief
    grab = state == 'carry'
    for x in (-18, 22):
        pen.line([(x, by + 44), (x - 4, -40), (x + (0 if grab else 6), -12 if grab else -22)], 9, hexc('#d9852c'))
        for k in (-1, 0, 1):
            pen.line([(x, -12 if grab else -22), (x + k * 13, (-2 if grab else -8)), (x + k * 9 + 5, (8 if grab else -2))], 7)
    wing(1, '#41739f', -6)

def mushroom(c, state, f, seed):
    pen = Pen(c, seed, .9)
    st = 1.0
    if state == 'squash':
        st = [.5, .46, .7, 1.38, 1.22, .86, .92, 1.1, .97, 1.0][f]
    else:
        st = 1 + math.sin(f / 8 * TAU) * .025
    sx = 1 / math.sqrt(st)
    hit = state == 'squash' and f < 3
    pen.shape([(-30 * sx, 0), (-22 * sx, -40 * st), (-25 * sx, -58 * st), (25 * sx, -58 * st), (23 * sx, -40 * st), (32 * sx, 0), (0, 5)], '#f6e3ba', 6, .82, (-5, -4))
    if hit:
        for side in (-1, 1):
            x = side * 11
            pen.line([(x - 7 * side, -38 * st - 7), (x + 5 * side, -38 * st), (x - 7 * side, -38 * st + 5)], 4.5)
        pen.line([(-12, -14 * st), (-4, -20 * st), (4, -13 * st), (12, -20 * st)], 4)
    else:
        for x in (-10, 11):
            pie(pen, x, -36 * st, 7.5, 11 * min(1.2, st), (1, 2), .1 if state == 'idle' and f == 6 else 1.0)
        if st > 1.15:
            pen.oval(1, -15 * st, 8, 9, '#5e1b1e', 4)
        else:
            pen.line([(-11, -18 * st), (0, -11 * st), (12, -19 * st)], 4.5)
    cy = -58 * st
    pen.shape([(-66 * sx, cy + 8), (-54 * sx, cy - 30 * st), (0, cy - 52 * st), (54 * sx, cy - 30 * st), (66 * sx, cy + 8), (28, cy - 2), (0, cy + 6), (-28, cy - 2)], '#d8432f', 7, .74, (-8, -8))
    for x, y, r in ((-28, -22, 13), (14, -34, 16), (42, -10, 9), (-48, -6, 8)):
        pen.oval(x * sx, cy + y * st, r, r * .78 * st, '#fbeac0', 4)

def paintbrush(c, state, f, seed):
    """Anchor = bristle tip. It sweeps to the right, so the bristles drag behind."""
    pen = Pen(c, seed, 1.0)
    bend = math.sin(f / 8 * TAU) * 14
    pen.shape([(34, -150), (78, -158), (170, -408), (156, -422), (136, -418)], '#d8402c', 8, .76, (-8, -6))
    pen.oval(152, -416, 18, 18, '#d8402c', 7)
    pen.shape([(20, -112), (30, -154), (86, -162), (84, -116)], '#e9c25a', 8, .74, (-6, -6))
    pen.line([(26, -128), (84, -134)], 5); pen.line([(28, -142), (85, -149)], 5)
    pen.shape([(22, -116), (84, -118), (76, -66), (40, -26), (-18 - bend, -2), (-4, -30), (12, -74)], '#f3e3bd', 8, .8, (-6, -6))
    pen.shape([(34, -62), (66, -70), (38, -24), (-18 - bend, -2), (2, -34)], '#4fb3b0', 6, .8, (-4, -4))
    for x0 in (36, 52, 68):
        pen.line([(x0, -110), (x0 - 12, -76), (x0 - 30 - bend * .4, -44)], 3.5, INK, .55)
    for k in range(5):
        a = (f / 8 + k / 5) % 1
        cols = ['#dc3f2c', '#f2c23a', '#4fb3b0', '#93b45c', '#e87a96']
        pen.oval(-20 - a * 70 - k * 6, -8 - math.sin(a * math.pi) * (40 + k * 9), 9 * (1 - a * .6), 12 * (1 - a * .6), cols[k], 4)
    for ex, look in ((112, -3), (134, -3)):
        pie(pen, ex - 8, -282 + (ex - 112) * -1.8, 9, 15, (look, 3))
    pen.line([(96, -252), (108, -244), (122, -256)], 5)

def leafplank(c, state, f, seed):
    pen = Pen(c, seed, .8)
    u = f / 9
    over = 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2
    w = 8 + 56 * clamp01(over)
    curl = (1 - clamp01(u * 1.2)) * 3.6
    pen.hose((-66, 6), (0, 26 * clamp01(u) + 4), (66, 6), 12, '#6f8f3c')
    pts = [(-w, 0), (-w * .5, -12), (w * .2, -13), (w, -3), (w * .4, 13), (-w * .4, 15)]
    c.save(); c.translate(-66 + w, 0); c.rotate(-curl * .25)
    pen.shape(pts, '#93b45c', 6, .76, (-5, -6))
    pen.line([(-w + 6, 1), (0, 0), (w - 6, -2)], 3.5, INK, .7)
    for k in (-.5, 0, .45):
        pen.line([(k * w, 0), (k * w + 14 * clamp01(u), -9)], 3, INK, .6); pen.line([(k * w, 0), (k * w + 14 * clamp01(u), 10)], 3, INK, .6)
    if curl > .3:
        pen.line([(w + math.cos(t * .8) * (14 - t), math.sin(t * .8) * (14 - t) - 8) for t in range(0, 12)], 5)
    c.restore()

def eraser(c, state, f, seed):
    pen = Pen(c, seed, 1.4)
    t = f / 8 * TAU
    c.save(); c.translate(0, -150); c.rotate(math.sin(t) * .2); c.scale(1 + math.sin(t * 2) * .05, 1 - math.sin(t * 2) * .05)
    for side in (-1, 1):
        hx, hy = side * (158 + math.sin(t + side) * 16), 10 - side * math.sin(t) * 60
        pen.hose((side * 90, -6), (side * 150, -40), (hx, hy), 24)
        glove(pen, hx, hy, 0 if side > 0 else math.pi, 'splay', 2.0)
        pen.hose((side * 46, 90), (side * 66, 118), (side * (70 + math.cos(t) * 22 * side), 138), 24)
        shoe(pen, side * (70 + math.cos(t) * 22 * side) - 10, 142, 0, 1.8)
    pen.shape([(-98, -128), (88, -138), (108, -20), (-96, -8)], '#ee93a8', 10, .76, (-12, -12))
    pen.shape([(-96, -12), (108, -24), (100, 96), (-86, 108)], '#3f6fb0', 10, .74, (-12, -10))
    for x in (-58, -12, 36, 78):
        pen.line([(x, -10), (x + 2, 96)], 9, hexc('#d9c98a'))
    for ex in (-34, 36):
        pie(pen, ex, -76, 22, 30, (-5, 5))
    pen.line([(-70, -120), (-10, -100)], 15); pen.line([(72, -126), (10, -102)], 15)
    pen.shape([(-52, -36), (0, -50), (58, -40), (36, -2), (0, 6), (-32, -6)], '#4a1018', 7, 0)
    pen.shape([(-46, -36), (-24, -20), (-10, -44), (8, -24), (26, -46), (42, -26), (54, -38), (0, -50)], '#fffef6', 0, 0)
    c.restore()
    for k in range(6):
        a = (f / 8 + k / 6) % 1
        pen.oval(-90 - a * 130, -24 - math.sin(a * math.pi) * (20 + k * 14), 13 * (1 - a * .5), 7 * (1 - a * .5), '#ee93a8', 4, a * 9 + k)

def inkpot(c, state, f, seed):
    """A pot of colour, waiting to be jumped on."""
    pen = Pen(c, seed, .9)
    st = [.6, .55, .8, 1.3, 1.15, .9, .95, 1.06, .98, 1.0][f] if state == 'splash' else 1 + math.sin(f / 8 * TAU) * .04
    c.save(); c.scale(1 / math.sqrt(st), st)
    pen.shape([(-52, 0), (-64, -46), (-46, -78), (-26, -86), (26, -86), (46, -78), (64, -46), (52, 0), (0, 6)], '#3b4f7a', 8, .72, (-10, -10))
    pen.shape([(-32, -84), (-32, -106), (32, -106), (32, -84)], '#e9c25a', 7, .78, (-5, -4))
    pen.shape([(-34, -54), (34, -54), (32, -18), (-32, -18)], '#fff4d8', 4, 0)
    for k, col in enumerate(('#dc3f2c', '#f2c23a', '#4fb3b0')):
        pen.oval(-18 + k * 18, -36, 8, 10, col, 3.5)
    for x in (-15, 17):
        pie(pen, x, -68, 8, 11, (0, -2))
    c.restore()
    top = -106 * st
    pen.shape([(-28, top), (-16, top - 16), (0, top - 6), (14, top - 20), (28, top)], '#4fb3b0', 5, 0)
    if state == 'splash':
        u = f / 9
        for k in range(9):
            a = -math.pi * (.1 + .8 * k / 8)
            r = 20 + 80 * u
            pen.oval(math.cos(a) * r, top + math.sin(a) * r + 90 * u * u, 10 * (1 - u * .7), 13 * (1 - u * .7), ['#dc3f2c', '#f2c23a', '#4fb3b0'][k % 3], 4, a + math.pi / 2)
    else:
        for k in range(2):
            u = (f / 8 + k / 2) % 1
            sparkle(pen, -40 + k * 84, top - 14 - u * 26, 11 * math.sin(u * math.pi) + 2)

def mailbox(c, state, f, seed):
    pen = Pen(c, seed, .9)
    st, joy = 1.0, state == 'happy'
    if joy:
        st = [1, .7, 1.35, 1.2, .85, 1.08, .97, 1.0][f]
    c.save(); c.scale(1 / math.sqrt(st), st)
    pen.shape([(-14, 4), (-10, -70), (10, -70), (14, 4)], '#8b6240', 6, .78, (-4, 0))
    pen.shape([(-48, -68), (-50, -122), (-28, -152), (10, -158), (44, -140), (50, -102), (48, -68)], '#dc3f2c', 7, .74, (-9, -8))
    if joy:
        for ex in (-16, 18):
            pen.line([(ex - 10, -112), (ex, -124), (ex + 10, -112)], 6)
        pen.shape([(-20, -100), (2, -96), (24, -102), (16, -76), (-8, -78)], '#4a1018', 5, 0)
    else:
        pie(pen, -16, -118, 10, 14, (-3, 2), .1 if f == 5 else 1); pie(pen, 16, -118, 10, 14, (-3, 2), .1 if f == 5 else 1)
        pen.line([(-18, -92), (0, -84), (18, -94)], 5.5)
    up = 1.0 if joy else 0.0
    pen.line([(46, -100), (62, -112 - 26 * up)], 8, hexc('#e9c25a'))
    pen.shape([(58, -130 - 26 * up), (84, -124 - 26 * up), (80, -106 - 26 * up), (58, -108 - 26 * up)], '#e9c25a', 5, 0)
    c.restore()

# name: (canvas, anchor, scale, draw, {anim: (frames, fps, loop)})
ACORN_SPEC = {k: (a.n, a.fps, a.loop) for k, a in ACORN_ANIMS.items()}
def pod(c, state, f, seed):
    """A sour seed pod that spits spores. It swells and squints before it fires."""
    pen = Pen(c, seed, .9)
    swell, open_, squint, sway = 1.0, .12, False, 0.0
    if state == 'idle':
        sway = math.sin(f / 8 * math.tau) * 7; swell = 1 + math.sin(f / 8 * math.tau) * .03
    elif state == 'antic':
        k = f / 9
        swell = 1 + k * .34; open_ = .04; squint = True; sway = math.sin(f * 2.6) * k * 5 - k * 14
    else:
        swell = (.78, .86, .95, 1.04, 1.0, 1.0)[f]; open_ = (1.0, .85, .6, .35, .2, .12)[f]; sway = (26, 18, 8, -4, 0, 0)[f]
    for a, ln in ((-2.75, 62), (-.4, 62), (-2.2, 40), (-.95, 40)):
        tip = (math.cos(a) * ln, -8 + math.sin(a) * ln * .45)
        pen.shape([(0, -4), (tip[0] * .5, tip[1] - 14), tip, (tip[0] * .55, tip[1] + 12)], (.20, .46, .32), 5)
    pen.hose((0, -2), (sway * .2, -26), (sway * .6, -46), 16, (.30, .55, .28))
    hx, hy, r = sway, -84, 40 * swell
    pen.oval(hx, hy, r * .95, r, (.55, .20, .42), 6, cel=.74)
    for i in range(5):
        a = -2.5 + i * .5
        pen.dot(hx + math.cos(a) * r * .66, hy + math.sin(a) * r * .72, 5 - abs(i - 2), 5 - abs(i - 2), (.95, .72, .35))
    for k in (-1, 1):
        ex = hx + k * r * .3
        if squint:
            pen.line([(ex - 9, hy - 12 + k * 4), (ex + 9, hy - 6 - k * 4)], 6)
        else:
            pen.oval(ex, hy - 8, 10, 12, (.99, .95, .84), 4)
            pen.dot(ex - 3, hy - 5, 4.5, 6)
            pen.line([(ex - 12, hy - 25 + k * 5), (ex + 12, hy - 20 - k * 5)], 6)
    my = hy + r * .42
    if open_ > .2:
        pen.oval(hx, my + 3, r * .34, r * .34 * open_, (.14, .05, .12), 5)
    else:
        pen.line([(hx - r * .3, my + 4), (hx - r * .08, my - 1), (hx + r * .1, my + 5), (hx + r * .32, my)], 5)


def moth(c, state, f, seed):
    """A dusk moth: the grove's flyer."""
    pen = Pen(c, seed, .8)
    k = math.sin(f / 8 * math.tau)
    bob = -k * 5
    for side, dim in ((-1, .82), (1, 1.0)):
        ang = k * .75
        def wing(rx, ry, a0, col):
            a = a0 - ang * (1 if a0 < 0 else .6)
            cx, cy = -8 + side * 4 + math.cos(a) * rx, bob + math.sin(a) * rx
            pen.oval(cx, cy, rx, ry * (.55 + .45 * abs(math.cos(ang))), tuple(v * dim for v in col), 5, a, cel=.8)
            pen.dot(cx + math.cos(a) * rx * .35, cy + math.sin(a) * rx * .35, 8, 8, (.98, .82, .45))
            pen.dot(cx + math.cos(a) * rx * .35, cy + math.sin(a) * rx * .35, 4, 4)
        wing(34, 22, -2.3, (.36, .55, .60)); wing(24, 15, 2.5, (.60, .34, .46))
    pen.oval(0, bob + 4, 24, 16, (.30, .20, .30), 5, .1)
    for i in range(3):
        pen.line([(-18 + i * 10, bob - 6), (-16 + i * 10, bob + 17)], 3, (.75, .55, .35))
    pen.oval(24, bob - 4, 17, 17, (.44, .30, .40), 5)
    for dx in (20, 32):
        pen.oval(dx, bob - 6, 6, 8, (.99, .95, .84), 3); pen.dot(dx + 1.5, bob - 5, 3, 4)
    for dx, lift in ((20, -34), (32, -30)):
        pen.line([(dx, bob - 19), (dx + 6, bob + lift - 4), (dx + 16, bob + lift + k * 4)], 3.5)
        pen.dot(dx + 16, bob + lift + k * 4, 3.5, 3.5)


CAST = {
    'pod': ((200, 220), (100, 190), .7, pod, dict(idle=(8, 8, True), antic=(10, 12, False), spit=(6, 14, False))),
    'moth': ((200, 170), (100, 85), .7, moth, dict(fly=(8, 14, True))),
    'acorn': ((320, 290), (160, 270), .62, None, ACORN_SPEC),
    'bird': ((130, 110), (65, 98), .8, bird, dict(perch=(12, 5, True), startle=(5, 14, False), fly=(6, 16, True))),
    'eraser': ((540, 420), (270, 396), .75, eraser, dict(rub=(8, 14, True))),
}

def render(name, state, f):
    canvas, anchor, k, fn, _ = CAST[name]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(canvas[0] * k), int(canvas[1] * k))
    c = cairo.Context(s); c.scale(k, k); c.translate(*anchor)
    seed = f * 17 + len(state) * 5
    if name == 'acorn':
        acorn(c, ACORN_ANIMS[state].poses(ACORN)[f], seed)
    else:
        # held poses keep the same ink so loops shimmer only gently
        fn(c, state, f, seed if state not in ('asleep', 'awake', 'worried') else (f // 2) * 17)
    return bake.to_image(s)

def sheet(job):
    name, state = job
    n = CAST[name][4][state][0]
    ims = [render(name, state, f) for f in range(n)]
    w, h = ims[0].size
    cols = min(8, n)
    out = Image.new('RGBA', (cols * w, math.ceil(n / cols) * h))
    for i, im in enumerate(ims):
        out.paste(im, (i % cols * w, i // cols * h))
    out.save(os.path.join(ROOT, 'art', 'cast', f'{name}_{state}.png'), optimize=True)

def build():
    os.makedirs(os.path.join(ROOT, 'art', 'cast'), exist_ok=True)
    jobs = [(n, s) for n, spec in CAST.items() for s in spec[4]]
    with Pool() as pool:
        pool.map(sheet, jobs)
    man = {}
    for name, (canvas, anchor, k, _, spec) in CAST.items():
        man[name] = dict(frame=[int(canvas[0] * k), int(canvas[1] * k)], anchor=[anchor[0] * k, anchor[1] * k], scale=k,
                         anims={s: dict(n=v[0], fps=v[1], loop=v[2], cols=min(8, v[0])) for s, v in spec.items()})
    json.dump(man, open(os.path.join(ROOT, 'art', 'cast', 'manifest.json'), 'w'), indent=1)

def contact(path):
    rows = []
    for name, spec in CAST.items():
        for state, (n, _, _) in spec[4].items():
            pick = [int(i * n / min(n, 8)) for i in range(min(n, 8))]
            ims = [render(name, state, f) for f in pick]
            k = min(1.0, 200 / ims[0].height)
            ims = [im.resize((int(im.width * k), int(im.height * k))) for im in ims]
            row = Image.new('RGBA', (ims[0].width * len(ims), ims[0].height), (150, 180, 165, 255))
            for j, im in enumerate(ims):
                row.alpha_composite(im, (j * im.width, 0))
            rows.append(row)
    pages = [rows[:11], rows[11:]]
    for i, rs in enumerate(pages):
        page = Image.new('RGBA', (max(r.width for r in rs), sum(r.height for r in rs)), (150, 180, 165, 255))
        y = 0
        for r in rs:
            page.paste(r, (0, y)); y += r.height
        page.save(f'{path}{i}.png')

if __name__ == '__main__':
    build()
