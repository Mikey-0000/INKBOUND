"""World 5: cut-paper craft with real drop shadows."""
from common import *
import cutout as S
from cutout import torn, smooth, disc, gear, stripes, dots
R = S.R

class Paper:
    def __init__(s, w, h, bg=None, wrap=False):
        s.w, s.h, s.wrap, s.n = w, h, wrap, 0
        s.img = texture(Image.new('RGBA', (w, h), tuple(int(v * 255) for v in rgb(bg))), 14, 22, 2) if bg else Image.new('RGBA', (w, h))
        s.grain = (noise(1024, 1024, 2, 3, True) * 30 + noise(1024, 1024, 26, 4, True) * 16)
        s.off = [(0, 0)]

    def piece(s, fn, col, lift=7, deco=None, box=None):
        s.n += 1
        for dx in s.off:
            sf, c = canvas(s.w, s.h); c.translate(*dx); c.set_source_rgba(*rgb(col)); fn(c); c.fill()
            if deco:
                c.save(); fn(c); c.clip(); c.translate(-dx[0], -dx[1]); deco(c); c.restore()
            full = to_image(sf)
            bb = full.getbbox()
            if not bb:
                continue
            m = 34
            bb = (max(0, bb[0] - m), max(0, bb[1] - m), min(s.w, bb[2] + m), min(s.h, bb[3] + m))
            im = full.crop(bb)
            a = np.array(im, np.float32); hh, ww = a.shape[:2]
            a[..., :3] = np.clip(a[..., :3] + np.tile(s.grain, (hh // 1024 + 1, ww // 1024 + 1))[:hh, :ww, None], 0, 255)
            im = Image.fromarray(a.astype(np.uint8), 'RGBA'); al = im.split()[3]
            sh = Image.new('RGBA', im.size, (20, 8, 6, 0)); sh.putalpha(al.point(lambda v: int(v * .46)))
            sh = sh.filter(ImageFilter.GaussianBlur(2 + lift * .5))
            moved = Image.new('RGBA', im.size); moved.paste(sh, (int(lift * .7), lift))
            s.img.alpha_composite(moved, bb[:2])
            edge = ImageChops.subtract(al, ImageChops.offset(al, 2, 3))
            hl = Image.new('RGBA', im.size, (255, 248, 230, 0)); hl.putalpha(edge.point(lambda v: int(v * .55)))
            s.img.alpha_composite(im, bb[:2]); s.img.alpha_composite(hl, bb[:2])

    def brad(s, x, y, r=9):
        def deco(c):
            c.set_source_rgba(1, .95, .7, .9); c.arc(x - r * .3, y - r * .3, r * .35, 0, math.tau); c.fill()
            c.set_source_rgba(.4, .25, .05, .8); c.set_line_width(2); c.move_to(x - r * .5, y + r * .2); c.line_to(x + r * .5, y - r * .2); c.stroke()
        s.piece(disc(x, y, r), '#d8a43a', 3, deco)

def moved(fn, ox, oy):
    def g(c):
        c.save(); c.translate(ox, oy); fn(c); c.restore()
    return g

class Local(Paper):
    """Paper with an origin, for sprites."""
    def __init__(s, w, h, ox, oy):
        super().__init__(w, h); s.off = [(ox, oy)]
    def brad(s, x, y, r=9):
        ox, oy = s.off[0]
        def deco(c):
            c.set_source_rgba(1, .95, .7, .9); c.arc(x + ox - r * .3, y + oy - r * .3, r * .35, 0, math.tau); c.fill()
            c.set_source_rgba(.4, .25, .05, .8); c.set_line_width(2); c.move_to(x + ox - r * .5, y + oy + r * .2); c.line_to(x + ox + r * .5, y + oy - r * .2); c.stroke()
        s.piece(disc(x, y, r), '#d8a43a', 3, deco)

def limb(p, a, b, col, w, lift):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); nx, ny = -math.sin(ang) * w, math.cos(ang) * w
    p.piece(smooth([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] + math.cos(ang) * w, b[1] + math.sin(ang) * w), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny), (a[0] - math.cos(ang) * w, a[1] - math.sin(ang) * w)]), col, lift)

def hero(name, f):
    s = pose(name, f); p = Local(HW_, HH_, AX, AY)
    B = lambda x, y: body_point(s, x, y)
    bp = lambda pts: [B(*q) for q in pts]
    if s['glide']:
        limb(p, (-46, -214), (0, -292), '#f6e4c0', 3, 3); limb(p, (56, -214), (0, -292), '#f6e4c0', 3, 3)
        p.piece(torn([(-150, -266), (-96, -326), (0, -342), (96, -326), (150, -266), (76, -290), (0, -274), (-76, -290)], 2), '#f4cd62', 10, stripes('#d8432f', 34, 12))
    for i, hip in enumerate([(-8, -66), (14, -66)]):
        h = (hip[0], hip[1] + s['bob']); b = s['feet'][i]
        limb(p, h, (b[0], b[1] - 8), '#3a2a48', 10, 6)
        p.piece(smooth([(b[0] - 22, b[1]), (b[0], b[1] - 17), (b[0] + 32, b[1] - 10), (b[0] + 30, b[1] + 10), (b[0] - 16, b[1] + 10)]), '#8a3226', 8); p.brad(h[0], h[1], 7)
    p.piece(torn(bp(tail_pts(s)), 2.5), '#d8432f', 10, dots('#f4a080', 18, 3))
    h0, h1 = s['hands']
    limb(p, B(-24, -102), h0, '#2a5488', 10, 6); p.piece(disc(h0[0], h0[1], 16), '#fdf6e4', 7)
    p.piece(torn(bp([(-30, -124), (32, -124), (56, -52), (-50, -50)]), 2), '#3566a0', 9, stripes('#8ab4e0', 18, 4, -.5))
    p.piece(torn(bp([(-30, -90), (2, -90), (2, -62), (-30, -62)]), 1.5), '#c8964e', 5)
    p.piece(smooth(bp([(-56, -172), (-30, -218), (6, -232), (26, -262), (56, -246), (34, -232), (64, -206), (74, -160), (46, -118), (-6, -108), (-48, -130)])), '#3b2a54', 12)
    p.piece(smooth(bp([(-14, -178), (30, -196), (68, -172), (66, -134), (26, -116), (-12, -136)])), '#f6e4c0', 5)
    for ex in (10, 45):
        x, y = B(ex, -165)
        if s['eyes'] == 'open':
            p.piece(disc(x, y, 14), '#ffffff', 4); p.piece(disc(x + 4, y + 2, 8), '#1c1220', 2); p.piece(disc(x + 7, y - 2, 3), '#ffffff', 1)
        elif s['eyes'] == 'blink':
            limb(p, (x - 11, y), (x + 11, y), '#1c1220', 3, 2)
        else:
            limb(p, (x - 10, y - 10), (x + 10, y + 10), '#1c1220', 4, 2); limb(p, (x + 10, y - 10), (x - 10, y + 10), '#1c1220', 4, 2)
    if s['mouth'] == 'o':
        x, y = B(30, -134); p.piece(disc(x, y, 10), '#8a1e30', 3)
    else:
        p.piece(smooth(bp([(14, -143), (30, -139), (48, -145), (32, -126)])), '#8a1e30', 3)
    for ex in (-2, 60):
        x, y = B(ex, -144); p.piece(disc(x, y, 8), '#ee8a7a', 2)
    p.piece(torn(bp([(-36, -122), (2, -108), (40, -122), (34, -100), (-2, -90), (-32, -104)]), 2), '#d8432f', 7)
    sh = B(24, -100)
    limb(p, sh, h1, '#3566a0', 11, 10); p.piece(disc(h1[0], h1[1], 17), '#fdf6e4', 9); p.brad(sh[0], sh[1], 8)
    return p.img

def walker(f):  # wind-up mouse
    p = Local(280, 240, 140, 200); q = [0, 1, 0, 1][f]; y = -q * 5
    p.piece(smooth([(-112, -10 + y), (-76, -92 + y), (10, -104 + y), (92, -46 + y), (74, -2 + y), (-48, 6 + y)]), '#9aa6b0', 10, dots('#ffffff', 18, 2.5))
    p.piece(disc(-34, -100 + y, 36), '#9aa6b0', 5); p.piece(disc(-34, -100 + y, 20), '#e89a94', 3)
    spin = [.0, .4, .8, 1.2][f]
    limb(p, (30, -96 + y), (44, -138 + y), '#8a5a2a', 6, 5)
    for d in (-1, 1):
        p.piece(disc(44 + d * 28 * math.cos(spin), -146 + y + d * 12 * math.sin(spin), 24), '#e8a83c', 7)
    p.piece(disc(-68, -50 + y, 20), '#fdf6e4', 4); p.piece(disc(-74, -48 + y, 10), '#241818', 2)
    limb(p, (-86, -84 + y), (-48, -68 + y), '#241818', 5, 3)
    p.piece(disc(-112, -14 + y, 12), '#e05a5a', 4)
    for dx in (-50, 44):
        p.piece(gear(dx, 10, 24, 8, False), '#3a2320', 8); p.brad(dx, 10, 8)
    return p.img

def flyer(f):  # folded paper bird
    p = Local(320, 220, 160, 110); wy = [-60, -16, 40, -16][f]
    p.piece(torn([(-10, 0), (60, wy - 16), (50, 4)], 1), '#8a3a50', 5)
    p.piece(torn([(-96, 16), (-20, -22), (52, -6), (96, -40), (78, 14), (20, 40), (-46, 34)], 1.5), '#e05a5a', 10, stripes('#ffffff', 22, 3, .7))
    p.piece(torn([(92, -40), (128, -24), (84, -14)], 1), '#e8a83c', 8)
    p.piece(torn([(-34, 6), (-6, wy), (34, 8)], 1), '#f4cd62', 14)
    p.piece(disc(60, -10, 15), '#fdf6e4', 4); p.piece(disc(64, -8, 7), '#241818', 2); limb(p, (44, -30), (76, -20), '#241818', 4, 3)
    p.brad(8, 12, 10)
    return p.img

def block(w, h, ceiling, seed):
    h = min(h, 760); p = Local(w + 32, h + 32, 16, 16); R.seed(seed)
    p.piece(torn([(0, 4), (w, 2), (w - 2, h), (2, h)], 3, 14), '#b98a56', 8, stripes('#7a542c', 17, 6))
    y = h - 30 if ceiling else -2
    p.piece(torn([(-6, y), (w + 6, y - 4), (w + 4, y + 28), (-4, y + 32)], 2.5, 7), '#e8c48a', 6)
    for bx in range(min(40, w // 2), w - 20, 130):
        p.brad(bx, y + 14, 8)
    return p.img

def hazard(w, down):
    p = Local(w + 16, 44, 8, 8); n = max(2, w // 24); pts = [(0, 30)]
    for i in range(n):
        pts += [((i + .6) * w / n, -4 if i % 2 else 4), ((i + 1) * w / n, 28)]
    pts.append((w, 34)); pts.append((0, 34))
    p.piece(torn(pts, .6), '#e8e4dc', 4, stripes('#a8b0b8', 9, 3, .9))
    return p.img.transpose(Image.FLIP_TOP_BOTTOM) if down else p.img

def mover(w):
    p = Local(w + 40, 90, 20, 8)
    p.piece(gear(w / 2, 46, 30, 10), '#4f8c80', 6); p.brad(w / 2, 46, 8)
    p.piece(torn([(0, 0), (w, -2), (w - 4, 24), (4, 26)], 1.5), '#e8a83c', 9, stripes('#c87a2a', 20, 6, .6))
    p.brad(14, 12, 7); p.brad(w - 14, 12, 7)
    return p.img

def bouncer(f):  # accordion-folded paper spring
    p = Local(130, 80, 0, 0); q = f * 14
    top = 22 + q
    pts_l = [(36 if i % 2 else 52, top + (74 - top) * i / 4) for i in range(5)]
    pts = pts_l + [(x + 42, y) for x, y in pts_l[::-1]]
    p.piece(torn(pts, .5), '#f4cd62', 5)
    p.piece(torn([(6, top - 14), (124, top - 16), (122, top + 4), (8, top + 6)], 1.5), '#d8432f', 7, dots('#ffffff', 14, 2.5))
    p.piece(torn([(26, 70), (104, 70), (108, 79), (22, 79)], 1), '#3a2320', 4)
    return p.img

def door():
    p = Local(130, 170, 0, 0)
    p.piece(torn([(10, 166), (12, 56), (42, 16), (88, 16), (118, 56), (120, 166)], 2), '#c25a3c', 8)
    p.piece(torn([(30, 166), (32, 66), (52, 40), (80, 40), (98, 66), (100, 166)], 1.5), '#f4cd62', 3)
    p.piece(torn(star(65, 100, 24, 11), .8), '#fdf6e4', 6); p.brad(65, 100, 7)
    return p.img

def post(lit):
    p = Local(100, 150, 0, 0)
    p.piece(torn([(45, 60), (57, 60), (56, 146), (44, 146)], 1), '#8a5a2a', 5)
    p.piece(torn([(52, 14), (92, 30), (52, 50)] if lit else [(52, 50), (84, 86), (48, 70)], 1), '#d8432f' if lit else '#8a8a92', 7)
    p.brad(50, 58 if not lit else 32, 9)
    return p.img

def drop(f):  # sewing button
    p = Local(64, 64, 0, 0); w = [1, .75, .4, .75][f % 4]
    def oval(rx, ry, x=32):
        return lambda c: (c.save(), c.translate(x, 32), c.scale(rx, ry), c.arc(0, 0, 1, 0, math.tau), c.restore())
    p.piece(oval(25 * w, 25), '#e8a83c', 3)
    p.piece(oval(17 * w, 17), '#f4cd62', 1)
    for dx in (-6, 6):
        p.piece(oval(3.5 * w, 3.5, 32 + dx * w), '#8a4a20', 0)
    return p.img

def page():
    p = Local(100, 110, 0, 0)
    p.piece(torn([(18, 12), (82, 16), (80, 98), (16, 94)], 2), '#fdf6e4', 7)
    p.piece(torn(star(50, 58, 27, 12), 1), '#d8432f', 4); p.brad(50, 58, 6)
    p.piece(torn([(36, 6), (66, 8), (64, 24), (34, 22)], 1), '#d9cca0', 2)
    return p.img

def heart(full):
    p = Local(64, 76, 0, 0)
    def shape(c):
        c.move_to(32, 68); c.curve_to(-4, 44, 4, 8, 32, 26); c.curve_to(60, 8, 68, 44, 32, 68); c.close_path()
    p.piece(shape, '#d8432f' if full else '#6a6a72', 4, dots('#ffffff', 12, 1.8) if full else None)
    p.brad(32, 36, 6)
    return p.img

def eraser():
    p = Local(520, 760, 0, 0)
    p.piece(torn([(-20, -20), (430, -20), (470, 380), (430, 780), (-20, 780)], 9, 16), '#e87a96', 14, dots('#f4a0b4', 30, 5))
    p.piece(torn([(-20, 220), (452, 214), (458, 520), (-20, 526)], 3), '#3566a0', 8, stripes('#f4cd62', 60, 16, 0))
    for ey in (300, 440):
        p.piece(disc(372, ey, 34), '#fdf6e4', 6); p.piece(disc(386, ey + 4, 16), '#241818', 3)
    limb(p, (336, 244), (428, 276), '#241818', 10, 8); limb(p, (336, 500), (428, 470), '#241818', 10, 8)
    for y in range(20, 760, 56):
        p.piece(torn([(440, y), (500, y + 24), (444, y + 46)], 3), '#f4a0b4', 6)
    return p.img

def backgrounds(out):
    p = Paper(W, H, '#2e5a68')
    p.piece(disc(960, 210, 170), '#e8a83c', 4); p.piece(disc(960, 210, 122), '#f4cd62', 6)
    for i in range(12):
        a = i / 12 * math.tau
        p.piece(torn([(960 + math.cos(a - .05) * 100, 210 + math.sin(a - .05) * 100), (960 + math.cos(a) * 112, 210 + math.sin(a) * 112), (960 + math.cos(a + .05) * 100, 210 + math.sin(a + .05) * 100)], 1), '#8a4a20', 2)
    p.piece(torn([(952, 214), (944, 130), (960, 112), (968, 212)], 1), '#3a2320', 9); p.piece(torn([(958, 204), (1026, 236), (1030, 254), (952, 220)], 1), '#3a2320', 11); p.brad(960, 212, 13)
    p.img.convert('RGB').save(f'{out}/sky.webp', quality=90)
    def layer(seed):
        p = Paper(LW, H); p.off = [(-LW, 0), (0, 0), (LW, 0)]; return p
    p = layer(1)
    for x, y, r, col in ((140, 170, 150, '#3f7a78'), (620, 90, 90, '#c25a3c'), (1150, 420, 140, '#3f7a78'), (1600, 200, 110, '#4f8c80'), (2100, 120, 100, '#c25a3c'), (2420, 380, 130, '#3f7a78')):
        cx = x
        p.piece(gear(cx, y, r, 14), col, 8)
        for o in (-LW, 0, LW):
            sx = cx + o
            if -20 < sx < LW + 20:
                p.off = [(0, 0)]; p.brad(sx, y, 16); p.off = [(-LW, 0), (0, 0), (LW, 0)]
    p.img.save(f'{out}/far.webp', quality=86)
    p = layer(2); r = random.Random(6)
    for y, col, lift, deco in ((440, '#1f4452', 9, dots('#f4cd62', 40, 3)), (530, '#b8503a', 13, stripes('#ffffff', 32, 3, .5))):
        pts = [(0, 760), (0, y)]
        x = 0
        while x < LW - 140:
            w = r.randint(80, 130); h = r.randint(-40, 60)
            pts += [(x, y + h), (x + w / 2, y + h - r.choice([50, 0, 76])), (x + w, y + h)]; x += w
        pts += [(LW, y), (LW, 760)]
        p.off = [(0, 0)]; p.piece(torn(pts, 2), col, lift, deco)
    p.img.save(f'{out}/mid.webp', quality=86)
    p = layer(3)
    for i, x in enumerate(range(160, LW, 320)):
        ty = 70 + (i % 3) * 30
        p.off = [(0, 0)]
        p.piece(lambda c, x=x: c.rectangle(x - 1, -10, 2.5, ty + 10), '#f6e4c0', 3)
        p.piece(torn(star(x, ty, 30, 14), 1.2), '#f4cd62', 10); p.brad(x, ty, 7)
    for x in range(0, LW - 1, 160):
        p.piece(torn([(x, 760), (x + 6, 700), (x + 50, 676 + (x // 160 % 3) * 12), (x + 100, 704), (x + 150, 690), (x + 158, 760)], 3), '#12303a', 12)
    p.img.save(f'{out}/near.webp', quality=86)
