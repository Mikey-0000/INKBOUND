from common import *
R = random.Random(33)
class Paper:
    def __init__(s, bg):
        s.img = texture(Image.new('RGBA', (W, H), tuple(int(v * 255) for v in rgb(bg))), 14, 22, 2); s.n = 0
    def piece(s, fn, col, lift=7, deco=None):
        s.n += 1
        sf, c = canvas(W, H); c.set_source_rgba(*rgb(col)); fn(c); c.fill()
        if deco:
            c.save(); fn(c); c.clip(); deco(c); c.restore()
        im = texture(to_image(sf), 16, 30, 40 + s.n)
        al = im.split()[3]
        sh = Image.new('RGBA', (W, H), (20, 8, 6, 0)); sh.putalpha(al.point(lambda v: int(v * .48)))
        sh = sh.filter(ImageFilter.GaussianBlur(2 + lift * .55))
        s.img.alpha_composite(ImageChops.offset(sh, int(lift * .8), lift))
        # pale cut edge on the lit side
        edge = ImageChops.subtract(al, ImageChops.offset(al, 2, 3))
        hl = Image.new('RGBA', (W, H), (255, 248, 230, 0)); hl.putalpha(edge.point(lambda v: int(v * .55)))
        s.img.alpha_composite(im); s.img.alpha_composite(hl)
def torn(pts, amp=4, step=9):
    def fn(c): wobble_path(c, pts, amp, int(pts[0][0] * 7 + pts[0][1]) & 9999, True, step)
    return fn
def smooth(pts):
    return lambda c: path(c, pts)
def disc(x, y, r): return lambda c: c.arc(x, y, r, 0, math.tau)
def gear(x, y, r, teeth, spokes=True):
    def fn(c):
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        for i in range(teeth * 4):
            a = math.tau * i / (teeth * 4); rr = r if i % 4 < 2 else r * .85
            c.line_to(x + math.cos(a) * rr, y + math.sin(a) * rr)
        c.close_path()
        if spokes:
            for i in range(5):
                a = math.tau * i / 5
                c.new_sub_path(); c.arc(x, y, r * .62, a + .14, a + 1.11); c.arc_negative(x, y, r * .28, a + .95, a + .3); c.close_path()
    return fn
def brad(p, x, y, r=9):
    p.piece(disc(x, y, r), '#d8a43a', 3, lambda c: (c.set_source_rgba(1, .95, .7, .9), c.arc(x - r * .3, y - r * .3, r * .35, 0, math.tau), c.fill(), c.set_source_rgba(.4, .25, .05, .8), c.set_line_width(2), c.move_to(x - r * .5, y + r * .2), c.line_to(x + r * .5, y - r * .2), c.stroke()))
def stripes(col, gap, w, ang=.0):
    def fn(c):
        c.translate(W / 2, H / 2); c.rotate(ang); c.set_source_rgba(*rgb(col, .5)); c.set_line_width(w)
        for x in range(-900, 900, gap): c.move_to(x, -900); c.line_to(x, 900)
        c.stroke()
    return fn
def dots(col, gap, r):
    def fn(c):
        c.set_source_rgba(*rgb(col, .75))
        for j, y in enumerate(range(0, H, gap)):
            for x in range((j % 2) * gap // 2, W, gap): c.new_sub_path(); c.arc(x, y, r, 0, math.tau)
        c.fill()
    return fn
def render():
    p = Paper('#2e5a68')
    p.piece(disc(960, 210, 170), '#e8a83c', 4)
    p.piece(disc(960, 210, 122), '#f4cd62', 6, lambda c: None)
    for i in range(12):
        a = i / 12 * math.tau
        p.piece(torn([(960 + math.cos(a - .05) * 100, 210 + math.sin(a - .05) * 100), (960 + math.cos(a) * 112, 210 + math.sin(a) * 112), (960 + math.cos(a + .05) * 100, 210 + math.sin(a + .05) * 100)], 1), '#8a4a20', 2)
    p.piece(torn([(952, 214), (944, 130), (960, 112), (968, 212)], 1), '#3a2320', 9); p.piece(torn([(958, 204), (1026, 236), (1030, 254), (952, 220)], 1), '#3a2320', 11); brad(p, 960, 212, 13)
    for x, y, r, col in ((140, 170, 150, '#3f7a78'), (420, 90, 90, '#c25a3c'), (1210, 480, 140, '#3f7a78'), (690, 330, 120, '#4f8c80')):
        p.piece(gear(x, y, r, 14), col, 8); brad(p, x, y, 16)
    for y, col, lift in ((430, '#1f4452', 10), (510, '#b8503a', 14)):
        pts = [(-20, 720)]
        x = -20
        while x < W + 40:
            w = R.randint(70, 130); h = R.randint(-40, 60)
            pts += [(x, y + h), (x + w / 2, y + h - R.choice([50, 0, 76])), (x + w, y + h)]; x += w
        pts.append((W + 40, 720))
        p.piece(torn(pts, 2), col, lift, stripes('#ffffff', 26, 3, .5) if lift > 12 else dots('#f4cd62', 38, 3))
    # platforms of corrugated card
    for x0, x1, y in ((-30, 540, 590), (730, 1310, 560)):
        p.piece(torn([(x0, y), (x1, y - 6), (x1 + 6, 750), (x0 - 4, 750)], 4), '#b98a56', 16, stripes('#7a542c', 17, 6))
        p.piece(torn([(x0 - 6, y - 10), (x1 + 8, y - 18), (x1 + 4, y + 20), (x0 - 4, y + 26)], 3, 7), '#e8c48a', 8)
        for bx in range(x0 + 60, x1 - 30, 130): brad(p, bx, y + 4, 8)
    p.piece(gear(636, 560, 76, 11), '#e8a83c', 14); brad(p, 636, 560, 15)
    # wind-up mouse in felt and card
    mx, my = 955, 522
    p.piece(smooth([(mx - 90, my + 16), (mx - 60, my - 46), (mx + 10, my - 56), (mx + 76, my - 8), (mx + 60, my + 26), (mx - 40, my + 32)]), '#9aa6b0', 12, dots('#ffffff', 16, 2))
    p.piece(disc(mx - 34, my - 52, 30), '#9aa6b0', 6); p.piece(disc(mx - 34, my - 52, 17), '#e89a94', 3)
    p.piece(torn([(mx + 20, my - 52), (mx + 32, my - 92), (mx + 46, my - 90), (mx + 34, my - 50)], 1), '#8a5a2a', 7)
    for dx in (14, 62): p.piece(disc(mx + dx, my - 98, 22), '#e8a83c', 8)
    p.piece(disc(mx - 56, my - 14, 17), '#fdf6e4', 4); p.piece(disc(mx - 60, my - 12, 8), '#241818', 2); p.piece(disc(mx - 92, my + 14, 10), '#e05a5a', 4)
    for dx in (-44, 38): p.piece(disc(mx + dx, my + 36, 18), '#3a2320', 9); brad(p, mx + dx, my + 36, 7)
    # the courier as a jointed paper puppet
    x, y = 340, 580
    def limb_(a, b, col, w, lift):
        ang = math.atan2(b[1] - a[1], b[0] - a[0]); nx, ny = -math.sin(ang) * w, math.cos(ang) * w
        p.piece(smooth([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] + math.cos(ang) * w, b[1] + math.sin(ang) * w), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny), (a[0] - math.cos(ang) * w, a[1] - math.sin(ang) * w)]), col, lift)
    for a, b in (((x - 8, y - 66), (x - 48, y - 20)), ((x + 14, y - 66), (x + 36, y - 16))):
        limb_(a, b, '#3a2a48', 9, 6); p.piece(smooth([(b[0] - 22, b[1]), (b[0], b[1] - 15), (b[0] + 32, b[1] - 8), (b[0] + 30, b[1] + 12), (b[0] - 16, b[1] + 12)]), '#8a3226', 8); brad(p, a[0], a[1], 7)
    p.piece(torn([(x - 10, y - 126), (x - 96, y - 152), (x - 190, y - 122), (x - 166, y - 106), (x - 190, y - 82), (x - 96, y - 96), (x - 20, y - 96)], 3), '#d8432f', 12, dots('#f4a080', 18, 3))
    p.piece(torn([(x - 30, y - 124), (x + 32, y - 124), (x + 56, y - 52), (x - 50, y - 50)], 2), '#3566a0', 10, stripes('#8ab4e0', 18, 4, -.5))
    p.piece(torn([(x - 30, y - 90), (x + 2, y - 90), (x + 2, y - 62), (x - 30, y - 62)], 2), '#c8964e', 6); brad(p, x - 14, y - 82, 5)
    p.piece(smooth([(x - 56, y - 172), (x - 30, y - 218), (x + 6, y - 232), (x + 26, y - 262), (x + 56, y - 246), (x + 34, y - 232), (x + 64, y - 206), (x + 74, y - 160), (x + 46, y - 118), (x - 6, y - 108), (x - 48, y - 130)]), '#3b2a54', 14)
    p.piece(smooth([(x - 14, y - 178), (x + 30, y - 196), (x + 68, y - 172), (x + 66, y - 134), (x + 26, y - 116), (x - 12, y - 136)]), '#f6e4c0', 6)
    for ex in (10, 45): p.piece(disc(x + ex, y - 165, 14), '#ffffff', 4); p.piece(disc(x + ex + 4, y - 163, 8), '#1c1220', 2); p.piece(disc(x + ex + 7, y - 167, 3), '#ffffff', 1)
    p.piece(smooth([(x + 14, y - 143), (x + 30, y - 139), (x + 48, y - 145), (x + 32, y - 126)]), '#8a1e30', 3)
    for ex in (-2, 60): p.piece(disc(x + ex, y - 144, 8), '#ee8a7a', 2)
    p.piece(torn([(x - 36, y - 122), (x + 2, y - 108), (x + 40, y - 122), (x + 34, y - 100), (x - 2, y - 90), (x - 32, y - 104)], 2), '#d8432f', 8)
    limb_((x + 24, y - 100), (x + 78, y - 138), '#3566a0', 11, 14); p.piece(disc(x + 90, y - 146, 17), '#fdf6e4', 10); brad(p, x + 24, y - 100, 8)
    # hanging bits on threads
    for tx, ty in ((250, 150), (620, 110), (1150, 100)):
        p.piece(lambda c, tx=tx, ty=ty: c.rectangle(tx - 1, 0, 2.5, ty), '#f6e4c0', 3)
        p.piece(torn([(tx + math.cos(i * math.pi / 5 - math.pi / 2) * (38 if i % 2 == 0 else 17), ty + math.sin(i * math.pi / 5 - math.pi / 2) * (38 if i % 2 == 0 else 17)) for i in range(10)], 1.5), '#f4cd62', 12); brad(p, tx, ty, 8)
    # masking tape
    for cx, cy, a in ((70, 26, -.5), (1210, 30, .55)):
        dx, dy = math.cos(a) * 90, math.sin(a) * 90; nx, ny = -math.sin(a) * 24, math.cos(a) * 24
        p.piece(torn([(cx - dx + nx, cy - dy + ny), (cx + dx + nx, cy + dy + ny), (cx + dx - nx, cy + dy - ny), (cx - dx - nx, cy - dy - ny)], 3, 8), '#d9cca0', 2)
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx - W * .4) / W, (yy - H * .3) / H)
    a = np.asarray(p.img.convert('RGB'), np.float32) * (1.1 - np.clip(d - .25, 0, 1) * .55)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
