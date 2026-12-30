from common import *
R = random.Random(4)
INKC = (0.11, 0.07, 0.06)
def ink(c, fill, w=6):
    c.set_source_rgba(*rgb(fill)); c.fill_preserve(); c.set_source_rgb(*INKC); c.set_line_width(w); c.stroke()
def wash(c, pts, col, edge=True):
    path(c, pts); c.set_source_rgba(*rgb(col, 0.93)); c.fill_preserve()
    if edge:
        c.set_source_rgba(*rgb(mix(col, '#2a1a14', 0.45), 0.6)); c.set_line_width(5); c.stroke()
    else: c.new_path()
def dab(c, x, y, rx, ry, col, a):
    ellipse(c, x, y, rx, ry, R.uniform(-.5, .5)); c.set_source_rgba(*rgb(col, a)); c.fill()
def cloudy(c, x, y, r, col):
    pts = [(x + math.cos(i / 11 * math.tau) * r * (1.18 if i % 2 else 0.9), y + math.sin(i / 11 * math.tau) * r * 0.75 * (1.18 if i % 2 else 0.9)) for i in range(11)]
    wash(c, pts, col)
    for _ in range(26): dab(c, x + R.uniform(-r, r) * .7, y + R.uniform(-r, r) * .5, R.uniform(8, 26), R.uniform(6, 18), R.choice([mix(col, '#ffffff', .25), mix(col, '#1c2c20', .3)]), .35)
def pie_eye(c, x, y, rx, ry, look=2):
    ellipse(c, x, y, rx, ry); ink(c, '#fffdf2', 4)
    ellipse(c, x + look, y + ry * .2, rx * .6, ry * .68); c.set_source_rgb(*INKC); c.fill()
    c.move_to(x + look, y + ry * .2); c.arc(x + look, y + ry * .2, rx * .75, -0.95, -0.25); c.close_path(); c.set_source_rgba(*rgb('#fffdf2')); c.fill()
def hose(c, a, m, b, w=13):
    c.move_to(*a); c.curve_to(*m, *m, *b); c.set_source_rgb(*INKC); c.set_line_width(w); c.stroke()
def glove(c, x, y, ang=0):
    c.save(); c.translate(x, y); c.rotate(ang)
    for fx, fy, a in ((12, -13, -.7), (20, -1, 0), (13, 12, .7)):
        ellipse(c, fx, fy, 12, 7.5, a); ink(c, '#fffaf0', 4.5)
    ellipse(c, 0, 0, 17, 16); ink(c, '#fffaf0', 4.5)
    for k in (-5, 3): c.move_to(-9, k); c.line_to(2, k - 1); c.set_source_rgb(*INKC); c.set_line_width(3); c.stroke()
    c.restore()
def shoe(c, x, y, ang):
    c.save(); c.translate(x, y); c.rotate(ang)
    path(c, [(-16, -6), (0, -16), (30, -13), (38, 4), (20, 12), (-14, 9)]); ink(c, '#8a3226')
    dab(c, 20, -5, 10, 4, '#ffffff', .6); c.restore()
def hero(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    dab(c, 0, 4, 66, 10, '#1c140c', .35)
    hose(c, (-10, -55), (-62, -52), (-55, -22)); shoe(c, -62, -16, .5)
    hose(c, (14, -55), (48, -40), (30, -6)); shoe(c, 34, -8, -.1)
    path(c, [(-20, -112), (-90, -130), (-150, -104), (-172, -126), (-166, -86), (-108, -78), (-30, -90)]); ink(c, '#d8402c')
    hose(c, (-24, -96), (-78, -104), (-68, -62), 12); glove(c, -70, -56, 2.3)
    path(c, [(-30, -110), (30, -110), (46, -56), (20, -42), (-30, -46), (-42, -62)]); ink(c, '#2f5f86')
    for by in (-86, -66): ellipse(c, 16, by, 6, 6); ink(c, '#e9c25a', 3)
    path(c, [(-46, -82), (-12, -80), (-10, -52), (-44, -52)]); ink(c, '#b9813f', 5)
    c.move_to(-112 + 100, -205); c.curve_to(10, -262, 66, -246, 40, -212)
    c.curve_to(92, -200, 96, -112, 16, -104); c.curve_to(-68, -100, -86, -188, -12, -205); c.close_path(); ink(c, '#2a2033', 7)
    path(c, [(2, -184), (48, -188), (76, -156), (60, -120), (14, -112), (-22, -132), (-22, -166)]); ink(c, '#f8e9c8', 5)
    pie_eye(c, 18, -162, 14, 21, 4); pie_eye(c, 52, -163, 12, 19, 4)
    path(c, [(14, -137), (40, -132), (64, -140), (52, -118), (32, -114)]); ink(c, '#5a1a1c', 4)
    ellipse(c, 40, -119, 11, 5); c.set_source_rgba(*rgb('#e8705a')); c.fill()
    ellipse(c, 70, -139, 9, 7); ink(c, '#e8705a', 3)
    dab(c, -40, -168, 10, 26, '#8d7aa8', .7)
    path(c, [(-34, -112), (0, -100), (38, -110), (30, -92), (-6, -86), (-30, -96)]); ink(c, '#d8402c', 5)
    hose(c, (26, -96), (82, -86), (78, -132), 12); glove(c, 82, -142, -1.2)
    c.restore()
def render():
    s, c = canvas(W, H)
    vgrad(c, 0, H, [(0, '#8fb7ad'), (.55, '#e9d9a8'), (1, '#d8bd86')]); c.paint()
    for _ in range(260): dab(c, R.uniform(0, W), R.uniform(0, 520), R.uniform(30, 120), R.uniform(16, 60), R.choice(['#fff5cf', '#7fa79c', '#e7c98f']), .08)
    # beaming sun with a face
    for i in range(14):
        a = i / 14 * math.tau
        path(c, [(1040 + math.cos(a - .1) * 92, 140 + math.sin(a - .1) * 92), (1040 + math.cos(a) * (150 if i % 2 else 124), 140 + math.sin(a) * (150 if i % 2 else 124)), (1040 + math.cos(a + .1) * 92, 140 + math.sin(a + .1) * 92)]); c.set_source_rgba(*rgb('#f4c86a', .9)); c.fill()
    ellipse(c, 1040, 140, 90, 90); c.set_source_rgba(*rgb('#f8d982')); c.fill_preserve(); c.set_source_rgba(*rgb('#9a6a30', .8)); c.set_line_width(5); c.stroke()
    for ex in (1008, 1066):
        c.arc(ex, 126, 17, math.pi * 1.1, math.pi * 1.9); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke()
        dab(c, ex - 12, 160, 18, 11, '#e8825a', .55)
    c.arc(1038, 148, 36, .25, math.pi - .25); c.set_line_width(6); c.set_source_rgb(*INKC); c.stroke()
    for pts, col in (([(-50, 470), (180, 300), (360, 420), (560, 260), (790, 430), (1010, 330), (1330, 440), (1330, 720), (-50, 720)], '#8aa592'), ([(-50, 520), (240, 440), (470, 500), (760, 420), (1040, 500), (1330, 450), (1330, 720), (-50, 720)], '#6f8c6c')):
        wash(c, pts, col)
    # dancing trees with faces
    for tx, lean, sc in ((150, -1, 1.15), (830, 1, .82), (1220, 1, 1.0)):
        c.save(); c.translate(tx, 590); c.scale(sc, sc)
        path(c, [(-58, 20), (-26, -20), (-34, -150), (-8 + lean * 40, -270), (-60 + lean * 40, -350), (-18 + lean * 34, -318), (20 + lean * 40, -380), (30 + lean * 30, -270), (34, -140), (30, -24), (66, 20), (16, 4), (-10, 18)]); ink(c, '#8b6240', 6)
        for k in range(5): c.move_to(-14 + k * 7, -40 - k * 6); c.curve_to(-22 + k * 7, -90, -8 + k * 6, -120, -16 + k * 8, -150); c.set_source_rgba(*rgb('#4a2f1e', .6)); c.set_line_width(4); c.stroke()
        for dx, dy, r in ((-90, -340, 74), (100, -350, 80), (10, -420, 96)): cloudy(c, dx + lean * 30, dy, r, '#6d9358')
        pie_eye(c, -13 + lean * 10, -190, 13, 22, lean * 3); pie_eye(c, 17 + lean * 10, -188, 12, 20, lean * 3)
        c.arc(2 + lean * 10, -150, 22, .2, math.pi - .2); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke(); c.restore()
    # ground
    def ledge(x0, x1, y):
        path(c, [(x0, y + 16), (x0 + 30, y - 6), ((x0 + x1) / 2, y + 6), (x1 - 24, y - 8), (x1 + 6, y + 20), (x1 - 26, 760), (x0 + 24, 760)]); ink(c, '#a8764a', 7)
        x = x0 + 40
        while x < x1 - 50:
            path(c, [(x, y + 50), (x + R.uniform(-14, 14), y + 130), (x + 8, y + 200)], False); c.set_source_rgba(*rgb('#5a3822', .65)); c.set_line_width(7); c.stroke(); x += R.uniform(46, 90)
        path(c, [(x0 - 10, y + 2), (x0 + 60, y - 18), ((x0 + x1) / 2, y - 6), (x1 - 40, y - 20), (x1 + 16, y + 6), (x1 - 30, y + 34), (x1 - 100, y + 22), ((x0 + x1) / 2, y + 36), (x0 + 90, y + 24), (x0 + 20, y + 34)]); ink(c, '#a9c46a', 6)
        for _ in range(int((x1 - x0) / 12)): dab(c, R.uniform(x0 + 20, x1 - 20), y + R.uniform(-8, 20), 9, 4, R.choice(['#d3e28c', '#6f8f44']), .7)
    ledge(-40, 540, 570); ledge(690, 1330, 590)
    # springy mushroom pal and grumpy acorn
    path(c, [(892, 596), (884, 530), (944, 528), (946, 596)]); ink(c, '#f3dfb4')
    path(c, [(830, 535), (850, 466), (912, 438), (978, 462), (996, 532), (912, 552)]); ink(c, '#cc4530', 7)
    for dx, dy, r in ((868, 490, 17), (930, 466, 21), (966, 510, 11)): ellipse(c, dx, dy, r, r * .8); ink(c, '#f8e6b0', 4)
    pie_eye(c, 899, 562, 8, 13); pie_eye(c, 927, 562, 8, 13)
    c.save(); c.translate(1100, 560)
    hose(c, (-20, 20), (-30, 40), (-42, 36), 10); hose(c, (20, 20), (26, 40), (44, 36), 10)
    ellipse(c, 0, -14, 46, 48); ink(c, '#c98a48', 6)
    path(c, [(-54, -38), (-30, -76), (20, -80), (54, -40), (0, -26)]); ink(c, '#7a5230', 6)
    hose(c, (0, -76), (4, -100), (18, -102), 9)
    pie_eye(c, -20, -12, 11, 16, -4); pie_eye(c, 10, -12, 11, 16, -4)
    for a, b in (((-34, -34), (-10, -26)), ((2, -26), (26, -36))): hose(c, a, a, b, 7)
    path(c, [(-30, 18), (-8, 6), (14, 18), (-8, 16)]); ink(c, '#5a1a1c', 4); c.restore()
    hero(c, 365, 562, 1.12)
    for dx, dy, r in ((215, 548, 20), (186, 560, 13), (162, 556, 8)): ellipse(c, dx, dy, r, r * .85); ink(c, '#fff6de', 4)
    for x in range(-30, W + 60, 74):
        h = R.uniform(30, 90)
        path(c, [(x, 740), (x + R.uniform(-20, 40), 720 - h), (x + 26, 706), (x + R.uniform(50, 90), 720 - h * .7), (x + 70, 740)]); c.set_source_rgba(*rgb('#34502e')); c.fill_preserve(); c.set_source_rgb(*INKC); c.set_line_width(5); c.stroke()
    im = texture(to_image(s), 30, 26, 8)
    a = np.asarray(im.convert('RGB'), np.float32)
    a = a * np.array([1.03, .98, .88]) + np.array([8, 4, 0])
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    a *= (1 - np.clip(d - .55, 0, 1) * .62)[..., None]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(out)
    for _ in range(90):
        x, y = R.uniform(0, W), R.uniform(0, H); dr.ellipse([x, y, x + R.uniform(1, 4), y + R.uniform(1, 4)], fill=R.choice([(30, 20, 14), (250, 240, 210)]))
    for _ in range(4):
        x = R.uniform(0, W); dr.line([x, R.uniform(0, 200), x + R.uniform(-4, 4), R.uniform(300, 700)], fill=(240, 230, 200), width=1)
    return out
