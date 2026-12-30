"""Gouache painting kit for the Forgotten Inkwood: twisted trunks, roots, foliage,
mushrooms, stonework and water, painted with brush strokes and broken ink lines."""
import math, random
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageChops

TAU = math.tau

def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))

class Canvas:
    def __init__(s, w, h, seed=1):
        s.w, s.h = int(w), int(h)
        s.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, s.w, s.h)
        s.c = cairo.Context(s.surf)
        s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND)
        s.r = random.Random(seed)

    def image(s):
        a = np.frombuffer(s.surf.get_data(), np.uint8).reshape(s.h, s.surf.get_stride() // 4, 4)[:, :s.w].astype(np.float32)
        al = a[..., 3:4]
        col = np.where(al > 0, a[..., [2, 1, 0]] * 255.0 / np.maximum(al, 1), 0)
        return Image.fromarray(np.dstack([np.clip(col, 0, 255), al]).astype(np.uint8), 'RGBA')

    # ---- primitives
    def path(s, pts, close=True):
        c = s.c; c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        if close: c.close_path()

    def fill(s, pts, col, a=1.0):
        s.path(pts); s.c.set_source_rgba(*col, a); s.c.fill()

    def line(s, pts, col, w, a=1.0):
        s.path(pts, False); s.c.set_source_rgba(*col, a); s.c.set_line_width(w); s.c.stroke()

    def stroke(s, x, y, ang, ln, w, col, a=1.0, bend=0.0):
        """One brush mark: a tapered, slightly curved dab."""
        dx, dy = math.cos(ang), math.sin(ang); nx, ny = -dy, dx
        c = s.c; c.new_path()
        c.move_to(x - dx * ln / 2, y - dy * ln / 2)
        c.curve_to(x - dx * ln / 6 + nx * (w + bend), y - dy * ln / 6 + ny * (w + bend), x + dx * ln / 6 + nx * (w + bend), y + dy * ln / 6 + ny * (w + bend), x + dx * ln / 2, y + dy * ln / 2)
        c.curve_to(x + dx * ln / 6 - nx * (w - bend), y + dy * ln / 6 - ny * (w - bend), x - dx * ln / 6 - nx * (w - bend), y - dy * ln / 6 - ny * (w - bend), x - dx * ln / 2, y - dy * ln / 2)
        c.set_source_rgba(*col, a); c.fill()

    def glow(s, x, y, rad, col, a=0.5, squash=1.0):
        c = s.c; c.save(); c.translate(x, y); c.scale(1, squash)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, rad)
        g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(.55, *col, a * .35); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.arc(0, 0, rad, 0, TAU); c.fill(); c.restore()

    def wash(s, stops, x0=0, y0=0, x1=0, y1=None):
        g = cairo.LinearGradient(x0, y0, x1, s.h if y1 is None else y1)
        for t, col, a in stops: g.add_color_stop_rgba(t, *col, a)
        s.c.set_source(g); s.c.paint()

def spline(ctrl, step=10.0):
    """Catmull-Rom through the control points, resampled about every `step` px."""
    p = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        n = max(2, int(math.dist(b, c) / step))
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3) for j in (0, 1)))
    out.append(tuple(ctrl[-1]))
    return out

def widths(n, stops):
    """Width along a spine from [w0, w1, ...] spread evenly."""
    m = len(stops) - 1
    return [stops[min(m - 1, int(i / (n - 1) * m))] + (stops[min(m, int(i / (n - 1) * m) + 1)] - stops[min(m - 1, int(i / (n - 1) * m))]) * (i / (n - 1) * m - min(m - 1, int(i / (n - 1) * m))) for i in range(n)]

def frames(sp):
    out = []
    for i in range(len(sp)):
        a, b = sp[max(0, i - 1)], sp[min(len(sp) - 1, i + 1)]
        d = math.dist(a, b) or 1
        out.append(((b[0] - a[0]) / d, (b[1] - a[1]) / d))
    return out

def limb(cv, ctrl, ws, base, dark, light, ink=None, ridges=1.0, knots=0, rough=1.0, twist=1.5):
    """A gnarled trunk, root or branch: flat gouache body, a turning shadow side,
    grain that twists along the form, knots and a scratchy outline."""
    r = cv.r; sp = spline(ctrl, 9.0); n = len(sp); w = widths(n, ws); tg = frames(sp)
    ph = r.random() * TAU
    def edge(i, k):  # k in -1..1 across the limb
        t = tg[i]
        lump = (math.sin(i * .23 + ph + k) * .09 + math.sin(i * .61 + ph * 2) * .05) * rough
        h = w[i] * .5 * (1 + lump)
        return (sp[i][0] - t[1] * k * h, sp[i][1] + t[0] * k * h)
    outline = [edge(i, 1) for i in range(n)] + [edge(i, -1) for i in range(n - 1, -1, -1)]
    c = cv.c
    cv.fill(outline, base)
    c.arc(*sp[n - 1], w[n - 1] * .44, 0, TAU); c.set_source_rgba(*base, 1); c.fill()
    c.save(); cv.path(outline); c.clip()
    # which side faces the light (upper left)
    lit = [1 if (tg[i][1] * .6 - tg[i][0] * .8) > 0 else -1 for i in range(n)]
    s0 = 1 if sum(lit) >= 0 else -1
    cv.fill([edge(i, -s0 * .05) for i in range(n)] + [edge(i, -s0 * 1.15) for i in range(n - 1, -1, -1)], dark, .72)
    cv.fill([edge(i, -s0 * .55) for i in range(n)] + [edge(i, -s0 * 1.15) for i in range(n - 1, -1, -1)], mix(dark, (0, 0, .05), .35), .7)
    cv.fill([edge(i, s0 * .5) for i in range(n)] + [edge(i, s0 * 1.15) for i in range(n - 1, -1, -1)], light, .55)
    length = sum(math.dist(sp[i], sp[i + 1]) for i in range(n - 1))
    avg = sum(w) / n
    for _ in range(int(length * avg / 230 * ridges) + 4):
        k = r.uniform(-1, 1); i = r.randrange(n); ln = r.randint(3, 12)
        col = r.choice([dark, dark, light, mix(base, dark, .5), mix(base, light, .5)])
        if k * s0 < -.2 and col == light: col = base
        pts = []
        for j in range(ln):
            q = min(n - 1, i + j)
            kk = math.sin(math.asin(max(-1, min(1, k))) + (q / n) * twist * 2.2)
            pts.append(edge(q, kk * .94))
        if len(set(pts)) > 1:
            cv.line(pts, col, r.uniform(1.2, max(2.0, avg * .045)), r.uniform(.3, .8))
    for _ in range(int(length * avg / 900) + 2):          # dry-brush scuffs
        i = r.randrange(n); x, y = edge(i, r.uniform(-.8, .8)); t = tg[i]
        cv.stroke(x, y, math.atan2(t[1], t[0]) + r.uniform(-.2, .2), r.uniform(14, 40), r.uniform(1, 4), r.choice([light, dark, mix(base, (.5, .25, .4), .35)]), r.uniform(.2, .5))
    for _ in range(knots):                               # hollows with grain flowing round them
        i = r.randrange(n // 6, n - n // 6); x, y = edge(i, r.uniform(-.35, .35)); rad = w[i] * r.uniform(.07, .12)
        c.save(); c.translate(x, y); c.rotate(math.atan2(tg[i][1], tg[i][0]) + r.uniform(-.2, .2))
        for q in (2.6, 1.9, 1.35):
            for side in (1, -1):
                pts = [(math.cos(t) * rad * q * r.uniform(1.6, 2.1), side * math.sin(t) * rad * q * .6 + r.uniform(-1, 1)) for t in [k * math.pi / 9 for k in range(10)]]
                cv.line(pts[r.randint(0, 2):r.randint(7, 10)], r.choice([dark, dark, light]), r.uniform(1.2, 2.6), .65)
        pts = [(math.cos(t) * rad * 1.5 * r.uniform(.8, 1.2), math.sin(t) * rad * r.uniform(.75, 1.15)) for t in [k * TAU / 11 for k in range(11)]]
        cv.fill(pts, mix(dark, (0, 0, 0), .55))
        cv.line(pts[1:6], light, 2.0, .8)
        c.restore()
    c.restore()
    if ink:
        for side in (1, -1):
            run = []
            for i in range(n):
                x, y = edge(i, side)
                run.append((x + r.uniform(-.8, .8), y + r.uniform(-.8, .8)))
                if len(run) > r.randint(8, 30) or i == n - 1:
                    cv.line(run, ink, max(1.0, min(3.4, avg * .035)) * r.uniform(.5, 1.3), .9)
                    run = run[-1:] if r.random() < .85 else []
    return sp

def twigs(cv, x, y, ang, ln, col, w=3.0, depth=4):
    r = cv.r
    pts = [(x, y)]
    for _ in range(3):
        ang += r.uniform(-.5, .5); x += math.cos(ang) * ln / 3; y += math.sin(ang) * ln / 3; pts.append((x, y))
    cv.line(pts, col, w)
    if depth > 0:
        for _ in range(2):
            twigs(cv, *pts[r.randint(1, 3)], ang + r.uniform(-1.3, 1.3), ln * .7, col, max(.8, w * .65), depth - 1)

def foliage(cv, x, y, rx, ry, cols, dabs=None, size=13.0, a=1.0):
    """A mass of leaves: dark underneath, then mid, then light where the sun lands."""
    r = cv.r
    dabs = dabs or int(rx * ry / (size * size) * 5.0)
    for layer, col in enumerate(cols):
        shift = layer / max(1, len(cols) - 1)
        for _ in range(int(dabs * (1.0 - shift * .55))):
            u, v = r.random() ** .5, r.random() * TAU
            px = x + math.cos(v) * u * rx * (1 - shift * .3) - shift * rx * .2
            py = y + math.sin(v) * u * ry * (1 - shift * .35) - shift * ry * .35
            ang = math.atan2(py - y, px - x) + r.uniform(-.8, .8)
            cv.stroke(px, py, ang, size * r.uniform(.8, 1.7), size * r.uniform(.22, .42), col, a, r.uniform(-2, 2))

def grass(cv, x0, x1, yf, cols, n_per=0.35, h=(8, 26)):
    r = cv.r
    for _ in range(int((x1 - x0) * n_per)):
        x = r.uniform(x0, x1); y = yf(x) + r.uniform(0, 5); ln = r.uniform(*h); ang = -math.pi / 2 + r.uniform(-.6, .6)
        cv.stroke(x + math.cos(ang) * ln / 2, y + math.sin(ang) * ln / 2, ang, ln, r.uniform(1.2, 2.6), r.choice(cols), 1.0, r.uniform(-3, 3))

def fern(cv, x, y, size, col, col2, lean=0.0):
    r = cv.r
    for k in range(-3, 4):
        a = -math.pi / 2 + k * .42 + lean + r.uniform(-.1, .1); ln = size * (1 - abs(k) * .1) * r.uniform(.8, 1.15)
        pts = []
        px, py = x, y
        for i in range(10):
            t = i / 9
            px += math.cos(a + t * t * k * .55) * ln / 10; py += math.sin(a + t * t * k * .55) * ln / 10 + t * t * 3.5
            pts.append((px, py))
        cv.line(pts, col, 2.2)
        for i in range(1, 9):
            t = i / 9; d = math.atan2(pts[i + 1][1] - pts[i - 1][1], pts[i + 1][0] - pts[i - 1][0])
            for side in (1, -1):
                la = d + side * 1.05; l2 = size * .16 * (1 - t * .7)
                cv.stroke(pts[i][0] + math.cos(la) * l2 / 2, pts[i][1] + math.sin(la) * l2 / 2, la, l2, l2 * .16, col2 if side < 0 else col, 1)

def mushroom(cv, x, y, h, rad, cap, under, stem, glow=None, lean=0.0, ink=None):
    """A tall woodland mushroom; (x, y) is the foot."""
    r = cv.r; c = cv.c
    tx, ty = x + lean, y - h
    if glow: cv.glow(tx, ty, rad * 2.4, glow, .34, .75)
    limb(cv, [(x, y), (x + lean * .2 + r.uniform(-8, 8), y - h * .45), (tx - lean * .1, ty + h * .2), (tx, ty)], [rad * .5, rad * .28, rad * .24, rad * .34], stem, mix(stem, under, .55), mix(stem, (1, .97, .85), .45), ink, .8, 0, .4, .6)
    def dome(dy=0, sx=1.0, sy=1.0):
        c.new_path(); c.move_to(tx - rad * sx, ty + dy)
        c.curve_to(tx - rad * sx * .98, ty - rad * .86 * sy + dy, tx + rad * sx * .98, ty - rad * .86 * sy + dy, tx + rad * sx, ty + dy)
        c.curve_to(tx + rad * sx * .6, ty + rad * .3 + dy, tx - rad * sx * .6, ty + rad * .3 + dy, tx - rad * sx, ty + dy)
        c.close_path()
    dome(); c.set_source_rgb(*cap); c.fill_preserve()
    c.save(); c.clip()
    cv.glow(tx - rad * .4, ty - rad * .45, rad * .95, mix(cap, (1, .96, .7), .75), .9)
    cv.glow(tx + rad * .7, ty, rad * .9, mix(cap, (.08, .02, .18), .7), .85)
    for _ in range(int(rad * 1.3)):
        a = r.uniform(math.pi, TAU); d = r.uniform(.2, 1)
        px, py = tx + math.cos(a) * rad * d, ty + math.sin(a) * rad * .62 * d
        cv.stroke(px, py, a, r.uniform(5, 14), r.uniform(.8, 2.2), r.choice([mix(cap, (1, .9, .6), .5), mix(cap, (.1, 0, .15), .45)]), .55)
    for _ in range(int(rad / 9) + 3):
        px, py = tx + r.uniform(-.8, .8) * rad, ty - r.uniform(.05, .55) * rad
        cv.stroke(px, py, r.uniform(-.4, .4), r.uniform(5, rad * .22 + 6), r.uniform(2, rad * .07 + 2), mix(cap, (1, .95, .78), .8), .9)
    c.restore()
    c.new_path(); c.save(); c.translate(tx, ty + rad * .05); c.scale(1, .17); c.arc(0, 0, rad * .93, 0, math.pi); c.restore(); c.set_source_rgb(*under); c.fill()
    for i in range(int(rad / 5)):
        t = (i + .5) / int(rad / 5) * 2 - 1
        cv.line([(tx + t * rad * .25, ty + rad * .05), (tx + t * rad * .9, ty + rad * .05 + math.sqrt(max(0, 1 - t * t)) * rad * .14)], mix(under, (1, .9, .7), .45), 1.4, .7)
    if ink:
        dome(); c.set_source_rgb(*ink); c.set_line_width(max(1.2, rad * .028)); c.stroke()

def rock(cv, x, y, rx, ry, base, dark, light, ink=None):
    r = cv.r
    pts = [(x + math.cos(a) * rx * r.uniform(.8, 1.1), y + math.sin(a) * ry * r.uniform(.8, 1.1)) for a in [i * TAU / 9 for i in range(9)]]
    cv.fill(pts, base)
    cv.c.save(); cv.path(pts); cv.c.clip()
    cv.fill([(x - rx, y + ry * .1), (x + rx, y - ry * .3), (x + rx * 1.3, y + ry * 1.3), (x - rx, y + ry * 1.3)], dark, .8)
    for _ in range(int(rx * ry / 40) + 3):
        cv.stroke(x + r.uniform(-rx, rx), y + r.uniform(-ry, ry * .2), r.uniform(-.4, .4), r.uniform(6, 16), r.uniform(1, 3), r.choice([light, dark]), .5)
    cv.c.restore()
    if ink: cv.line(pts + pts[:1], ink, 1.6, .8)

# ---- finishing

def noise(w, h, cell, seed):
    rs = np.random.RandomState(seed)
    small = rs.rand(max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)).astype(np.float32)
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0

def gouache(img, seed=3, amount=1.0):
    """Mottled pigment, warm/cool drift and paper tooth, keeping alpha."""
    a = np.asarray(img.convert('RGBA'), np.float32)
    h, w = a.shape[:2]
    m = (noise(w, h, 90, seed) - .5) * .20 + (noise(w, h, 22, seed + 1) - .5) * .14 + (noise(w, h, 3, seed + 2) - .5) * .10
    hue = (noise(w, h, 150, seed + 3) - .5)
    col = a[..., :3] * (1 + m[..., None] * amount)
    col[..., 0] += hue * 16 * amount; col[..., 2] -= hue * 18 * amount
    a[..., :3] = np.clip(col, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def haze(img, col, t):
    a = np.asarray(img, np.float32).copy()
    a[..., :3] = a[..., :3] * (1 - t) + np.array(col, np.float32) * 255 * t
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def erased(img, mask):
    """Where `mask` is 1 the colour is rubbed out, leaving a pencil drawing on paper."""
    a = np.asarray(img, np.float32) / 255.0
    lum = a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11
    soft = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    gy, gx = np.gradient(soft)
    ln = np.clip((np.hypot(gx, gy) - .018) * 14, 0, 1)
    h, w = lum.shape
    yy, xx = np.mgrid[0:h, 0:w]
    hatch = (((xx + yy * 1.3 + noise(w, h, 17, 9) * 11) % 9) > 6.4) * (lum < .34)
    paper = np.array([.90, .87, .80]) - (noise(w, h, 3, 11)[..., None] * .06) - ((1 - lum)[..., None] * .2)
    ink = np.array([.24, .22, .27])
    k = np.clip(ln * .95 + hatch * .4, 0, 1)[..., None]
    pencil = paper * (1 - k) + ink * k
    m = mask[..., None]
    out = a.copy()
    out[..., :3] = a[..., :3] * (1 - m) + pencil * m
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8), 'RGBA')

def blob_mask(w, h, spots, seed=4, edge=.18):
    """Ragged-edged ellipses [(x, y, rx, ry)] as a 0..1 mask."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    jag = (noise(w, h, 46, seed) - .5) * .5 + (noise(w, h, 11, seed + 1) - .5) * .18
    m = np.zeros((h, w), np.float32)
    for x, y, rx, ry in spots:
        d = np.hypot((xx - x) / rx, (yy - y) / ry) + jag
        m = np.maximum(m, np.clip((1 - d) / edge, 0, 1))
    return m


def earth(cv, top, depth, seed=0, mossy=True, tone=None):
    """Ground under a walkable line: a root-bound bank with a moss lip and grasses."""
    r = cv.r
    soil, deep, warm = rgb('3a2c34'), rgb('141522'), rgb('8a5a3c')
    if tone: soil, deep, warm = tone
    xs, ys = [p[0] for p in top], [p[1] for p in top]
    yf = lambda x: float(np.interp(x, xs, ys))
    x0, x1 = xs[0], xs[-1]
    line = [(x0 + i * 16, yf(x0 + i * 16)) for i in range(int((x1 - x0) / 16) + 1)] + [top[-1]]
    under = [(x1 + 6, ys[-1] + 40), (x1 - 8 + r.uniform(-8, 8), ys[-1] + depth * .5), (x1 - 20, ys[-1] + depth)]
    back = [(x0 + 20, ys[0] + depth), (x0 + 8 + r.uniform(-8, 8), ys[0] + depth * .5), (x0 - 6, ys[0] + 40)]
    shape = line + under + back
    cv.fill(shape, soil)
    cv.c.save(); cv.path(shape); cv.c.clip()
    g = cairo.LinearGradient(0, min(ys), 0, min(ys) + depth * .8)
    g.add_color_stop_rgba(0, *warm, .75); g.add_color_stop_rgba(.3, *soil, .2); g.add_color_stop_rgba(1, *deep, 1)
    cv.c.set_source(g); cv.c.paint()
    for _ in range(int((x1 - x0) * depth / 850)):
        x = r.uniform(x0, x1); d = r.random() ** 1.6; y = yf(x) + 12 + d * depth
        cv.stroke(x, y, r.uniform(-.35, .35), r.uniform(14, 46), r.uniform(1.5, 6), r.choice([warm, soil, deep, mix(warm, (.3, .5, .4), .4)]), r.uniform(.2, .6) * (1 - d * .6))
    for _ in range(int((x1 - x0) / 75)):
        x = r.uniform(x0, x1); y = yf(x) + r.uniform(30, depth * .55)
        rock(cv, x, y, r.uniform(12, 34), r.uniform(8, 20), mix(rgb('5a5a66'), deep, .3), deep, mix(rgb('a89878'), deep, .3), INKC)
    for _ in range(int((x1 - x0) / 130) + 1):
        x = r.uniform(x0, x1); y = yf(x) + 8
        ctrl = [(x, y)]
        for k in range(1, 4):
            ctrl.append((ctrl[-1][0] + r.uniform(-70, 70), y + k * r.uniform(30, 60)))
        limb(cv, ctrl, [r.uniform(14, 30), 10, 3], rgb('5a3c34'), rgb('22162a'), rgb('b07a48'), INKC, .5, 0, .6)
    cv.c.restore()
    if mossy:
        lip = [(x, y - 3 + math.sin(x * .09) * 2) for x, y in line]
        under = [(x, y + 12 + math.sin(x * .043) * 5 + math.sin(x * .17) * 3 + r.uniform(0, 4)) for x, y in line]
        cv.fill(lip + under[::-1], rgb('3f7a3c'))
        cv.line(under, rgb('163026'), 3, .9)
        for x, y in line:
            for _ in range(2):
                cv.stroke(x + r.uniform(-9, 9), y + r.uniform(-1, 9), r.uniform(-.5, .5), r.uniform(6, 14), r.uniform(1.5, 3.5), r.choice([rgb('6aa344'), rgb('a9bd4c'), rgb('2d6238')]), .95)
        cv.line(lip, rgb('d8cf6a'), 2.4, .9)
        grass(cv, x0, x1, yf, [rgb('2f6a48'), rgb('5f9a4c'), rgb('a8b650')], .28, (6, 16))
        x = x0 + r.uniform(20, 80)
        while x < x1 - 20:
            cv.line([(x, yf(x) + 8), (x + r.uniform(-6, 6), yf(x) + r.uniform(30, 72))], rgb('2d5a38'), 2, .9)
            x += r.uniform(50, 160)
    else:
        cv.line(line, INKC, 3)

def branch(cv, pts, thick, moss=True, tone=None):
    """A walkable bough: its top edge follows `pts` exactly."""
    r = cv.r
    base, dark, light = tone or (rgb('7a5140'), rgb('2e1c32'), rgb('eaa85a'))
    ctrl = [(x, y + thick * .5) for x, y in pts]
    if len(ctrl) == 2:
        ctrl.insert(1, ((ctrl[0][0] + ctrl[1][0]) / 2, (ctrl[0][1] + ctrl[1][1]) / 2))
    a, b = ctrl[0], ctrl[-1]
    ctrl = [(a[0] - 10, a[1] + 2)] + ctrl[1:-1] + [(b[0] + 10, b[1] + 2)]
    limb(cv, ctrl, [thick * 1.15, thick * 1.0, thick * .8], base, dark, light, INKC, 1.3, 1 if r.random() < .4 else 0, .45, .8)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    yf = lambda x: float(np.interp(x, xs, ys))
    if moss:
        cv.line([(x, yf(x) + 1) for x in range(int(xs[0]), int(xs[-1]) + 1, 12)], rgb('5c9444'), 7)
        cv.line([(x, yf(x) - 2) for x in range(int(xs[0]), int(xs[-1]) + 1, 12)], rgb('d2cc66'), 2)
        grass(cv, xs[0], xs[-1], lambda x: yf(x) - 1, [rgb('4d8a48'), rgb('b9c454')], .16, (4, 11))
        for _ in range(int((xs[-1] - xs[0]) / 90)):
            x = r.uniform(xs[0], xs[-1]); y = yf(x) + thick * .8
            cv.line([(x, y), (x + r.uniform(-8, 8), y + r.uniform(16, 54))], rgb('2d5a38'), 1.8, .9)

def planks(cv, pts, seed=0):
    """A rope bridge or deck of the small folk, following `pts`."""
    r = cv.r
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    yf = lambda x: float(np.interp(x, xs, ys))
    x = xs[0]
    while x < xs[-1] - 6:
        w = min(r.uniform(18, 28), xs[-1] - x)
        y0, y1 = yf(x), yf(x + w)
        q = [(x + 1, y0 - 1), (x + w - 1, y1 - 1), (x + w - 2, y1 + 11), (x + 2, y0 + 11)]
        col = r.choice([rgb('a4743e'), rgb('8c5f36'), rgb('b88a4c')])
        cv.fill(q, col); cv.line(q + q[:1], INKC, 1.8)
        cv.line([(x + 4, y0 + 2), (x + w - 4, y1 + 2)], rgb('e2b76c'), 1.6, .8)
        x += w + 1
    cv.line([(x, yf(x) + 14) for x in range(int(xs[0]), int(xs[-1]) + 1, 14)], rgb('caa15e'), 3.2)
    for x in (xs[0] + 3, xs[-1] - 3):
        cv.line([(x, yf(x) - 46), (x, yf(x) + 26)], INKC, 9); cv.line([(x, yf(x) - 45), (x, yf(x) + 25)], rgb('7a5230'), 6)
    n = int((xs[-1] - xs[0]) / 60)
    cv.line([(x, yf(x) - 40 + math.sin((x - xs[0]) / (xs[-1] - xs[0]) * math.pi) * 14) for x in range(int(xs[0]), int(xs[-1]) + 1, 14)], rgb('caa15e'), 2.4, .9)
    for i in range(1, n):
        x = xs[0] + i * (xs[-1] - xs[0]) / n
        cv.line([(x, yf(x) - 40 + math.sin(i / n * math.pi) * 14), (x, yf(x))], rgb('a8844c'), 1.6, .8)

INKC = rgb('16101c')
