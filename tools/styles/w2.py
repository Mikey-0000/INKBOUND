"""World 3: Japanese woodblock print."""
from common import *
import woodblock as S
from woodblock import fs, fuji, mist, waves, pine, lantern, SUMI
R = S.R

def finish(im, seed=1, wrap=False, amt=34):
    a = np.array(im, np.float32); h, w = a.shape[:2]
    g = noise(w, h, 3, seed, wrap) * amt + noise(w, h, 40, seed + 1, wrap) * amt * .5
    streak = np.asarray(Image.fromarray((np.random.default_rng(seed).random((max(8, h // 2), 24)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5
    a[..., :3] = a[..., :3] + (g + streak * amt * .45)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

def hero(name, f):
    p = pose(name, f); s, c = canvas(HW_, HH_); c.translate(AX, AY)
    ln = rgb(SUMI)[:3]
    def stroke(pts, w):
        path(c, pts, False); c.set_source_rgb(*ln); c.set_line_width(w); c.stroke()
    if p['glide']:  # paper parasol
        stroke([(4, -214), (2, -300)], 8)
        c.move_to(-130, -268); c.curve_to(-100, -352, 100, -352, 130, -268); c.curve_to(60, -290, -60, -290, -130, -268); c.close_path(); fs(c, '#c8372d', 5)
        for x in (-80, -30, 30, 80):
            c.move_to(2, -332); c.line_to(x, -282); c.set_source_rgb(*rgb('#f1e6cc')[:3]); c.set_line_width(2.5); c.stroke()
    for i, hip in enumerate([(-8, -54), (12, -54)]):
        ex, ey = p['feet'][i]
        stroke([(hip[0], hip[1] + p['bob']), (ex - 12 + i * 24, (hip[1] + ey) / 2), (ex, ey - 4)], 13)
        path(c, [(ex - 16, ey - 5), (ex + 24, ey - 8), (ex + 30, ey + 5), (ex - 16, ey + 6)]); fs(c, '#d9b36a', 3)
        for k in (-4, 10):
            c.move_to(ex + k, ey - 7); c.line_to(ex + k + 3, ey + 4); c.set_source_rgb(*rgb('#c8372d')[:3]); c.set_line_width(4); c.stroke()
    c.save(); body_frame(c, p)
    path(c, tail_pts(p)); fs(c, '#c8372d')
    def sleeve(i, sx):
        hx, hy = inv_body_point(p, *p['hands'][i])
        mx, my = (sx + hx) / 2, (-96 + hy) / 2
        path(c, [(sx, -110), (mx, my - 16), (hx, hy - 8), (hx, hy + 10), (mx, my + 30), (sx, -80)]); fs(c, '#2a4a72'); ellipse(c, hx, hy, 13, 13); fs(c, '#f6e7c9', 3)
    sleeve(0, -24)
    path(c, [(-30, -118), (30, -118), (58, -52), (10, -38), (-52, -46)]); fs(c, '#2a4a72')
    for k in range(9):
        xx = -38 + k * 11; c.new_sub_path(); c.arc(xx, -54, 7, math.pi, math.tau); c.set_source_rgb(*rgb('#cfe0ee')[:3]); c.set_line_width(1.6); c.stroke()
    path(c, [(-30, -80), (38, -84), (40, -70), (-32, -66)]); fs(c, '#d9a63c', 3)
    c.move_to(-12, -208); c.curve_to(10, -262, 72, -240, 36, -214); c.curve_to(90, -198, 88, -116, 12, -110); c.curve_to(-70, -108, -80, -196, -12, -208); c.close_path(); fs(c, '#251c38', 4)
    path(c, [(0, -186), (44, -192), (70, -162), (56, -128), (14, -118), (-18, -138), (-18, -170)]); fs(c, '#f6e7c9', 3)
    for ex in (18, 48):
        if p['eyes'] == 'open':
            path(c, [(ex - 11, -160), (ex, -172), (ex + 11, -162), (ex, -154)]); fs(c, '#fffaf0', 2.5); ellipse(c, ex + 3, -163, 5, 8); fs(c, SUMI, 1)
        elif p['eyes'] == 'blink':
            stroke([(ex - 11, -163), (ex, -157), (ex + 11, -163)], 4)
        else:
            stroke([(ex - 9, -172), (ex + 9, -154)], 4); stroke([(ex + 9, -172), (ex - 9, -154)], 4)
        stroke([(ex - 13, -177), (ex, -185), (ex + 13, -179)], 3)
    ellipse(c, 6, -143, 10, 6); c.set_source_rgba(*rgb('#e8705a', .7)); c.fill()
    if p['mouth'] == 'o':
        ellipse(c, 38, -130, 8, 10); fs(c, '#8a1e22', 3)
    else:
        stroke([(26, -135), (37, -129), (48, -137)], 4)
    path(c, [(-34, -122), (0, -108), (40, -120), (32, -100), (-4, -92), (-30, -104)]); fs(c, '#c8372d')
    sleeve(1, 24)
    c.restore()
    return finish(to_image(s), 3, amt=18)

def walker(f):  # one-legged paper umbrella spirit
    s, c = canvas(280, 240); c.translate(140, 228); hop = [0, 24, 34, 14][f]
    c.translate(0, -hop)
    path(c, [(-5, -52), (-2, -8), (10, -8), (7, -52)]); fs(c, '#f6e7c9', 4)
    path(c, [(-34, -6), (26, -10), (34, 6), (-34, 8)]); fs(c, '#8a5a32', 4)
    c.move_to(-96, -52); c.curve_to(-76, -120, -30, -190, 0, -214); c.curve_to(30, -190, 76, -120, 96, -52); c.curve_to(40, -34, -40, -34, -96, -52); c.close_path(); fs(c, '#7a4a9a', 6)
    for x in (-60, -22, 22, 60):
        c.move_to(0, -212); c.curve_to(x * .5, -140, x, -90, x, -46); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(3); c.stroke()
    ellipse(c, 6, -118, 34, 38); fs(c, '#fdf3d8', 4); ellipse(c, 14, -112, 15, 19); fs(c, SUMI, 1); ellipse(c, 20, -122, 5, 6); fs(c, '#ffffff', 0)
    path(c, [(-16, -74), (10, -62), (34, -76), (20, -52), (0, -52)]); fs(c, SUMI, 3)
    path(c, [(4, -60), (20, -60), (30, -30), (14, -20), (6, -36)]); fs(c, '#f08a9a', 3)
    return finish(to_image(s), 5, amt=18)

def flyer(f):  # one-eyed lantern
    s, c = canvas(320, 220); c.translate(160, 112)
    c.translate(0, [-6, 0, 6, 0][f]); c.rotate([-.1, 0, .1, 0][f])
    lantern(c, 0, 0, 1.35)
    return finish(to_image(s), 6, amt=18)

def block(w, h, ceiling, seed):
    h = min(h, 760); s, c = canvas(w + 32, h + 32); r = random.Random(seed); c.translate(16, 16)
    if ceiling:
        c.translate(0, h); c.scale(1, -1)
    c.rectangle(0, 8, w, h); c.set_source_rgb(*rgb('#1f3050')[:3]); c.fill()
    c.save(); c.rectangle(0, 8, w, h); c.clip()
    for y in range(34, min(h, 500), 34):
        for x in range(-20 + (y // 34 % 2) * 24, w, 48):
            c.rectangle(x + 2, y, 44, 30); fs(c, r.choice(['#d9c9a0', '#cbb88c', '#e4d6b0']) if y < 90 else r.choice(['#3a5078', '#2e4468']), 2.5)
    for x in range(12, w, 120):
        c.rectangle(x, 8, 18, h); fs(c, '#8a2a24', 3)
    c.restore()
    c.rectangle(0, 8, w, h); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(4); c.stroke()
    # tiled roof edge
    path(c, [(-12, -2), (w / 2, -6), (w + 12, -2), (w + 8, 16), (w / 2, 20), (-8, 16)]); fs(c, '#c8372d', 4)
    c.move_to(-8, 2); c.line_to(w + 8, 2); c.set_source_rgb(*rgb('#d9a63c')[:3]); c.set_line_width(6); c.stroke()
    for x in range(10, w - 4, 20):
        c.new_sub_path(); c.arc(x, 17, 9, 0, math.pi); fs(c, '#2c3a52', 3)
    return finish(to_image(s), seed % 997, amt=26)

def hazard(w, down):
    s, c = canvas(w + 16, 44); c.translate(8, 8)
    if down:
        c.translate(0, 28); c.scale(1, -1)
    for x in range(6, w - 4, 18):
        path(c, [(x - 7, 30), (x - 5, 4), (x + 5, -4), (x + 7, 30)]); fs(c, '#6a8a3a', 3)
        c.move_to(x - 6, 18); c.line_to(x + 6, 18); c.set_line_width(2.5); c.stroke()
    return finish(to_image(s), w % 97)

def mover(w):  # folding fan
    s, c = canvas(w + 40, 90); c.translate(20, 8)
    c.move_to(w / 2, 74); c.line_to(0, 16); c.curve_to(w * .25, -5, w * .75, -5, w, 16); c.close_path(); fs(c, '#e8d8b0', 4)
    for i in range(1, 8):
        x = w * i / 8; c.move_to(w / 2, 74); c.line_to(x, 6 + abs(i - 4) * 1.5); c.set_source_rgb(*rgb('#8a2a24')[:3]); c.set_line_width(3); c.stroke()
    ellipse(c, w / 2, 22, 17, 14); fs(c, '#d8432f', 2)
    c.move_to(0, 14); c.curve_to(w * .25, -7, w * .75, -7, w, 14); c.set_source_rgb(*rgb('#d9a63c')[:3]); c.set_line_width(8); c.stroke()
    return finish(to_image(s), w % 97)

def bouncer(f):  # taiko drum
    s, c = canvas(130, 80); q = f * 14
    path(c, [(18, 26 + q), (112, 26 + q), (118, 50 + q / 2), (108, 76), (22, 76), (12, 50 + q / 2)]); fs(c, '#c8372d', 4)
    for x in range(28, 108, 16):
        c.move_to(x, 34 + q); c.line_to(x + 8, 70); c.line_to(x + 16, 34 + q); c.set_source_rgb(*rgb('#d9a63c')[:3]); c.set_line_width(3); c.stroke()
    ellipse(c, 65, 26 + q, 50, 16); fs(c, '#f1e6cc', 4)
    for k in range(3):
        a = k / 3 * math.tau; c.new_sub_path(); c.arc(65 + math.cos(a) * 8, 26 + q + math.sin(a) * 4, 7, a, a + 3.6); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(3); c.stroke()
    return finish(to_image(s), 8, amt=18)

def door():  # torii gate with dawn inside
    s, c = canvas(130, 170)
    g = cairo.RadialGradient(65, 105, 5, 65, 105, 70); g.add_color_stop_rgba(0, 1, .95, .75, 1); g.add_color_stop_rgba(1, 1, .7, .3, 0); c.set_source(g); c.rectangle(0, 30, 130, 140); c.fill()
    for x in (24, 90):
        c.rectangle(x, 40, 16, 130); fs(c, '#c8372d', 4)
    c.rectangle(16, 62, 98, 13); fs(c, '#c8372d', 4)
    path(c, [(2, 24), (65, 34), (128, 24), (122, 46), (65, 52), (8, 46)]); fs(c, '#c8372d', 4)
    path(c, [(0, 18), (65, 28), (130, 18), (128, 30), (65, 40), (2, 30)]); fs(c, SUMI, 2)
    return finish(to_image(s), 9, amt=18)

def post(lit):  # stone lantern
    s, c = canvas(100, 150)
    path(c, [(34, 146), (40, 100), (60, 100), (66, 146)]); fs(c, '#9a9a92', 4)
    path(c, [(20, 92), (80, 92), (74, 104), (26, 104)]); fs(c, '#b8b8ae', 4)
    c.rectangle(30, 56, 40, 36); fs(c, '#b8b8ae', 4); c.rectangle(39, 63, 22, 22); fs(c, '#ffd060' if lit else '#3a3a48', 3)
    path(c, [(8, 56), (50, 28), (92, 56)]); fs(c, '#2c3a52', 4); ellipse(c, 50, 24, 9, 9); fs(c, '#d9a63c' if lit else '#8a8a82', 3)
    return finish(to_image(s), 10, amt=18)

def drop(f):  # old coin
    s, c = canvas(64, 64); w = [1, .72, .25, .72][f % 4]
    c.translate(32, 32); c.scale(w, 1)
    ellipse(c, 0, 0, 25, 25); fs(c, '#e8b840', 5); c.rectangle(-8, -8, 16, 16); fs(c, '#1f3050', 4)
    return to_image(s)

def page():  # hanging scroll
    s, c = canvas(100, 110)
    c.rectangle(22, 16, 56, 80); fs(c, '#f1e6cc', 4)
    for y in (10, 92):
        c.rectangle(12, y, 76, 10); fs(c, '#8a2a24', 3)
    ellipse(c, 50, 52, 20, 20); fs(c, '#d8432f', 3)
    for y in (78, 86):
        c.move_to(36, y); c.line_to(64, y); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(3); c.stroke()
    return finish(to_image(s), 11, amt=16)

def heart(full):  # seal stamp blossom
    s, c = canvas(64, 76); col = '#d8432f' if full else '#8a8a92'
    for k in range(5):
        a = k / 5 * math.tau - math.pi / 2
        ellipse(c, 32 + math.cos(a) * 17, 38 + math.sin(a) * 17, 15, 12, a); fs(c, col, 3)
    ellipse(c, 32, 38, 10, 10); fs(c, '#f1e6cc', 3)
    return finish(to_image(s), 12, amt=16)

def backgrounds(out):
    s, c = canvas(W, H); vgrad(c, 0, H, [(0, '#0f2448'), (.16, '#27507a'), (.45, '#a8c0c0'), (.68, '#f0dcb4'), (1, '#e8c99a')]); c.paint()
    ellipse(c, 930, 190, 130, 130); c.set_source_rgb(*rgb('#d8432f')[:3]); c.fill()
    mist(c, 1010, 244, 300, 24, '#f2e4c4'); mist(c, 800, 130, 200, 18, '#f2e4c4')
    finish(to_image(s), 1).convert('RGB').save(f'{out}/sky.webp', quality=90)
    s, c = canvas(LW, H)
    def mountain(c, sc):
        c.translate(-490 * sc, 560 - 520 * sc); c.scale(sc, sc); fuji(c)
    wrapped(c, 560, lambda c: mountain(c, 1.0)); wrapped(c, 1800, lambda c: mountain(c, .72))
    for x, y, w in ((150, 452, 360), (720, 420, 300), (1120, 486, 340), (1560, 540, 420), (2100, 430, 320), (2440, 520, 300)):
        wrapped(c, x, lambda c, y=y, w=w: mist(c, 0, y, w, 36, '#f4e8cc'))
    finish(to_image(s), 2, True, 24).save(f'{out}/far.webp', quality=88)
    s, c = canvas(LW, H); r = random.Random(4); x = 0
    while x < LW - 120:
        w = min(r.randint(110, 190), LW - x); y = r.randint(505, 560)
        path(c, [(x + 16, y + 40), (x + w - 16, y + 40), (x + w - 16, 720), (x + 16, 720)]); fs(c, r.choice(['#e8d8b0', '#c9a878', '#b85a44']))
        for wx in range(x + 30, x + w - 40, 34):
            c.rectangle(wx, y + 56, 22, 34); fs(c, '#f6c860', 2.5); c.move_to(wx + 11, y + 56); c.line_to(wx + 11, y + 90); c.set_line_width(1.5); c.stroke()
        c.move_to(x + 4, y + 46); c.curve_to(x + 26, y + 30, x + 30, y + 8, x + 38, y); c.line_to(x + w - 38, y); c.curve_to(x + w - 30, y + 8, x + w - 26, y + 30, x + w - 4, y + 46); c.close_path(); fs(c, '#2c3a52')
        for tx in range(x + 44, x + w - 36, 14):
            c.move_to(tx, y + 4); c.line_to(tx - (x + w / 2 - tx) * .2, y + 43); c.set_source_rgb(*rgb('#7890aa')[:3]); c.set_line_width(2); c.stroke()
        x += w - 6
    waves(c, 668, 720, '#22486e', '#dfe8e4')
    pine(c, 420, 330, 1); pine(c, 1900, 300, -1)
    finish(to_image(s), 3, True, 24).save(f'{out}/mid.webp', quality=88)
    s, c = canvas(LW, H); r = random.Random(5)
    for i in range(12):
        def top(c, i=i):
            c.move_to(0, 0); c.line_to(0, 36); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(3); c.stroke()
            ellipse(c, 0, 62, 24, 30); fs(c, '#e8553a', 4)
        if i % 2:
            wrapped(c, i * LW / 12 + 90, top)
    for i in range(30):
        def reed(c):
            for k in range(3):
                bx = k * 14 - 14
                c.move_to(bx, 724); c.curve_to(bx, 700, bx + 6, 690, bx + r.uniform(8, 26), r.uniform(662, 700)); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(5); c.stroke()
        wrapped(c, i * LW / 30, reed)
    finish(to_image(s), 4, True, 16).save(f'{out}/near.webp', quality=88)
