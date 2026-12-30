"""World 1: 1930s rubber-hose cartoon."""
from common import *
import rubber as S
from rubber import ink, wash, dab, cloudy, pie_eye, hose, glove, shoe, INKC
R = S.R

def finish(im, seed=1, wrap=False, amt=26):
    a = np.asarray(texture(im, 30, amt, seed, wrap), np.float32).copy()
    a[..., :3] = a[..., :3] * np.array([1.02, .97, .87]) + np.array([8, 4, 0])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

def hero(name, f, k=1, cape=False):
    p = pose(name, f); s, c = canvas(HW_ * k, HH_ * k); c.scale(k, k); c.translate(AX, AY)
    if p['glide']:
        hose(c, (-46, -214), (-20, -262), (0, -290), 6); hose(c, (56, -214), (30, -262), (0, -290), 6)
        path(c, [(-150, -262), (-110, -318), (0, -336), (110, -318), (150, -262), (90, -282), (45, -262), (0, -284), (-45, -262), (-90, -282)]); ink(c, '#f6e7b8', 7)
    for i, hip in enumerate([(-10, -55), (14, -55)]):
        fx, fy = p['feet'][i]
        hose(c, (hip[0], hip[1] + p['bob']), (fx - 16 + i * 30, (hip[1] + fy) / 2), (fx, fy - 6)); shoe(c, fx, fy, .45 if fy < -20 and fx < 0 else -.1)
    c.save(); body_frame(c, p)
    if cape:
        path(c, tail_pts(p)); ink(c, '#d8402c')
    h0 = inv_body_point(p, *p['hands'][0])
    hose(c, (-24, -96), (-74, -112 if h0[1] < -100 else -70), h0, 12); glove(c, *h0, 2.6 if h0[1] > -100 else -2.0)
    path(c, [(-30, -110), (30, -110), (46, -56), (20, -42), (-30, -46), (-42, -62)]); ink(c, '#2f5f86')
    for by in (-86, -66):
        ellipse(c, 16, by, 6, 6); ink(c, '#e9c25a', 3)
    path(c, [(-46, -82), (-12, -80), (-10, -52), (-44, -52)]); ink(c, '#b9813f', 5)
    c.move_to(-12, -205); c.curve_to(10, -262, 66, -246, 40, -212); c.curve_to(92, -200, 96, -112, 16, -104); c.curve_to(-68, -100, -86, -188, -12, -205); c.close_path(); ink(c, '#2a2033', 7)
    path(c, [(2, -184), (48, -188), (76, -156), (60, -120), (14, -112), (-22, -132), (-22, -166)]); ink(c, '#f8e9c8', 5)
    if p['eyes'] == 'open':
        pie_eye(c, 18, -162, 14, 21, 4); pie_eye(c, 52, -163, 12, 19, 4)
    elif p['eyes'] == 'wide':
        pie_eye(c, 16, -165, 17, 26, 4); pie_eye(c, 53, -166, 15, 23, 4)
    elif p['eyes'] in ('happy', 'squint'):
        for ex in (18, 52):
            if p['eyes'] == 'happy':
                c.arc(ex, -156, 12, math.pi + .3, -.3); c.set_source_rgb(*INKC); c.set_line_width(7); c.stroke()
            else:
                hose(c, (ex - 12, -170), (ex, -162), (ex - 10 + 24, -162), 6); hose(c, (ex - 12, -154), (ex, -162), (ex + 14, -162), 6)
    else:
        for ex in (18, 52):
            if p['eyes'] == 'x':
                hose(c, (ex - 10, -174), (ex, -164), (ex + 10, -154), 6); hose(c, (ex + 10, -174), (ex, -164), (ex - 10, -154), 6)
            else:
                c.arc(ex, -166, 11, .25, math.pi - .25); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke()
    if p['mouth'] == 'o':
        ellipse(c, 40, -127, 11, 14); ink(c, '#5a1a1c', 4)
    elif p['mouth'] == 'grin':
        path(c, [(8, -142), (40, -136), (70, -146), (58, -114), (36, -104), (16, -118)]); ink(c, '#5a1a1c', 4)
        ellipse(c, 40, -113, 13, 7); c.set_source_rgb(*rgb('#e8705a')[:3]); c.fill()
    elif p['mouth'] == 'grit':
        path(c, [(16, -134), (44, -138), (66, -132), (44, -122)]); ink(c, '#fff8e8', 4)
        c.move_to(20, -131); c.line_to(62, -131); c.set_source_rgb(*INKC); c.set_line_width(2.5); c.stroke()
    else:
        path(c, [(14, -137), (40, -132), (64, -140), (52, -118), (32, -114)]); ink(c, '#5a1a1c', 4)
        ellipse(c, 40, -119, 11, 5); c.set_source_rgb(*rgb('#e8705a')[:3]); c.fill()
    ellipse(c, 70, -139, 9, 7); ink(c, '#e8705a', 3)
    dab(c, -40, -168, 10, 26, '#8d7aa8', .7)
    path(c, [(-34, -112), (0, -100), (38, -110), (30, -92), (-6, -86), (-30, -96)]); ink(c, '#d8402c', 5)
    h1 = inv_body_point(p, *p['hands'][1])
    hose(c, (26, -96), (74, -80 if h1[1] < -100 else -110), h1, 12); glove(c, *h1, -1.2 if h1[1] < -100 else .4)
    c.restore()
    return finish(to_image(s), 3, amt=9 if k > 1 else 14)

def walker(f):
    s, c = canvas(280, 240); c.translate(140, 228); q = math.sin(f / 4 * math.tau)
    for d in (-1, 1):
        hose(c, (d * 34, -46), (d * 46, -20), (d * 56 + q * 22 * d, -6 - max(0, q * d) * 18), 14); shoe(c, d * 56 + q * 22 * d, -10 - max(0, q * d) * 18, 0)
    c.translate(0, -abs(q) * 12)
    ellipse(c, 0, -96, 80, 76); ink(c, '#c98a48', 9)
    path(c, [(-94, -138), (-54, -200), (32, -210), (96, -140), (0, -118)]); ink(c, '#7a5230', 9)
    hose(c, (0, -200), (6, -232), (30, -228), 13)
    pie_eye(c, -28, -92, 18, 27, -5); pie_eye(c, 22, -92, 18, 27, -5)
    for a, b in (((-52, -130), (-14, -116)), ((8, -116), (46, -134))):
        hose(c, a, a, b, 11)
    path(c, [(-40, -40), (-4, -60), (34, -42), (-4, -44)]); ink(c, '#5a1a1c', 6)
    return finish(to_image(s), 5, amt=16)

def flyer(f):
    s, c = canvas(320, 220); c.translate(160, 118); flap = [-34, -8, 26, -8][f]
    for d in (-1, 1):
        ellipse(c, d * 70, -52 + flap, 52, 30, d * (-.5 + flap / 90)); ink(c, '#e8f0e0', 8)
    path(c, [(-78, 6), (-122, 16), (-74, 30)]); ink(c, '#2a2033', 7)
    ellipse(c, 0, 8, 86, 66); ink(c, '#f0b93a', 9)
    for x in (-42, -8):
        path(c, [(x, -50), (x + 20, -52), (x + 24, 68), (x, 66)]); c.set_source_rgb(*INKC); c.fill()
    pie_eye(c, 30, -8, 20, 30, 5); pie_eye(c, 68, -6, 16, 26, 5)
    hose(c, (14, -46), (30, -36), (52, -40), 11)
    hose(c, (34, 40), (52, 24), (70, 38), 9)
    return finish(to_image(s), 6, amt=16)

def block(w, h, ceiling, seed):
    pad = 16; h = min(h, 760); s, c = canvas(w + 32, h + 32); r = random.Random(seed); c.translate(pad, pad)
    if ceiling:
        c.translate(0, h); c.scale(1, -1)
    wobble_path(c, [(2, 6), (w - 2, 4), (w - 6, h), (8, h)], 4, seed, True, 40); ink(c, '#a8764a', 7)
    x = 24
    while x < w - 24:
        y = 50
        while y < min(h, 420):
            path(c, [(x, y), (x + r.uniform(-12, 12), y + 40), (x + 6, y + 86)], False); c.set_source_rgba(*rgb('#5a3822', .6)); c.set_line_width(6); c.stroke(); y += r.uniform(120, 200)
        x += r.uniform(44, 90)
    for _ in range(int(w * min(h, 200) / 2500)):
        dab(c, r.uniform(14, w - 14), r.uniform(50, max(51, min(h, 300))), r.uniform(5, 11), r.uniform(4, 8), r.choice(['#c9996a', '#7a5232']), .8)
    path(c, [(-8, 6), (30, -10), (w / 2, -2), (w - 30, -12), (w + 8, 6), (w - 24, 30), (w * .72, 20), (w / 2, 34), (w * .28, 22), (20, 32)]); ink(c, '#a9c46a', 6)
    for _ in range(int(w / 10)):
        dab(c, r.uniform(16, w - 16), r.uniform(-2, 16), 9, 4, r.choice(['#d3e28c', '#6f8f44']), .7)
    return finish(to_image(s), seed, amt=18)

def hazard(w, down):
    s, c = canvas(w + 16, 44); c.translate(8, 8)
    if down:
        c.translate(0, 28); c.scale(1, -1)
    n = max(2, w // 26)
    for i in range(n):
        x = i * w / n
        path(c, [(x, 30), (x + w / n * .3, 16), (x + w / n * .7, -4 if i % 2 else 6), (x + w / n * .75, 18), (x + w / n, 30)]); ink(c, '#4a6a30', 4)
    for i in range(n):
        ellipse(c, (i + .5) * w / n, 24, 4, 4); ink(c, '#cc4530', 2)
    return finish(to_image(s), w)

def mover(w):
    s, c = canvas(w + 40, 90); c.translate(20, 8)
    pts = [(0, 6), (w * .25, -4), (w * .5, 4), (w * .75, -4), (w, 6), (w + 12, 30), (w * .8, 48), (w * .62, 38), (w * .45, 56), (w * .25, 42), (w * .08, 46), (-12, 28)]
    path(c, pts); ink(c, '#fffaf0', 7)
    pie_eye(c, w * .42, 22, 8, 12); pie_eye(c, w * .58, 22, 8, 12)
    c.arc(w * .5, 34, 10, .3, math.pi - .3); c.set_source_rgb(*INKC); c.set_line_width(4); c.stroke()
    return finish(to_image(s), w)

def bouncer(f):
    s, c = canvas(130, 80); q = f * 14
    path(c, [(50, 44 + q), (80, 44 + q), (88, 78), (42, 78)]); ink(c, '#f3dfb4', 5)
    path(c, [(6, 48 + q), (20, 14 + q), (64, 2 + q * 1.4), (110, 14 + q), (124, 48 + q), (64, 58 + q)]); ink(c, '#cc4530', 6)
    for x, y, rr in ((34, 28, 10), (70, 18, 12), (100, 36, 7)):
        ellipse(c, x, y + q, rr, rr * .8); ink(c, '#f8e6b0', 3)
    return finish(to_image(s), 8)

def door():
    s, c = canvas(130, 170)
    path(c, [(16, 168), (14, 70), (34, 24), (66, 8), (100, 26), (118, 72), (116, 168)]); ink(c, '#8b6240', 7)
    path(c, [(34, 168), (34, 76), (48, 46), (66, 38), (86, 48), (98, 78), (98, 168)]); ink(c, '#f8d982', 5)
    for i in range(7):
        a = math.pi + i / 6 * math.pi; hose(c, (66 + math.cos(a) * 12, 110 + math.sin(a) * 12), (66 + math.cos(a) * 20, 110 + math.sin(a) * 20), (66 + math.cos(a) * 28, 110 + math.sin(a) * 28), 5)
    ellipse(c, 66, 118, 10, 10); ink(c, '#d8402c', 4)
    return finish(to_image(s), 9)

def post(lit):
    s, c = canvas(100, 150)
    hose(c, (50, 80), (46, 110), (50, 146), 12)
    path(c, [(14, 84), (14, 40), (34, 12), (68, 12), (88, 40), (86, 84)]); ink(c, '#d8402c' if lit else '#8d8a84', 6)
    if lit:
        pie_eye(c, 36, 40, 9, 13); pie_eye(c, 66, 40, 9, 13); c.arc(51, 58, 14, .2, math.pi - .2)
    else:
        for ex in (36, 66):
            c.move_to(ex - 8, 42); c.line_to(ex + 8, 42)
        c.move_to(40, 66); c.line_to(62, 66)
    c.set_source_rgb(*INKC); c.set_line_width(4); c.stroke()
    return finish(to_image(s), 10)

def drop(f):
    s, c = canvas(64, 64); w = [1, .75, .4, .75][f % 4]
    c.translate(32, 32); c.scale(w, 1)
    ellipse(c, 0, 0, 24, 27); ink(c, '#f4c23a', 5); ellipse(c, 0, 0, 12, 15); ink(c, '#f8dc7a', 3)
    return to_image(s)

def page():
    s, c = canvas(100, 110)
    path(c, [(18, 14), (50, 10), (84, 18), (80, 60), (86, 98), (50, 94), (16, 100), (22, 56)]); ink(c, '#fff4d6', 5)
    c.move_to(*star(51, 56, 26, 12)[0]); [c.line_to(*q) for q in star(51, 56, 26, 12)[1:]]; c.close_path(); ink(c, '#d8402c', 4)
    return finish(to_image(s), 11)

def heart(full):
    s, c = canvas(64, 76)
    c.move_to(32, 70); c.curve_to(-6, 44, 2, 6, 32, 24); c.curve_to(62, 6, 70, 44, 32, 70); c.close_path(); ink(c, '#d8402c' if full else '#a89c88', 6)
    if full:
        pie_eye(c, 24, 36, 6, 9); pie_eye(c, 42, 36, 6, 9)
    return finish(to_image(s), 12)

def backgrounds(out):
    s, c = canvas(W, H); vgrad(c, 0, H, [(0, '#8fb7ad'), (.55, '#e9d9a8'), (1, '#d8bd86')]); c.paint()
    for _ in range(260):
        dab(c, R.uniform(0, W), R.uniform(0, 520), R.uniform(30, 120), R.uniform(16, 60), R.choice(['#fff5cf', '#7fa79c', '#e7c98f']), .08)
    for i in range(14):
        a = i / 14 * math.tau
        path(c, [(1040 + math.cos(a - .1) * 92, 150 + math.sin(a - .1) * 92), (1040 + math.cos(a) * (150 if i % 2 else 124), 150 + math.sin(a) * (150 if i % 2 else 124)), (1040 + math.cos(a + .1) * 92, 150 + math.sin(a + .1) * 92)]); c.set_source_rgba(*rgb('#f4c86a', .9)); c.fill()
    ellipse(c, 1040, 150, 90, 90); c.set_source_rgb(*rgb('#f8d982')[:3]); c.fill_preserve(); c.set_source_rgba(*rgb('#9a6a30', .8)); c.set_line_width(5); c.stroke()
    for ex in (1008, 1066):
        c.arc(ex, 136, 17, math.pi * 1.1, math.pi * 1.9); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke(); dab(c, ex - 12, 170, 18, 11, '#e8825a', .55)
    c.arc(1038, 158, 36, .25, math.pi - .25); c.set_line_width(6); c.set_source_rgb(*INKC); c.stroke()
    finish(to_image(s), 1, amt=20).save(f'{out}/sky.webp', quality=88)
    s, c = canvas(LW, H)
    for col, base, amp, n, ph in (('#8aa592', 390, 90, 6, 0), ('#6f8c6c', 480, 50, 9, 2)):
        pts = [(i * LW / (n * 2), base + (amp if i % 2 else -amp) * (0.6 + 0.4 * math.sin((i % (n * 2)) * 2.3 + ph))) for i in range(n * 2)]
        c.move_to(0, 720); c.line_to(*pts[0])
        for i in range(n * 2):
            a, b = pts[i], pts[(i + 1) % (n * 2)]; bx = b[0] if i < n * 2 - 1 else LW
            c.curve_to(a[0] + (bx - a[0]) * .5, a[1], a[0] + (bx - a[0]) * .5, b[1], bx, b[1])
        c.line_to(LW, 720); c.close_path(); c.set_source_rgb(*rgb(col)[:3]); c.fill_preserve(); c.set_source_rgba(*rgb('#2a1a14', .35)); c.set_line_width(5); c.stroke()
    finish(to_image(s), 2, True, 18).save(f'{out}/far.webp', quality=86)
    s, c = canvas(LW, H)
    for i, (tx, lean, sc) in enumerate(((150, -1, 1.1), (700, 1, .78), (1180, -1, .9), (1720, 1, 1.05), (2250, -1, .72))):
        def tree(c, lean=lean, sc=sc, i=i):
            c.translate(0, 640); c.scale(sc, sc)
            path(c, [(-58, 30), (-26, -20), (-34, -150), (-8 + lean * 40, -270), (-60 + lean * 40, -350), (-18 + lean * 34, -318), (20 + lean * 40, -380), (30 + lean * 30, -270), (34, -140), (30, -24), (66, 30)]); ink(c, '#8b6240', 6)
            for dx, dy, rr in ((-90, -340, 74), (100, -350, 80), (10, -420, 96)):
                cloudy(c, dx + lean * 30, dy, rr, '#6d9358')
            pie_eye(c, -13 + lean * 10, -190, 13, 22, lean * 3); pie_eye(c, 17 + lean * 10, -188, 12, 20, lean * 3)
            c.arc(2 + lean * 10, -150, 22, .2, math.pi - .2); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke()
        wrapped(c, tx, tree)
    im = finish(to_image(s), 3, True, 18)
    a = np.array(im, np.float32); a[..., :3] = a[..., :3] * .82 + np.array(rgb('#c9d0a8')[:3]) * 255 * .18
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(f'{out}/mid.webp', quality=86)
    s, c = canvas(LW, H); r = random.Random(2)
    for i in range(40):
        def tuft(c, i=i):
            h = r.uniform(20, 66)
            path(c, [(-36, 750), (-20, 720 - h), (0, 706), (r.uniform(20, 46), 720 - h * .7), (36, 750)]); ink(c, '#34502e', 5)
        wrapped(c, i * LW / 40 + r.uniform(-20, 20), tuft)
    finish(to_image(s), 4, True, 14).save(f'{out}/near.webp', quality=86)
