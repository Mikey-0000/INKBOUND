from common import *
R = random.Random(21)
tooth = None
def layer(fn):
    s, c = canvas(W, H); fn(c); return to_image(s)
class Crayon:
    def __init__(s):
        s.img = Image.new('RGBA', (W, H), (252, 249, 238, 255))
        t = noise(W, H, 3, 31) * 1.7 + noise(W, H, 2, 32)
        s.tooth = np.clip(.83 + t * 1.15, 0, 1)
    def put(s, fn):
        a = np.array(layer(fn), np.float32); a[..., 3] *= s.tooth
        s.img.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA'))
    def fill(s, pts, col, ang=.6, gap=7, w=8, smooth=True):
        def fn(c):
            (path(c, pts) if smooth else (c.move_to(*pts[0]), [c.line_to(*p) for p in pts[1:]], c.close_path())); c.clip()
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            r = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 30
            c.translate(cx, cy); c.rotate(ang + R.uniform(-.08, .08))
            y = -r; flip = 1
            c.move_to(-r, y)
            while y < r:
                c.curve_to(-r * .3 * flip, y + R.uniform(-5, 5), r * .3 * flip, y + R.uniform(-5, 5), r * flip + R.uniform(-14, 14), y + gap / 2)
                flip = -flip; y += gap
            c.set_source_rgba(*rgb(col, .93)); c.set_line_width(w); c.stroke()
        s.put(fn)
    def line(s, pts, col='#2a2230', w=6, closed=False, smooth=True, times=2):
        def fn(c):
            for k in range(times):
                q = [(x + R.uniform(-2.5, 2.5), y + R.uniform(-2.5, 2.5)) for x, y in pts]
                if smooth: path(c, q, closed)
                else:
                    c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]
                    if closed: c.close_path()
                c.set_source_rgba(*rgb(col, .95)); c.set_line_width(w * (1 if k == 0 else .5)); c.stroke()
        s.put(fn)
    def shape(s, pts, col, ang=.6, outline='#2a2230', w=6, smooth=True, gap=7):
        s.fill(pts, col, ang, gap, 8.5, smooth); s.line(pts, outline, w, True, smooth)
def circ(x, y, rx, ry, n=12): return [(x + math.cos(i / n * math.tau) * rx, y + math.sin(i / n * math.tau) * ry) for i in range(n)]
def render():
    k = Crayon()
    k.fill([(0, 0), (W, 0), (W, 150), (0, 180)], '#8fd0f4', .12, 11, 9, False)
    # sun in the corner, as is the law
    k.shape([(0, 0), (190, 0), (178, 90), (110, 160), (0, 186)], '#ffd23a', 1.0, '#f0901e')
    for i in range(6):
        a = i / 5 * math.pi / 2; k.line([(math.cos(a) * 205, math.sin(a) * 205), (math.cos(a) * (290 if i % 2 else 260), math.sin(a) * (290 if i % 2 else 260))], '#f0901e', 9)
    k.line([(48, 70), (62, 56), (76, 70)], w=6); k.line([(104, 60), (120, 46), (134, 62)], w=6); k.line([(58, 102), (98, 128), (138, 96)], w=6)
    for x, y, r in ((470, 110, 76), (900, 190, 60)):
        k.shape([(x - r * 1.5, y + 20), (x - r, y - 20), (x - r * .4, y - r * .7), (x + r * .4, y - r * .5), (x + r, y - r * .3), (x + r * 1.5, y + 22), (x, y + 34)], '#ffffff', .3, '#4a90d8')
    for i, col in enumerate(['#ee4a3c', '#f79a2a', '#ffd93a', '#54b848', '#3a8fe0', '#8a56c8']):
        rr = 330 - i * 20
        k.line([(960 + math.cos(math.pi + j / 14 * math.pi) * rr, 560 + math.sin(math.pi + j / 14 * math.pi) * rr) for j in range(15)], col, 19, times=1)
    k.shape([(-20, 500), (220, 380), (460, 470), (700, 370), (960, 480), (1140, 420), (1300, 470), (1300, 640), (-20, 640)], '#a6dd6a', -.5, '#4a9a3a')
    # upside-down house hanging from the sky, smoke falling the wrong way
    k.shape([(660, 0), (810, 0), (810, 116), (660, 116)], '#f6a8c0', .9, smooth=False)
    k.shape([(636, 116), (836, 116), (736, 200)], '#e8503c', -.7, smooth=False)
    k.shape([(684, 56), (722, 56), (722, 90), (684, 90)], '#8fd0f4', 1.4, smooth=False); k.line([(703, 56), (703, 90)], w=4); k.line([(684, 73), (722, 73)], w=4)
    k.shape([(752, 0), (790, 0), (790, 78), (752, 78)], '#a8703c', .2, smooth=False)
    k.line([(780, 176), (796, 198), (778, 214), (800, 232), (786, 256)], '#8a8a98', 6)
    for x0, x1, y in ((-30, 540, 590), (720, 1310, 560)):
        k.shape([(x0, y), (x1, y - 8), (x1 + 4, 750), (x0, 750)], '#c8864a', .8, '#6a3c1e', 7, False, 10)
        k.shape([(x0, y - 4), (x1, y - 14), (x1 + 2, y + 30), (x0, y + 36)], '#5cbe4c', -1.1, '#2e7a30', 6, False, 6)
        x = x0 + 40
        while x < x1 - 30:
            col = R.choice(['#ee4a3c', '#ffd93a', '#b060d0', '#ff8ab0'])
            k.line([(x, y - 8), (x + 3, y - 44)], '#2e7a30', 5)
            for i in range(5): k.shape(circ(x + 3 + math.cos(i * 1.256) * 11, y - 50 + math.sin(i * 1.256) * 11, 9, 9, 7), col, i, col, 3, gap=5)
            k.shape(circ(x + 3, y - 50, 7, 7, 7), '#ffd93a', 0, w=3, gap=4); x += R.uniform(120, 200)
    # a cloud-sheep and a button-eyed monster under the bridge of dreams
    for dx, dy, r in ((-44, 6, 36), (0, -14, 48), (44, 4, 38), (6, 20, 44)): k.shape(circ(960 + dx, 470 + dy, r, r * .9, 9), '#f0ecff', dx, '#6a58a8', 5)
    k.shape(circ(915, 468, 34, 38, 9), '#5a4a66', 1.2)
    for ex in (902, 927): k.shape(circ(ex, 458, 10, 12, 8), '#ffffff', 0, w=3, gap=4); k.shape(circ(ex + 2, 461, 4, 5, 7), '#2a2230', 0, w=3, gap=3)
    for lx in (935, 990): k.line([(lx, 520), (lx + 3, 546)], w=8)
    k.shape(circ(640, 726, 90, 80, 11), '#8a56c8', .4)
    for ex, r in ((610, 22), (668, 17)): k.shape(circ(ex, 682, r, r, 9), '#ffffff', 0, w=5, gap=5); k.shape(circ(ex + 3, 684, 7, 7, 7), '#2a2230', 0, w=3, gap=3)
    # the courier, drawn with great care by a six-year-old
    x, y = 340, 582
    k.line([(x - 10, y - 66), (x - 44, y - 16)], w=12); k.line([(x + 14, y - 66), (x + 40, y - 14)], w=12)
    for fx in (-52, 50): k.shape(circ(x + fx, y - 10, 27, 14, 9), '#a8342a', .3)
    k.shape([(x - 10, y - 124), (x - 90, y - 150), (x - 180, y - 112), (x - 152, y - 90), (x - 90, y - 112), (x - 20, y - 96)], '#ee4a3c', .9)
    k.shape([(x - 26, y - 124), (x + 30, y - 124), (x + 62, y - 56), (x - 56, y - 54)], '#3a8fe0', -.9, smooth=False)
    k.shape([(x - 22, y - 92), (x + 6, y - 92), (x + 4, y - 66), (x - 24, y - 66)], '#f79a2a', .2, smooth=False, w=4)
    k.shape([(x - 58, y - 176), (x - 36, y - 218), (x, y - 232), (x + 22, y - 260), (x + 52, y - 244), (x + 30, y - 232), (x + 64, y - 204), (x + 74, y - 154), (x + 44, y - 116), (x - 20, y - 112), (x - 56, y - 138)], '#4a3670', .5)
    k.shape(circ(x + 18, y - 162, 48, 44), '#ffe6bc', 1.3, w=5)
    for ex in (2, 40): k.shape(circ(x + ex, y - 170, 10, 14, 9), '#2a2230', 0, w=4, gap=4); k.shape(circ(x + ex + 3, y - 175, 3, 4, 6), '#ffffff', 0, '#ffffff', 3, gap=3)
    k.line([(x - 2, y - 138), (x + 20, y - 126), (x + 46, y - 140)], '#c02a3a', 6)
    for ex in (-18, 56): k.fill(circ(x + ex, y - 146, 11, 8), '#ff8a90', .7, 5, 5)
    k.line([(x - 30, y - 110), (x - 74, y - 80)], w=8); k.line([(x + 30, y - 110), (x + 92, y - 148)], w=8)
    k.shape(circ(x - 78, y - 76, 13, 13, 8), '#ffe6bc', 0, w=4, gap=5); k.shape(circ(x + 96, y - 152, 13, 13, 8), '#ffe6bc', 0, w=4, gap=5)
    for sx, sy in ((300, 250), (560, 300), (1150, 110), (1220, 300), (130, 330)):
        k.shape([(sx + math.cos(i * math.pi / 5 - math.pi / 2) * (30 if i % 2 == 0 else 13), sy + math.sin(i * math.pi / 5 - math.pi / 2) * (30 if i % 2 == 0 else 13)) for i in range(10)], '#ffd93a', .7, '#f0901e', 4, False, 6)
    return k.img.convert('RGB')
