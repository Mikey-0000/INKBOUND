"""The courier: a posable rubber-hose character and the drawing that renders one pose.

Coordinates are in drawing units with the ground at y=0 under his middle, facing right."""
import math
import cairo
from draw import Pen, INK, hexc, shade, spline

CANVAS = (540, 412)
ANCHOR = (270, 380)          # where (0,0) sits on the canvas

COAT, HOOD, SKIN, RED, SHOE, BAG, BRASS = '#2f6089', '#332744', '#fbe9c6', '#dc3f2c', '#8c3224', '#bd8440', '#ecc45a'
L_LEG = 66

BASE = dict(hip=(0.0, -62.0), lean=0.02, bend=0.0, st=1.0, neck=(0.0, 0.0), tilt=0.0, hs=1.0, turn=0.55,
            eo=1.0, pupil=(3.0, 3.0), brow=0.0, bh=0.0, eyes='pie', mouth='smile', mo=1.0,
            lh=(-58.0, -58.0), rh=(62.0, -60.0), la=2.3, ra=0.7, lshape='relax', rshape='relax', lb=14.0, rb=-14.0,
            lf=(-26.0, -10.0), rf=(30.0, -10.0), lfa=0.0, rfa=0.0, wind=(0.0, 0.0), prop='', wheel=0.0)

def torso_pt(p, x, y):
    """Point in the body: origin at the hips, leaning, stretching and curving, keeping its volume."""
    sx, sy = 1.0 / math.sqrt(p['st']), p['st']
    u = max(0.0, -y / 60.0)
    x, y = x * sx + p['bend'] * u * u * 26.0, y * sy
    ca, sa = math.cos(p['lean']), math.sin(p['lean'])
    return (p['hip'][0] + x * ca - y * sa, p['hip'][1] + x * sa + y * ca)

def head_center(p):
    x, y = torso_pt(p, 6, -106)
    return (x + p['neck'][0], y + p['neck'][1])

def cape_root(p):
    return torso_pt(p, -16, -48)

def curl_root(p):
    h = head_center(p); a = p['tilt'] + p['lean'] * .4
    return (h[0] + math.sin(a) * 50, h[1] - math.cos(a) * 50 * p['hs'])

# ------------------------------------------------------------------ parts

def glove(pen, x, y, ang, shape, sc=1.0):
    c = pen.c; c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    W = '#fffaf0'
    pen.oval(-13, 0, 7, 13, W, 5)                                   # cuff
    if shape == 'fist':
        pen.oval(3, 0, 18, 17, W, 5)
        for k in (-7, 2):
            pen.line([(9, k), (19, k + 1)], 3.5)
        pen.oval(2, 13, 10, 6, W, 4)
    elif shape == 'point':
        pen.oval(26, -5, 16, 6.5, W, 4.5); pen.oval(2, 2, 16, 15, W, 5); pen.oval(8, 12, 10, 6, W, 4)
    elif shape == 'splay':
        for a, d in ((-.95, 24), (-.3, 27), (.35, 26), (1.05, 22)):
            pen.oval(math.cos(a) * d, math.sin(a) * d, 13, 6, W, 4.5, a)
        pen.oval(2, 0, 15, 15, W, 5)
        pen.oval(3, -1, 11, 11, W, 0)
    else:
        for a, d in ((-.55, 18), (.08, 21), (.7, 18)):
            pen.oval(math.cos(a) * d, math.sin(a) * d, 11, 7, W, 4.5, a)
        pen.oval(1, 0, 15, 15, W, 5)
        pen.line([(-6, -5), (5, -6)], 3); pen.line([(-6, 3), (5, 3)], 3)
    c.restore()

def shoe(pen, x, y, ang, sc=1.0):
    c = pen.c; c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    pen.shape([(-18, -7), (-2, -17), (22, -13), (40, -8), (42, 5), (26, 12), (0, 10), (-16, 9)], SHOE, 6, .72, (-4, -6))
    pen.oval(24, -5, 10, 3.5, '#e8b09a', 0, .15)
    c.restore()

def arm(pen, shoulder, hand, bend, ang, shape, far):
    """A sleeve with a shoulder, a soft elbow and a wrist, tapering to the glove."""
    sx, sy = shoulder; hx, hy = hand
    d = math.hypot(hx - sx, hy - sy) or 1
    ux, uy = (hx - sx) / d, (hy - sy) / d
    # length follows the reach, so the elbow only ever bends gently
    total = max(d * 1.05, min(68.0, max(d * 1.12, 42.0)))
    up = total * .52; low = total - up
    a = (up * up - low * low + d * d) / (2 * d)
    off = math.sqrt(max(0.0, up * up - a * a))
    base = (sx + ux * a, sy + uy * a)
    out = -1.0 if far else 1.0                  # elbows point down and away from the body
    elbow = max(((base[0] - uy * off * k, base[1] + ux * off * k) for k in (1, -1)),
                key=lambda e: e[1] + .6 * out * e[0])
    fx, fy = hx - elbow[0], hy - elbow[1]; fl = math.hypot(fx, fy) or 1
    fx, fy = fx / fl, fy / fl
    wrist = (hx - fx * 11, hy - fy * 11)
    c = pen.c
    def trace():
        c.move_to(*shoulder); c.curve_to(*elbow, *elbow, *wrist)
    def point(t):
        q = 1 - t
        return tuple(q ** 3 * shoulder[i] + 3 * q * t * (q + t) * elbow[i] + t ** 3 * wrist[i] for i in (0, 1))
    col = '#24496a' if far else COAT
    for width, paint in ((0, INK), (-9, hexc(col))):      # ink pass, then cloth
        c.set_source_rgba(*(paint if len(paint) == 4 else (*paint, 1)))
        for k in range(14):
            c.set_line_width(27 - 9 * k / 13 + width)
            c.move_to(*point(k / 14)); c.line_to(*point((k + 1) / 14)); c.stroke()
    glove(pen, hx, hy, math.atan2(fy, fx), shape, .8 if far else .86)

def leg(pen, hip, foot, ang, far):
    hx, hy = hip; fx, fy = foot
    dx, dy = fx - hx, fy - hy; d = math.hypot(dx, dy) or 1
    slack = math.sqrt(max(0.0, L_LEG ** 2 - d * d)) * .62      # short leg = bent knee
    mid = ((hx + fx) / 2 + abs(dy) / d * slack + 2, (hy + fy) / 2 - dx / d * slack * (1 if dy > 0 else -1))
    pen.hose(hip, mid, (fx, fy - 4), 18, None)
    shoe(pen, fx, fy, ang, .95 if far else 1.0)

def leg_wheel(pen, hip, phase):
    """Sprinting: the legs blur into the classic cartoon wheel."""
    c = pen.c; cx, cy = hip[0] + 2, hip[1] + 26
    for r, a in ((46, .28), (36, .2)):
        c.save(); c.translate(cx, cy); c.scale(1.15, .78); c.arc(0, 0, r, 0, math.tau); c.restore()
        c.set_source_rgba(*hexc(SHOE, a)); c.set_line_width(13); c.stroke()
    for k in range(5):
        a0 = phase + k * math.tau / 5
        c.save(); c.translate(cx, cy); c.scale(1.15, .78); c.arc(0, 0, 30 + (k % 2) * 18, a0, a0 + .9); c.restore()
        c.set_source_rgba(*INK, .75); c.set_line_width(4); c.stroke()
    for k in range(3):
        a = phase + k * math.tau / 3
        shoe(pen, cx + math.cos(a) * 46, cy + math.sin(a) * 30, a + math.pi / 2, .9)

def cape(pen, pts):
    n = len(pts)
    top, bot = [], []
    for i in range(n):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        w = [9, 20, 27, 31, 30, 24][min(i, 5)]
        nx, ny = -dy / d * w, dx / d * w
        top.append((pts[i][0] + nx, pts[i][1] + ny)); bot.append((pts[i][0] - nx, pts[i][1] - ny))
    tip = pts[-2]
    outline = top + [tip] + bot[::-1]
    c = pen.c
    def trace(seq):
        c.move_to(*seq[0])
        for i in range(1, len(seq)):
            c.line_to(*seq[i])
        c.close_path()
    soft = pen.j(outline)
    c.move_to(*soft[0])
    for seq in (soft[1:n], soft[n:n + 2], soft[n + 2:]):
        for q in seq:
            c.line_to(*q)
    c.close_path()
    c.set_source_rgba(*hexc(RED)); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6.5); c.stroke()
    c.save(); trace(outline); c.clip()
    trace(pts + bot[::-1]); c.set_source_rgba(*shade(RED, .7)); c.fill()
    c.restore()
    pen.line(pts[1:-1], 3, INK, .7)

def eye(pen, x, y, rx, ry, p, side):
    c = pen.c; style = p['eyes']; eo = p['eo']
    if style == 'happy':
        pen.line([(x - rx, y + 7), (x, y - 9), (x + rx, y + 7)], 7.5)
    elif style == 'shut' or (style == 'pie' and eo < .18):
        pen.line([(x - rx, y - 1), (x, y + 7), (x + rx, y - 1)], 7)
    elif style == 'squeeze':
        d = 1 if side < 0 else -1
        pen.line([(x - rx * d, y - 11), (x + rx * d * .7, y), (x - rx * d, y + 11)], 7)
    elif style == 'x':
        pen.line([(x - rx, y - 11), (x, y), (x + rx, y + 11)], 7); pen.line([(x + rx, y - 11), (x, y), (x - rx, y + 11)], 7)
    elif style == 'spiral':
        pts = [(x + math.cos(t) * t * 1.45, y + math.sin(t) * t * 1.45) for t in [i * .7 for i in range(1, 15)]]
        pen.line(pts, 4.5)
    else:
        h = ry * min(1.35, eo)
        pen.oval(x, y, rx * (1 + max(0, eo - 1) * .25), h, '#fffef6', 4.5)
        px, py = x + p['pupil'][0], y + p['pupil'][1]
        pr, ph = rx * .58, min(h * .7, ry * .7) * (.72 if eo > 1.2 else 1)
        pen.dot(px, py, pr, ph)
        # pie cut
        c.move_to(px, py); c.arc(px, py, pr * 1.15, -1.0, -.3); c.close_path(); c.set_source_rgba(*hexc('#fffef6')); c.fill()

def brows(pen, x0, x1, y, p):
    for x, side in ((x0, -1), (x1, 1)):
        a = p['brow'] * side * -7
        pen.line([(x - 13, y - p['bh'] - a), (x, y - p['bh'] - 3), (x + 13, y - p['bh'] + a)], 5.5)

def mouth(pen, x, y, p, w=1.0):
    c = pen.c; m = p['mouth']; o = p['mo']
    c.save(); c.translate(x, y); c.scale(w, 1)
    if m == 'smile':
        pen.shape([(-24, -4), (0, 1), (24, -7), (14, 11 * o), (-4, 14 * o), (-18, 8 * o)], '#5e1b1e', 4.5, 0)
        pen.oval(1, 9 * o, 9, 4.5 * o, '#e8705a', 0)
    elif m == 'grin':
        pen.shape([(-30, -8), (0, -3), (30, -12), (20, 18 * o), (0, 27 * o), (-20, 16 * o)], '#5e1b1e', 4.5, 0)
        pen.shape([(-22, -5), (0, -1), (22, -8), (20, -2), (0, 4), (-20, 1)], '#fffef6', 0, 0)
        pen.oval(2, 18 * o, 13, 7 * o, '#e8705a', 0)
    elif m == 'o':
        pen.oval(0, 4, 10 * o, 14 * o, '#5e1b1e', 4.5)
    elif m == 'yawn':
        pen.oval(-2, 9 * o, 19 * o + 2, 27 * o + 2, '#5e1b1e', 5); pen.oval(-1, 24 * o, 12 * o, 8 * o, '#e8705a', 0)
    elif m == 'grit':
        pen.shape([(-24, -5), (0, -9), (26, -6), (20, 8), (0, 6), (-20, 9)], '#fff8e8', 4.5, 0)
        pen.line([(-21, 1), (0, -1), (22, 1)], 2.5)
        for k in (-9, 4, 15):
            pen.line([(k, -6), (k, 6)], 2)
    elif m == 'flat':
        pen.line([(-14, 2), (0, 3), (15, 0)], 5.5)
    elif m == 'wobble':
        pen.line([(-20, 4), (-10, -3), (0, 4), (10, -3), (20, 4)], 5)
    elif m == 'frown':
        pen.line([(-18, 9), (0, -2), (19, 8)], 6)
    elif m == 'tongue':
        pen.line([(-22, -2), (0, 4), (24, -6)], 5.5)
        pen.shape([(-2, 4), (16, 2), (18, 18), (8, 24), (-1, 17)], '#e8705a', 4.5, 0)
    c.restore()

def head(pen, p, curl):
    c = pen.c; hx, hy = head_center(p)
    hs = p['hs']; t = p['turn']
    c.save(); c.translate(hx, hy); c.rotate(p['tilt'] + p['lean'] * .4); c.scale(1 / math.sqrt(hs), hs)
    # hood: the curl is a separate trailing shape so it can overlap the action
    cx, cy = -t * 6, -50
    a = curl
    mx, my = cx + math.sin(a) * 30, cy - math.cos(a) * 30
    ex, ey = mx + math.sin(a * 2.1) * 24, my - math.cos(a * 2.1) * 20
    pen.hose((cx, cy + 10), (mx, my), (ex, ey), 27, HOOD)
    pen.oval(ex, ey, 8, 8, HOOD, 4)
    pen.shape([(-4 - t * 6, -58), (34, -48), (54, -16), (52, 24), (28, 48), (-10, 54), (-46, 34), (-60, 0), (-46, -36)], HOOD, 7, .72, (-9, -9))
    pen.oval(-38, -20, 8, 20, '#7d6a9c', 0, .35)
    # face opening slides round with the turn
    fx = t * 20
    pen.shape([(fx - 6, -32), (fx + 24, -34), (fx + 41, -8), (fx + 36, 28), (fx + 10, 43), (fx - 22, 40), (fx - 40, 18), (fx - 38, -14)], SKIN, 5, .9, (-5, -6))
    ex0, ex1, ey0 = fx - 14 + t * 6, fx + 21 + t * 2, -6
    near = 1.0 - abs(t) * .12
    eye(pen, ex0, ey0, 13 * (1 - max(0, -t) * .25), 19, p, -1)
    eye(pen, ex1, ey0 - 1, 12 * (near if t > 0 else 1.0), 18 * near, p, 1)
    brows(pen, ex0, ex1, ey0 - 24, p)
    mouth(pen, fx + 3 + t * 8, 20, p, 1 - abs(t) * .15)
    pen.oval(fx + 28 + t * 5, 14, 8.5, 6.5, '#ee8268', 3)
    pen.dot(fx - 27, 14, 7, 5, hexc('#ee8268'), .55)
    c.restore()

def body(pen, p):
    T = lambda x, y: torso_pt(p, x, y)
    pen.shape([T(-24, -52), T(6, -57), T(28, -48), T(38, -18), T(46, 10), T(20, 19), T(-12, 17), T(-42, 7), T(-32, -20)], COAT, 6.5, .72, (-7, -7))
    pen.line([T(8, -46), T(12, -14), T(14, 16)], 3, INK, .8)
    for y in (-32, -12):
        x, yy = T(22, y); pen.oval(x, yy, 6, 6, BRASS, 3.5)

def satchel(pen, p, swing):
    T = lambda x, y: torso_pt(p, x, y)
    pen.line([T(18, -50), T(-6, -26), T(-24, -2)], 9, INK)
    pen.line([T(18, -50), T(-6, -26), T(-24, -2)], 4.5, hexc('#8a5a28'))
    bx, by = T(-28, 4)
    c = pen.c; c.save(); c.translate(bx, by - 8); c.rotate(swing); c.translate(0, 8)
    pen.shape([(-19, -13), (15, -15), (19, 14), (0, 18), (-20, 13)], BAG, 5.5, .75, (-4, -5))
    pen.shape([(-20, -14), (16, -16), (13, -1), (-2, 4), (-18, -1)], '#cf9650', 4.5, 0)
    pen.shape([(-8, -16), (6, -22), (10, -14)], '#fff4d8', 3, 0)          # a letter peeking out
    pen.oval(-2, 1, 4.5, 4.5, BRASS, 2.5)
    c.restore()

def scarf(pen, p, tail):
    T = lambda x, y: torso_pt(p, x, y)
    pen.shape([T(-26, -54), T(2, -46), T(32, -54), T(28, -38), T(0, -30), T(-24, -40)], RED, 5.5, .75, (-4, -5))
    a = T(-18, -42)
    pen.shape([a, (tail[0][0], tail[0][1] - 9), (tail[1][0], tail[1][1] - 6), (tail[1][0] + 2, tail[1][1] + 9), (tail[0][0] + 4, tail[0][1] + 11)], RED, 5, .75, (-3, -4))

def envelope(pen, x, y, ang):
    c = pen.c; c.save(); c.translate(x, y); c.rotate(ang)
    pen.shape([(-27, -18), (27, -19), (28, 18), (-28, 17)], '#fff6dc', 4.5, 0)
    pen.line([(-25, -16), (0, 4), (25, -17)], 3.5)
    pen.oval(0, 3, 7, 7, RED, 3)
    c.restore()

def smear_limb(pen, a, b, col, w):
    """One elongated in-between drawing: a tapered streak from where the limb was."""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy)
    if d < 12:
        return
    nx, ny = -dy / d * w, dx / d * w
    mid = ((a[0] + b[0]) / 2 + nx * .9, (a[1] + b[1]) / 2 + ny * .9)
    pen.shape([a, (mid[0] + nx * .5, mid[1] + ny * .5), (b[0] + nx, b[1] + ny), (b[0] + dx / d * w, b[1] + dy / d * w), (b[0] - nx, b[1] - ny), (mid[0] - nx * .7, mid[1] - ny * .7)], col, 4.5, 0)
    for k in (-1.7, 1.7):
        pen.line([(a[0] + nx * k, a[1] + ny * k), (a[0] + dx * .55 + nx * k, a[1] + dy * .55 + ny * k)], 3.5, INK, .8)

def figure(c, p, fx, seed=0, prev=None):
    """Draw one pose. fx holds the follow-through: cape and scarf chains, curl and satchel angles."""
    pen = Pen(c, seed, 0.9)
    smear = p.get('smear', '')
    cape(pen, fx['cape'])
    lsh, rsh = torso_pt(p, -20, -38), torso_pt(p, 24, -36)
    lhip, rhip = torso_pt(p, -13, 8), torso_pt(p, 15, 8)
    if prev and 'hands' in smear:
        smear_limb(pen, prev['lh'], p['lh'], '#fffaf0', 14)
    arm(pen, lsh, p['lh'], p['lb'], p['la'], p['lshape'], True)
    if p['wheel'] > 0:
        leg_wheel(pen, p['hip'], p['wheel'])
    else:
        if prev and 'feet' in smear:
            smear_limb(pen, prev['lf'], p['lf'], SHOE, 12); smear_limb(pen, prev['rf'], p['rf'], SHOE, 12)
        leg(pen, lhip, p['lf'], p['lfa'], True)
        leg(pen, rhip, p['rf'], p['rfa'], False)
    if 'body' in smear:
        for k, (dy, L) in enumerate(((-96, 150), (-62, 190), (-22, 130))):
            x0, y0 = torso_pt(p, -34, dy + 8)
            pen.shape([(x0 + 14, y0 - 13), (x0 - L * .5, y0 - 6), (x0 - L, y0), (x0 - L * .45, y0 + 7), (x0 + 14, y0 + 13)], [HOOD, COAT, SHOE][k], 4, 0)
    body(pen, p)
    satchel(pen, p, fx['satchel'])
    head(pen, p, fx['curl'])
    scarf(pen, p, fx['scarf'])
    if p['prop'] == 'letter':
        envelope(pen, p['rh'][0] + 16, p['rh'][1] - 14, -.15)
    if prev and 'hands' in smear:
        smear_limb(pen, prev['rh'], p['rh'], '#fffaf0', 15)
        mx, my = (prev['rh'][0] + p['rh'][0]) / 2, (prev['rh'][1] + p['rh'][1]) / 2
        glove(pen, mx, my - 8, p['ra'], p['rshape'], .85)
    arm(pen, rsh, p['rh'], p['rb'], p['ra'], p['rshape'], False)
    for mark in p.get('marks', '').split():
        _mark(pen, p, mark)

def _mark(pen, p, mark):
    """Little drawn symbols that sell an emotion."""
    hx, hy = head_center(p)
    if mark == 'sweat':
        x, y = hx + 58, hy - 34
        pen.shape([(x, y - 17), (x + 10, y + 2), (x, y + 11), (x - 10, y + 2)], '#bfe4ef', 4, 0)
    elif mark == 'surprise':
        for a in (-1.9, -1.35, -.8):
            pen.line([(hx + math.cos(a) * 72, hy + math.sin(a) * 74), (hx + math.cos(a) * 100, hy + math.sin(a) * 102)], 7)
    elif mark == 'stars':
        for k in range(3):
            a = p['wind'][1] + k * math.tau / 3
            x, y = hx + math.cos(a) * 62, hy - 60 + math.sin(a) * 16
            pts = [(x + math.cos(i * math.pi / 5 - math.pi / 2) * (13 if i % 2 == 0 else 5), y + math.sin(i * math.pi / 5 - math.pi / 2) * (13 if i % 2 == 0 else 5)) for i in range(10)]
            pen.line(pts + [pts[0]], 8); pen.shape(pts, '#ffd23a', 0, 0)
    elif mark == 'zzz':
        for k in range(3):
            x, y, s = hx + 44 + k * 20, hy - 56 - k * 22, 6 + k * 3
            pen.line([(x - s, y - s), (x + s, y - s), (x - s, y + s), (x + s, y + s)], 4.5)
