"""World 4: a child's crayon drawing."""
from common import *
import crayon as S
from crayon import Crayon
R = S.R
_T = {}
INK_ = '#2a2230'

def tooth(w, h):
    if (w, h) not in _T:
        t = noise(w, h, 3, 31, True) * 1.7 + noise(w, h, 2, 32, True)
        _T[w, h] = np.clip(.86 + t * 1.1, 0, 1)
    return _T[w, h]

class K(Crayon):
    def __init__(s, w, h, paper=None):
        s.w, s.h = w, h
        s.img = Image.new('RGBA', (w, h), paper or (0, 0, 0, 0))
        s.ox = s.oy = 0
    def put(s, fn):
        sf, c = canvas(s.w, s.h); c.translate(s.ox, s.oy); fn(c)
        a = np.array(to_image(sf), np.float32); a[..., 3] *= tooth(s.w, s.h)
        s.img.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA'))
    def under(s, pts, col='#ffffff'):
        """Paper-white backing so sprites stay readable over the background."""
        def fn(c):
            path(c, pts); c.set_source_rgba(*rgb(col)); c.fill()
        sf, c = canvas(s.w, s.h); c.translate(s.ox, s.oy); fn(c); s.img.alpha_composite(to_image(sf))
    def solid(s, pts, col, ang=.6, w=6, outline=INK_):
        s.under(pts, mix(col, '#ffffff', .55)); s.shape(pts, col, ang, outline, w)

def hero(name, f):
    p = pose(name, f); R.seed(hash((name, f)) & 9999 if False else len(name) * 17 + f)
    k = K(HW_, HH_); k.ox, k.oy = AX, AY
    B = lambda x, y: body_point(p, x, y)
    bp = lambda pts: [B(*q) for q in pts]
    if p['glide']:  # paper plane
        k.solid([(-150, -268), (140, -316), (30, -262), (-10, -228), (-20, -266)], '#ffffff', .4, 6, '#3a8fe0')
    for i, hip in enumerate([(-10, -62), (14, -62)]):
        fx, fy = p['feet'][i]
        k.line([(hip[0], hip[1] + p['bob']), (fx, fy - 8)], w=13)
        k.solid(circ(fx, fy - 4, 27, 14, 9), '#a8342a', .3)
    k.solid(bp(tail_pts(p)), '#ee4a3c', .9)
    h0, h1 = p['hands']
    k.line([B(-26, -104), h0], w=10); k.solid(circ(h0[0], h0[1], 14, 14, 8), '#ffd9a0', 0, 4)
    k.solid(bp([(-26, -124), (30, -124), (60, -52), (-54, -50)]), '#3a8fe0', -.9)
    k.shape(bp([(-22, -90), (6, -90), (4, -62), (-24, -62)]), '#f79a2a', .2, w=4)
    k.solid(bp([(-58, -176), (-36, -218), (0, -232), (22, -260), (52, -244), (30, -232), (64, -204), (74, -154), (44, -116), (-20, -112), (-56, -138)]), '#5a4486', .5)
    k.solid(bp(circ(18, -162, 48, 44)), '#ffe6bc', 1.3, 5)
    for ex in (2, 40):
        x, y = B(ex, -170)
        if p['eyes'] == 'open':
            k.under(circ(x, y, 10, 14, 9), INK_); k.shape(circ(x + 3, y - 5, 3, 4, 6), '#ffffff', 0, '#ffffff', 3, gap=3)
        elif p['eyes'] == 'blink':
            k.line([(x - 10, y), (x, y + 6), (x + 10, y)], w=6)
        else:
            k.line([(x - 10, y - 10), (x + 10, y + 10)], w=6); k.line([(x + 10, y - 10), (x - 10, y + 10)], w=6)
    if p['mouth'] == 'o':
        k.solid(bp(circ(26, -134, 12, 14, 9)), '#c02a3a', 0, 4)
    else:
        k.line(bp([(-2, -140), (20, -126), (46, -142)]), '#c02a3a', 6)
    for ex in (-18, 56):
        k.fill(bp(circ(ex, -146, 11, 8)), '#ff8a90', .7, 5, 5)
    k.line([B(30, -108), h1], w=10); k.solid(circ(h1[0], h1[1], 14, 14, 8), '#ffd9a0', 0, 4)
    return k.img

def walker(f):
    R.seed(40 + f); k = K(280, 240); k.ox, k.oy = 140, 228
    q = [0, 14, 0, -14][f]; b = abs(q) * .5
    for d in (-1, 1):
        k.line([(d * 34, -50), (d * 40 + q * d, -8)], w=14)
    k.solid(circ(0, -96 - b, 88, 74 + b, 11), '#8a56c8', .4, 9)
    for ex, rr in ((-30, 30), (34, 22)):
        k.under(circ(ex, -116 - b, rr, rr, 9), '#ffffff'); k.line(circ(ex, -116 - b, rr, rr, 9), w=7, closed=True); k.under(circ(ex + 6, -112 - b, 9, 9, 7), INK_)
    k.line([(-44, -62 - b), (-24, -48 - b), (-6, -64 - b), (14, -48 - b), (36, -62 - b)], w=8, smooth=False)
    for d in (-1, 1):
        k.solid([(d * 46, -158 - b), (d * 74, -206 - b), (d * 72, -144 - b)], '#ffd93a', 0, 6)
    return k.img

def flyer(f):  # flying sheep-cloud
    R.seed(60 + f); k = K(320, 220); k.ox, k.oy = 160, 110
    wy = [-44, -10, 34, -10][f]
    for d in (-1, 1):
        k.solid([(d * 50, -10), (d * 146, -34 + wy), (d * 120, 4 + wy), (d * 132, 28 + wy * .6), (d * 60, 26)], '#ffd93a', 1.0, 6, '#f0901e')
    for dx, dy, r in ((-44, 8, 40), (0, -20, 54), (46, 4, 42), (4, 24, 48)):
        k.solid(circ(dx, dy, r, r * .9, 9), '#e8e0ff', dx, 6, '#6a58a8')
    k.solid(circ(44, 12, 38, 42, 9), '#5a4a66', 1.2)
    for ex in (30, 58):
        k.under(circ(ex, 2, 11, 13, 8), '#ffffff'); k.under(circ(ex + 3, 5, 5, 6, 7), INK_)
    return k.img

def block(w, h, ceiling, seed):
    h = min(h, 760); R.seed(seed); k = K(w + 32, h + 32); k.ox = k.oy = 16
    rect = [(0, 4), (w, 0), (w + 2, h), (-2, h)]
    def bg(c):
        c.rectangle(0, 4, w, h - 4); c.set_source_rgba(*rgb('#f4dcc0')); c.fill()
    sf, c = canvas(w + 32, h + 32); c.translate(16, 16); bg(c); k.img.alpha_composite(to_image(sf))
    k.fill(rect, '#c8864a', .8, 10, 9, False); k.line(rect, '#6a3c1e', 7, True, False)
    ty = h - 30 if ceiling else -4
    cap = [(-4, ty), (w / 2, ty - 6), (w + 4, ty), (w + 2, ty + 32), (w / 2, ty + 38), (-2, ty + 32)]
    k.solid(cap, '#5cbe4c' if not ceiling else '#f07ab0', -1.1, 6, '#2e7a30' if not ceiling else '#a83a70')
    r = random.Random(seed)
    for _ in range(int(w * min(h, 300) / 6000)):
        x, y = r.uniform(16, max(17, w - 16)), r.uniform(48, max(49, min(h, 320)))
        k.line(circ(x, y, r.uniform(6, 12), r.uniform(4, 8), 7), '#8a5a30', 4, True)
    return k.img

def hazard(w, down):
    R.seed(w); k = K(w + 16, 44); k.ox = k.oy = 8
    n = max(2, w // 22); pts = [(0, 30)]
    for i in range(n):
        pts += [((i + .5) * w / n, -4), ((i + 1) * w / n, 30)]
    k.under(pts, '#ffb0a0'); k.fill(pts, '#ee4a3c', 1.2, 5, 6, False); k.line(pts, '#9a1a2a', 4, True, False)
    return k.img.transpose(Image.FLIP_TOP_BOTTOM) if down else k.img

def mover(w):
    R.seed(w + 1); k = K(w + 40, 90); k.ox, k.oy = 20, 8
    pts = [(0, 2), (w, -2), (w + 10, 22), (w * .72, 40), (w * .5, 30), (w * .28, 42), (-10, 24)]
    k.solid(pts, '#8fd0f4', .3, 6, '#3a6ac0')
    for ex in (w * .42, w * .58):
        k.under(circ(ex, 16, 4, 5, 7), INK_)
    return k.img

def bouncer(f):
    R.seed(80); k = K(130, 80); q = f * 14
    k.line([(36, 78), (92, 62), (40, 50 + q), (90, 36 + q)], '#54b848', 9, False, False)
    k.solid(circ(65, 26 + q, 58, 18, 12), '#ff8ab0', .2, 6, '#a83a70')
    k.fill(circ(65, 26 + q, 22, 8, 9), '#ffd93a', .9, 5, 6)
    return k.img

def door():
    R.seed(90); k = K(130, 170)
    k.solid([(12, 168), (12, 62), (65, 6), (118, 62), (118, 168)], '#e8503c', -.7)
    k.solid([(34, 168), (34, 74), (96, 74), (96, 168)], '#ffd93a', .9)
    k.under(circ(82, 120, 6, 6, 7), INK_)
    return k.img

def post(lit):
    R.seed(95 + lit); k = K(100, 150)
    k.line([(50, 70), (52, 146)], '#2e7a30', 12)
    for i in range(6):
        a = i / 6 * math.tau
        k.solid(circ(50 + math.cos(a) * 26, 48 + math.sin(a) * 26, 17, 17, 8), '#ee4a3c' if lit else '#b8b4bc', i)
    k.solid(circ(50, 48, 18, 18, 9), '#ffd93a' if lit else '#e0dce4', 0, 4)
    if lit:
        for ex in (43, 57):
            k.under(circ(ex, 44, 3, 4, 6), INK_)
        k.line([(41, 53), (50, 59), (59, 53)], w=3)
    return k.img

def drop(f):
    R.seed(100 + f); k = K(64, 64)
    w = [1, .75, .4, .75][f % 4]
    k.solid([(32 + (x - 32) * w, y) for x, y in star(32, 33, 28, 13)], '#ffd93a', .7 + f, 4, '#f0901e')
    return k.img

def page():
    R.seed(110); k = K(100, 110)
    k.solid([(18, 14), (84, 12), (82, 98), (20, 100)], '#fffdf4', .2, 5, '#3a6ac0')
    for i, col in enumerate(['#ee4a3c', '#ffd93a', '#54b848', '#3a8fe0']):
        rr = 30 - i * 7
        k.line([(51 + math.cos(math.pi + j / 8 * math.pi) * rr, 66 + math.sin(math.pi + j / 8 * math.pi) * rr) for j in range(9)], col, 7, times=1)
    return k.img

def heart(full):
    R.seed(120); k = K(64, 76)
    pts = [(32, 68), (8, 44), (6, 24), (20, 14), (32, 28), (44, 14), (58, 24), (56, 44)]
    if full:
        k.solid(pts, '#ee4a3c', .7, 5, '#9a1a2a')
    else:
        k.under(pts); k.line(pts, '#8a8494', 5, True)
    return k.img

def backgrounds(out):
    R.seed(7)
    k = K(W, H, (252, 249, 238, 255))
    k.fill([(0, 0), (W, 0), (W, 150), (0, 180)], '#8fd0f4', .12, 11, 9, False)
    k.solid([(0, 0), (190, 0), (178, 90), (110, 160), (0, 186)], '#ffd23a', 1.0, 6, '#f0901e')
    for i in range(6):
        a = i / 5 * math.pi / 2; k.line([(math.cos(a) * 205, math.sin(a) * 205), (math.cos(a) * (290 if i % 2 else 260), math.sin(a) * (290 if i % 2 else 260))], '#f0901e', 9)
    k.line([(48, 70), (62, 56), (76, 70)], w=6); k.line([(104, 60), (120, 46), (134, 62)], w=6); k.line([(58, 102), (98, 128), (138, 96)], w=6)
    k.img.convert('RGB').save(f'{out}/sky.webp', quality=88)
    def cloud(k, x, y, r):
        k.shape([(x - r * 1.5, y + 20), (x - r, y - 20), (x - r * .4, y - r * .7), (x + r * .4, y - r * .5), (x + r, y - r * .3), (x + r * 1.5, y + 22), (x, y + 34)], '#ffffff', .3, '#4a90d8')
    k = K(LW, H)
    for x, y, r in ((470, 130, 76), (900, 210, 60), (1500, 110, 66), (2200, 190, 80)):
        cloud(k, x, y, r)
    for x0 in (700, 1980):
        for i, col in enumerate(['#ee4a3c', '#f79a2a', '#ffd93a', '#54b848', '#3a8fe0', '#8a56c8']):
            rr = 330 - i * 20
            k.line([(x0 + math.cos(math.pi + j / 14 * math.pi) * rr, 580 + math.sin(math.pi + j / 14 * math.pi) * rr) for j in range(15)], col, 19, times=1)
    for sx, sy in ((300, 250), (1150, 110), (1420, 320), (2460, 260)):
        k.shape(star(sx, sy, 30, 13), '#ffd93a', .7, '#f0901e', 4, False, 6)
    k.img.save(f'{out}/far.webp', quality=86)
    k = K(LW, H)
    hill = [(0, 500), (220, 390), (460, 480), (700, 380), (960, 490), (1200, 420), (1460, 500), (1700, 390), (1960, 480), (2220, 400), (LW, 500), (LW, 740), (0, 740)]
    k.fill(hill, '#a6dd6a', -.5, 8, 9); k.line(hill[:-2], '#4a9a3a', 6)
    def house(x, y, flip=False):
        f = -1 if flip else 1
        k.solid([(x - 62, y), (x + 62, y), (x + 62, y + 96 * f), (x - 62, y + 96 * f)], '#f6a8c0', .9)
        k.solid([(x - 86, y), (x + 86, y), (x, y - 78 * f)], '#e8503c', -.7)
        k.solid([(x - 36, y + 24 * f), (x, y + 24 * f), (x, y + 58 * f), (x - 36, y + 58 * f)], '#8fd0f4', 1.4, 4)
    house(1330, 420); house(360, 100, True); house(2140, 90, True)
    for x in (120, 820, 1860, 2400):
        k.line([(x, 560), (x + 4, 400)], '#8a5a30', 22); k.solid(circ(x, 360, 80, 74, 11), '#54b848', x, 7, '#2e7a30')
        for dx, dy in ((-30, -10), (34, 14), (0, -40)):
            k.solid(circ(x + dx, 360 + dy, 12, 12, 8), '#ee4a3c', 0, 3)
    a = np.array(k.img, np.float32); a[..., 3] *= .8
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(f'{out}/mid.webp', quality=86)
    k = K(LW, H); r = random.Random(8)
    for i in range(44):
        x = 30 + i * (LW - 60) / 44 + r.uniform(-12, 12); col = r.choice(['#ee4a3c', '#ffd93a', '#b060d0', '#ff8ab0'])
        if i % 3 == 0:
            k.line([(x, 724), (x + 3, 690)], '#2e7a30', 5)
            for j in range(5):
                k.solid(circ(x + 3 + math.cos(j * 1.256) * 11, 682 + math.sin(j * 1.256) * 11, 9, 9, 7), col, j, 3, col)
        else:
            for dx in (-10, 0, 10):
                k.line([(x + dx, 724), (x + dx * 2, r.uniform(684, 704))], '#2e7a30', 6)
    k.img.save(f'{out}/near.webp', quality=86)
