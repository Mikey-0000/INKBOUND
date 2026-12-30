from common import *
R = random.Random(12)
SUMI = '#1a1420'
def fs(c, fill, w=3.5, line=SUMI):
    c.set_source_rgba(*rgb(fill)); c.fill_preserve(); c.set_source_rgb(*rgb(line)[:3]); c.set_line_width(w); c.stroke()
def fuji(c):
    path(c, [(140, 520), (330, 360), (430, 232), (470, 226), (512, 238), (610, 360), (840, 520)], False); c.line_to(840, 560); c.line_to(140, 560); c.close_path(); fs(c, '#31547e', 4)
    path(c, [(382, 296), (430, 232), (470, 226), (512, 238), (564, 300), (536, 290), (520, 322), (494, 290), (470, 330), (446, 292), (420, 318), (408, 290)], True); fs(c, '#f1e6cc', 3)
def mist(c, x, y, w, h, col, a=1.0):
    c.new_path()
    for dx, dy, ww in ((0, 0, w), (w * .22, -h * .85, w * .55), (-w * .18, h * .85, w * .6)):
        c.new_sub_path(); c.arc(x + dx - ww / 2, y + dy, h / 2, math.pi / 2, math.pi * 1.5); c.arc(x + dx + ww / 2, y + dy, h / 2, -math.pi / 2, math.pi / 2); c.close_path()
    c.set_source_rgba(*rgb(col, a)); c.fill()
def waves(c, y0, y1, col, foam):
    r = 34
    row = 0; y = y0
    while y < y1 + r:
        for x in range(-r + (row % 2) * r, W + r * 2, r * 2):
            c.arc(x, y, r, math.pi, math.tau); c.close_path(); c.set_source_rgb(*rgb(col)[:3]); c.fill()
            for rr in (r - 3, r - 12, r - 21):
                c.arc(x, y, rr, math.pi, math.tau); c.set_source_rgb(*rgb(foam)[:3]); c.set_line_width(3); c.stroke()
        y += r * .62; row += 1
def pine(c, x, y, flip):
    c.save(); c.translate(x, y); c.scale(flip, 1)
    path(c, [(-10, 200), (10, 110), (-16, 40), (26, -30), (120, -70), (190, -64), (112, -52), (44, -16), (14, 40), (42, 110), (34, 200)]); fs(c, '#4a2c28', 4)
    for px, py, w in ((-40, -60, 90), (80, -110, 120), (190, -70, 80), (30, 0, 70)):
        pts = [(px - w, py + 16), (px - w * .6, py - 22), (px - w * .15, py - 40), (px + w * .4, py - 30), (px + w, py + 14), (px + w * .3, py + 24), (px - w * .4, py + 26)]
        path(c, pts); fs(c, '#24503f', 4)
        for k in range(int(w / 9)):
            nx, ny = px + R.uniform(-w * .75, w * .75), py + R.uniform(-18, 14)
            for a in range(-70, 71, 20):
                c.move_to(nx, ny + 10); c.line_to(nx + math.sin(math.radians(a)) * 17, ny + 10 - math.cos(math.radians(a)) * 17)
            c.set_source_rgb(*rgb('#8fb89a')[:3]); c.set_line_width(1.6); c.stroke()
    c.restore()
def lantern(c, x, y, s, face=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -150); c.line_to(0, -68); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(3); c.stroke()
    g = cairo.RadialGradient(0, 0, 10, 0, 0, 120); g.add_color_stop_rgba(0, 1, .8, .4, .45); g.add_color_stop_rgba(1, 1, .6, .3, 0); c.set_source(g); c.arc(0, 0, 120, 0, math.tau); c.fill()
    ellipse(c, 0, 0, 48, 62); fs(c, '#e8553a', 4)
    for k in (-40, -22, -4, 14, 32, 48):
        hw = 48 * math.sqrt(max(0, 1 - (k / 62) ** 2)); c.move_to(-hw, k); c.curve_to(-hw / 2, k + 7, hw / 2, k + 7, hw, k); c.set_source_rgba(*rgb('#8a1e22', .8)); c.set_line_width(2.5); c.stroke()
    for yy in (-68, 56): path(c, [(-24, yy), (24, yy), (22, yy + 13), (-22, yy + 13)]); fs(c, SUMI, 2)
    if face:
        ellipse(c, -14, -12, 15, 17); fs(c, '#fdf3d8', 3); ellipse(c, -11, -10, 6, 8); fs(c, SUMI, 1)
        c.arc(20, -12, 12, .2, math.pi - .2); c.set_line_width(5); c.set_source_rgb(*rgb(SUMI)[:3]); c.stroke()
        path(c, [(-30, 14), (0, 22), (32, 12), (22, 36), (-18, 36)]); fs(c, SUMI, 3)
        path(c, [(-6, 30), (16, 28), (26, 56), (14, 74), (0, 58)]); fs(c, '#f08a9a', 3)
    c.restore()
def hero(c, x, y):
    c.save(); c.translate(x, y)
    for leg, ang in (([(-6, -54), (-46, -34), (-66, -12)], .5), ([(10, -54), (40, -30), (44, -6)], -.1)):
        path(c, leg, False); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(12); c.stroke()
        ex, ey = leg[-1]; path(c, [(ex - 16, ey - 5), (ex + 24, ey - 8), (ex + 30, ey + 5), (ex - 16, ey + 6)]); fs(c, '#d9b36a', 3)
        for k in (-4, 10): c.move_to(ex + k, ey - 7); c.line_to(ex + k + 3, ey + 4); c.set_source_rgb(*rgb('#c8372d')[:3]); c.set_line_width(4); c.stroke()
    path(c, [(-14, -122), (-80, -156), (-150, -130), (-214, -168), (-192, -114), (-228, -104), (-146, -96), (-78, -116), (-24, -92)]); fs(c, '#c8372d')
    path(c, [(-30, -118), (30, -118), (58, -52), (10, -38), (-52, -46)]); fs(c, '#2a4a72')
    for k in range(9):
        xx = -38 + k * 11; c.move_to(xx, -54); c.arc(xx, -54, 7, math.pi, math.tau); c.set_source_rgb(*rgb('#cfe0ee')[:3]); c.set_line_width(1.6); c.stroke()
    path(c, [(-30, -80), (38, -84), (40, -70), (-32, -66)]); fs(c, '#d9a63c', 3)
    c.move_to(-12, -208); c.curve_to(10, -262, 72, -240, 36, -214); c.curve_to(90, -198, 88, -116, 12, -110); c.curve_to(-70, -108, -80, -196, -12, -208); c.close_path(); fs(c, '#251c38', 4)
    path(c, [(0, -186), (44, -192), (70, -162), (56, -128), (14, -118), (-18, -138), (-18, -170)]); fs(c, '#f6e7c9', 3)
    for ex in (18, 48):
        path(c, [(ex - 11, -160), (ex, -172), (ex + 11, -162), (ex, -154)]); fs(c, '#fffaf0', 2.5); ellipse(c, ex + 3, -163, 5, 8); fs(c, SUMI, 1)
        c.move_to(ex - 13, -176); c.curve_to(ex - 4, -186, ex + 4, -186, ex + 13, -178); c.set_source_rgb(*rgb(SUMI)[:3]); c.set_line_width(3); c.stroke()
    ellipse(c, 6, -143, 10, 6); c.set_source_rgba(*rgb('#e8705a', .7)); c.fill()
    c.move_to(26, -135); c.curve_to(34, -129, 42, -130, 48, -137); c.set_source_rgb(*rgb('#8a1e22')[:3]); c.set_line_width(4); c.stroke()
    path(c, [(-34, -122), (0, -108), (40, -120), (32, -100), (-4, -92), (-30, -104)]); fs(c, '#c8372d')
    path(c, [(22, -104), (80, -96), (104, -130), (92, -76), (40, -74)]); fs(c, '#2a4a72'); ellipse(c, 104, -136, 13, 13); fs(c, '#f6e7c9', 3)
    c.restore()
def render():
    s, c = canvas(W, H)
    vgrad(c, 0, H, [(0, '#0f2448'), (.16, '#27507a'), (.45, '#a8c0c0'), (.68, '#f0dcb4'), (1, '#e8c99a')]); c.paint()
    ellipse(c, 930, 190, 130, 130); c.set_source_rgb(*rgb('#d8432f')[:3]); c.fill()
    mist(c, 1010, 244, 300, 24, '#f2e4c4'); mist(c, 800, 130, 200, 18, '#f2e4c4')
    fuji(c)
    for x, y, w, col in ((150, 452, 360, '#f4e8cc'), (720, 420, 300, '#e9d8b4'), (1120, 486, 340, '#f4e8cc'), (430, 540, 420, '#efe0c0')): mist(c, x, y, w, 36, col)
    # townscape roofs
    x = -30
    while x < W:
        w = R.randint(110, 190); y = R.randint(505, 560)
        path(c, [(x + 16, y + 40), (x + w - 16, y + 40), (x + w - 16, 720), (x + 16, 720)]); fs(c, R.choice(['#e8d8b0', '#c9a878', '#b85a44']))
        for wx in range(x + 30, x + w - 40, 34):
            c.rectangle(wx, y + 56, 22, 34); fs(c, '#f6c860', 2.5); c.move_to(wx + 11, y + 56); c.line_to(wx + 11, y + 90); c.move_to(wx, y + 73); c.line_to(wx + 22, y + 73); c.set_line_width(1.5); c.stroke()
        c.move_to(x - 8, y + 46); c.curve_to(x + 20, y + 30, x + 26, y + 8, x + 34, y); c.line_to(x + w - 34, y); c.curve_to(x + w - 26, y + 8, x + w - 20, y + 30, x + w + 8, y + 46); c.close_path(); fs(c, '#2c3a52')
        for tx in range(x + 40, x + w - 30, 14): c.move_to(tx, y + 4); c.curve_to(tx, y + 24, tx - (x + w / 2 - tx) * .12, y + 32, tx - (x + w / 2 - tx) * .2, y + 43); c.set_source_rgb(*rgb('#7890aa')[:3]); c.set_line_width(2); c.stroke()
        x += w - 6
    waves(c, 668, 720, '#22486e', '#dfe8e4')
    pine(c, 50, 330, 1); pine(c, 1250, 280, -1)
    # arched bridge as the platform
    def bridge(x0, x1, y):
        mid = (x0 + x1) / 2
        for px in range(int(x0) + 40, int(x1) - 20, 120):
            c.rectangle(px, y, 26, 760 - y); fs(c, '#8a2a24')
        c.move_to(x0, y + 26); c.curve_to(mid - 120, y - 40, mid + 120, y - 40, x1, y + 26); c.line_to(x1, y + 66); c.curve_to(mid + 120, y + 4, mid - 120, y + 4, x0, y + 66); c.close_path(); fs(c, '#c8372d', 5)
        for k in range(1, 12):
            t = k / 12; u = 1 - t
            bx = u**3 * x0 + 3 * u * u * t * (mid - 120) + 3 * u * t * t * (mid + 120) + t**3 * x1
            by = u**3 * (y + 26) + 3 * u * u * t * (y - 40) + 3 * u * t * t * (y - 40) + t**3 * (y + 26)
            c.move_to(bx, by + 4); c.line_to(bx, by + 38); c.set_source_rgba(*rgb(SUMI, .6)); c.set_line_width(2.5); c.stroke()
        c.move_to(x0, y + 26); c.curve_to(mid - 120, y - 40, mid + 120, y - 40, x1, y + 26); c.set_source_rgb(*rgb('#d9a63c')[:3]); c.set_line_width(9); c.stroke()
    bridge(-60, 660, 592); bridge(720, 1340, 610)
    lantern(c, 690, 250, 1.15); lantern(c, 1050, 440, .95); lantern(c, 250, 200, .6, False)
    hero(c, 360, 566)
    for _ in range(46):
        x, y, a = R.uniform(0, W), R.uniform(0, H), R.uniform(0, 3)
        for k in range(5):
            ellipse(c, x + math.cos(a + k * 1.256) * 6, y + math.sin(a + k * 1.256) * 6, 6, 3.5, a + k * 1.256); c.set_source_rgb(*rgb('#f4b8c0')[:3]); c.fill()
    # title cartouche and seal
    c.rectangle(1188, 34, 58, 210); fs(c, '#f1e6cc', 3)
    c.select_font_face('DejaVu Serif', 0, 1); c.set_font_size(30); c.set_source_rgb(*rgb(SUMI)[:3])
    for i, ch in enumerate('NIGHT'): e = c.text_extents(ch); c.move_to(1217 - e.width / 2 - e.x_bearing, 74 + i * 38); c.show_text(ch)
    c.rectangle(1196, 256, 42, 42); fs(c, '#c8372d', 2, '#c8372d')
    for k in (268, 278, 288): c.move_to(1204, k); c.line_to(1230, k); c.set_source_rgb(*rgb('#f1e6cc')[:3]); c.set_line_width(3); c.stroke()
    im = to_image(s).convert('RGB')
    a = np.asarray(im, np.float32)
    grain = noise(W, H, 3, 5) * 34 + noise(W, H, 40, 6) * 18
    streak = np.asarray(Image.fromarray((np.random.default_rng(2).random((360, 40)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 - .5
    a = a * np.array([1.0, .985, .95]) + (grain + streak * 16)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
