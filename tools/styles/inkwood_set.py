"""The Inkwood's illustrated scene: painted backdrops, separate moving props and organic ground."""
import math, random, os
from common import *
import rubber as S
from rubber import dab, cloudy, pie_eye, hose, INKC

def ink(c, fill, w=5, line=None):
    c.set_source_rgba(*rgb(fill)); c.fill_preserve()
    c.set_source_rgb(*(rgb(line)[:3] if line else INKC)); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def paper(im, seed=1, wrap=False, amt=13):
    """Gentle paper tooth, warm but not muddy."""
    return texture(im, 46, amt, seed, wrap)

def blob(c, x, y, rx, ry, col, seed=0, jit=.16, n=11, outline=None, w=5):
    r = random.Random(seed)
    path(c, [(x + math.cos(i / n * math.tau) * rx * (1 + r.uniform(-jit, jit)), y + math.sin(i / n * math.tau) * ry * (1 + r.uniform(-jit, jit))) for i in range(n)])
    if outline:
        ink(c, col, w, outline)
    else:
        c.set_source_rgba(*rgb(col)); c.fill()

def soft(c, x, y, rx, ry, col, a):
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); col = rgb(col)
    g.add_color_stop_rgba(0, *col[:3], a); g.add_color_stop_rgba(1, *col[:3], 0)
    c.save(); c.translate(x, y); c.scale(rx, ry); c.set_source(g); c.arc(0, 0, 1, 0, math.tau); c.fill(); c.restore()

def sky(out):
    r = random.Random(3); s, c = canvas(W, H)
    vgrad(c, 0, H, [(0, '#4f9fb0'), (.34, '#9fcdbb'), (.62, '#f7e2a6'), (1, '#f2b877')]); c.paint()
    for _ in range(90):  # brush washes
        soft(c, r.uniform(-60, W), r.uniform(0, 520), r.uniform(120, 320), r.uniform(14, 46), r.choice(['#fff6d8', '#6fb0b4', '#f8c98a', '#ffffff']), r.uniform(.08, .24))
    soft(c, 1010, 160, 330, 300, '#fff2bc', .9)
    paper(to_image(s), 1, amt=10).convert('RGB').save(f'{out}/sky.webp', quality=92)

def hills(c, base, amp, col, seed, lo=None):
    r = random.Random(seed); n = 9
    ys = [base + r.uniform(-amp, amp) for _ in range(n)]
    pts = []
    for i in range(n + 1):
        pts.append((i * LW / n, ys[i % n]))
    c.move_to(0, H + 10); c.line_to(*pts[0])
    for a, b in zip(pts, pts[1:]):
        mx = (a[0] + b[0]) / 2
        c.curve_to(mx, a[1], mx, b[1], *b)
    c.line_to(LW, H + 10); c.close_path()
    if lo:
        vgrad(c, base - amp, H, [(0, col), (.6, lo)])
    else:
        c.set_source_rgba(*rgb(col))
    c.fill()

def bgtree(c, x, y, h, col, seed):
    r = random.Random(seed)
    path(c, [(x - h * .05, y), (x - h * .02, y - h * .5), (x + h * .02, y - h * .5), (x + h * .06, y)]); c.set_source_rgba(*rgb(col)); c.fill()
    for i in range(5):
        blob(c, x + r.uniform(-h * .22, h * .22), y - h * .55 - r.uniform(0, h * .35), h * r.uniform(.17, .28), h * r.uniform(.14, .22), col, seed + i, .12, 9)

def backdrops(out):
    r = random.Random(5)
    s, c = canvas(LW, H)
    hills(c, 400, 70, '#8fbcae', 1, '#c5d3a8')
    for i in range(46):
        x = i * LW / 46 + r.uniform(-20, 20)
        wrapped(c, x, lambda c, i=i: bgtree(c, 0, 470 + (i % 3) * 8, r.uniform(50, 90), '#78a69a', i))
    hills(c, 500, 36, '#9dbe93', 2, '#d9cf93')
    paper(to_image(s), 2, True, 10).save(f'{out}/far.webp', quality=90)
    s, c = canvas(LW, H)
    hills(c, 548, 40, '#5f8c5f', 4, '#3e6448')
    for i in range(24):
        x = i * LW / 24 + r.uniform(-40, 40); h = r.uniform(150, 290); col = r.choice(['#5a875c', '#6b9660', '#4d7a58', '#7aa265'])
        wrapped(c, x, lambda c, h=h, col=col, i=i: bgtree(c, 0, 590, h, col, 100 + i))
    for i in range(30):
        wrapped(c, i * LW / 30, lambda c, i=i: blob(c, 0, 612, r.uniform(60, 110), r.uniform(26, 52), r.choice(['#3f6a48', '#4a7850']), 300 + i, .2))
    c.rectangle(0, 620, LW, 100); c.set_source_rgba(*rgb('#3c6247')); c.fill()
    im = paper(to_image(s), 3, True, 12)
    a = np.array(im, np.float32); haze = np.array(rgb('#c8d6b0')[:3]) * 255
    fade = np.linspace(.34, .12, a.shape[0])[:, None, None]
    a[..., :3] = a[..., :3] * (1 - fade) + haze * fade
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(f'{out}/mid.webp', quality=90)
    s, c = canvas(LW, H)  # nearest silhouettes: low, so they never hide ledges
    for i in range(34):
        x = i * LW / 34 + r.uniform(-30, 30)
        def clump(c, i=i):
            for k in range(5):
                a = -math.pi / 2 + (k - 2) * .5 + r.uniform(-.2, .2); L = r.uniform(34, 70)
                tx, ty = math.cos(a) * L, 728 + math.sin(a) * L
                path(c, [(-7, 732), (tx * .4 - 10, 728 + (ty - 728) * .6), (tx, ty), (tx * .4 + 10, 728 + (ty - 728) * .5), (7, 732)]); c.set_source_rgba(*rgb('#1f3a30')); c.fill()
        wrapped(c, x, clump)
    to_image(s).save(f'{out}/near.webp', quality=90)

# ---- moving props ---------------------------------------------------------
def save(s, out, name, seed=7, amt=12):
    paper(to_image(s), seed, False, amt).save(f'{out}/{name}.png')

def clouds(out):
    for k, (w, h) in enumerate(((300, 130), (220, 100), (380, 150))):
        s, c = canvas(w, h); r = random.Random(20 + k)
        base = h - 34
        lumps = [(w * (.22 + .56 * i / 4), base - math.sin((i + .5) / 5 * math.pi) * h * .3, w * r.uniform(.11, .15)) for i in range(5)]
        for grow, col in ((6, '#3c4a50'), (0, '#fdf6e2')):
            for x, y, rr in lumps:
                ellipse(c, x, y, rr + grow, rr * .8 + grow); c.set_source_rgba(*rgb(col, .55 if grow else 1)); c.fill()
            c.rectangle(w * .2, base - 22 - grow, w * .6, 32 + grow * 2); c.set_source_rgba(*rgb(col, .55 if grow else 1)); c.fill()
        for x, y, rr in lumps:
            soft(c, x, base, rr, 18, '#e8c5a0', .7)
        save(s, out, f'cloud{k}', 21, 8)

def sun(out):
    for k, mood in enumerate(('open', 'blink', 'wow', 'joy')):
        s, c = canvas(300, 300); c.translate(150, 150)
        for i in range(16):
            a = i / 16 * math.tau; L = 142 if i % 2 else 120
            path(c, [(math.cos(a - .12) * 88, math.sin(a - .12) * 88), (math.cos(a) * L, math.sin(a) * L), (math.cos(a + .12) * 88, math.sin(a + .12) * 88)]); ink(c, '#f6b64a', 4, '#8a4a20')
        ellipse(c, 0, 0, 86, 86); ink(c, '#ffd96a', 6, '#8a4a20')
        soft(c, -26, -30, 50, 40, '#fff6c0', .9)
        for d in (-1, 1):
            x = d * 30
            if mood == 'open':
                pie_eye(c, x, -12, 12, 19, d * 3)
            elif mood == 'wow':
                pie_eye(c, x, -16, 17, 26, 0)
            else:
                c.arc(x, -8 if mood == 'joy' else -20, 14, math.pi * 1.1 if mood == 'joy' else .25, math.pi * 1.9 if mood == 'joy' else math.pi - .25); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke()
            dab(c, d * 54, 18, 17, 10, '#ee7a5a', .6)
        if mood == 'wow':
            ellipse(c, 0, 38, 14, 18); ink(c, '#7a2a20', 5)
        elif mood == 'joy':
            path(c, [(-40, 20), (0, 28), (40, 20), (22, 58), (-22, 58)]); ink(c, '#7a2a20', 5)
        else:
            c.arc(0, 16, 36, .35, math.pi - .35); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke()
        save(s, out, f'sun{k}', 22, 8)

def trees(out):
    looks = (('#6f9a52', '#8fb862', '#9a6a44'), ('#d98a3c', '#f0b050', '#8a5a40'), ('#5e8f6e', '#86b486', '#7c5a48'))
    for k, (dark, light, bark) in enumerate(looks):
        r = random.Random(40 + k)
        s, c = canvas(260, 420); c.translate(130, 418)
        lean = (-18, 20, 4)[k]
        path(c, [(-72, 2), (-34, -30), (-30, -150), (-40 + lean, -270), (-86 + lean, -336), (-30 + lean, -312), (-8 + lean, -376), (16 + lean, -310), (70 + lean, -344), (38 + lean, -262), (32, -130), (40, -30), (76, 2), (30, -6), (0, 2), (-30, -6)])
        ink(c, bark, 7)
        for i in range(6):
            x = r.uniform(-20, 18)
            hose(c, (x, -40 - i * 34), (x + 8, -58 - i * 34), (x + 3, -76 - i * 34), 3)
        soft(c, -16, -140, 22, 120, '#3a2418', .45)
        # the face's eye sockets; pupils are drawn live so the tree can watch you
        for ex in (-15, 17):
            ellipse(c, ex + lean * .35, -196, 13, 20); ink(c, '#fff6de', 4)
        save(s, out, f'trunk{k}', 41 + k)
        s, c = canvas(340, 250); c.translate(170, 140)
        lumps = [(-96, 14, 66), (96, 6, 70), (-46, -40, 76), (50, -44, 72), (0, 12, 84), (0, -70, 62)]
        for x, y, rr in lumps:
            blob(c, x, y, rr + 6, rr * .82 + 6, '#1f2a1c', 50 + k + x, .08)
        for x, y, rr in lumps:
            blob(c, x, y, rr, rr * .82, dark, 50 + k + x, .08)
        for x, y, rr in lumps:
            blob(c, x - rr * .18, y - rr * .24, rr * .62, rr * .46, light, 60 + k + x, .18)
        for _ in range(70):
            x, y = r.uniform(-130, 130), r.uniform(-100, 50)
            c.arc(x, y, r.uniform(6, 11), .2, math.pi - .6); c.set_source_rgba(*rgb('#26371f', .5)); c.set_line_width(3); c.stroke()
        save(s, out, f'canopy{k}', 51 + k)

def plants(out):
    r = random.Random(9)
    def make(name, w, h, fn, seed):
        s, c = canvas(w, h); c.translate(w / 2, h - 2); fn(c); save(s, out, name, seed, 8)
    def grass(c):
        for i in range(7):
            x = (i - 3) * 7; t = (x * 1.7 + r.uniform(-6, 6), r.uniform(-44, -20))
            path(c, [(x - 5, 2), (x + (t[0] - x) * .3 - 4, t[1] * .6), t, (x + (t[0] - x) * .5 + 5, t[1] * .5), (x + 5, 2)]); ink(c, r.choice(['#7ba64a', '#98bc58', '#5c8a3e']), 3)
    def fern(c):
        for d, L in ((-1, 62), (1, 70), (-1, 34)):
            path(c, [(0, 0), (d * L * .4, -L * .9), (d * L, -L * .62)], False); c.set_source_rgb(*rgb('#2f5a34')[:3]); c.set_line_width(5); c.stroke()
            for i in range(1, 7):
                t = i / 7; x = d * L * (t * .8 + t * t * .2); y = -L * (1.8 * t - 1.18 * t * t)
                ellipse(c, x, y, 11 * (1 - t * .5), 5, -d * .8); ink(c, '#5f9448', 2.5)
    def flower(col):
        def fn(c):
            for x, h in ((-14, 34), (6, 52), (20, 28)):
                hose(c, (0, 0), (x * .4, -h * .7), (x, -h), 4)
                for i in range(5):
                    a = i / 5 * math.tau; ellipse(c, x + math.cos(a) * 9, -h + math.sin(a) * 9, 7, 7); ink(c, col, 3)
                ellipse(c, x, -h, 6, 6); ink(c, '#ffe08a', 2.5)
        return fn
    def shrooms(c):
        for x, h, rr in ((-20, 22, 17), (10, 40, 24), (30, 14, 11)):
            path(c, [(x - 7, 2), (x - 5, -h), (x + 5, -h), (x + 8, 2)]); ink(c, '#f6e3b8', 3)
            path(c, [(x - rr, -h + 4), (x - rr * .6, -h - rr * .7), (x, -h - rr), (x + rr * .6, -h - rr * .7), (x + rr, -h + 4), (x, -h - 2)]); ink(c, '#d8533a', 4)
            for dx, dy, dr in ((-rr * .4, -.45, 3.5), (rr * .3, -.6, 4)):
                ellipse(c, x + dx, -h + rr * dy, dr, dr); ink(c, '#fff0d0', 1.5)
    make('plant0', 100, 60, grass, 70); make('plant1', 170, 80, fern, 71); make('plant2', 90, 72, flower('#f2708a'), 72)
    make('plant3', 90, 72, flower('#fdf6e2'), 73); make('plant4', 100, 74, shrooms, 74); make('plant5', 100, 60, grass, 75)

def bricks(c, x, y, w, h, col):
    c.rectangle(x, y, w, h); ink(c, col, 5)
    for j in range(1, int(h // 18)):
        for i in range(int(w // 34)):
            c.move_to(x + i * 34 + (j % 2) * 17 + 4, y + j * 18); c.rel_line_to(14, 0); c.set_source_rgba(*rgb('#3a2418', .5)); c.set_line_width(3); c.stroke()

def roof(c, x, y, w, h, col):
    path(c, [(x - 18, y), (x + w * .18, y - h * .7), (x + w * .5, y - h), (x + w * .82, y - h * .7), (x + w + 18, y), (x + w * .5, y - 8)]); ink(c, col, 6)

def window(c, x, y, rr):
    ellipse(c, x, y, rr, rr); ink(c, '#ffd96a', 5); c.move_to(x - rr, y); c.line_to(x + rr, y); c.move_to(x, y - rr); c.line_to(x, y + rr); c.set_line_width(3); c.stroke()

def landmarks(out):
    def make(name, w, h, fn, seed, haze=.16):
        s, c = canvas(w, h); c.translate(w / 2, h - 2); fn(c)
        a = np.array(paper(to_image(s), seed, False, 12), np.float32)
        a[..., :3] = a[..., :3] * (1 - haze) + np.array(rgb('#c8d6b0')[:3]) * 255 * haze
        Image.fromarray(a.astype(np.uint8), 'RGBA').save(f'{out}/{name}.png')
    def post_house(c):  # the courier's own post office, inside a teapot
        blob(c, 0, -112, 130, 108, '#d8694a', 1, .03, 12, '#2a1a14', 7)
        path(c, [(116, -140), (178, -190), (208, -182), (186, -172), (150, -96), (120, -84)]); ink(c, '#d8694a', 7)
        c.arc(-138, -112, 46, math.pi * .5, math.pi * 1.5); c.set_source_rgb(*INKC); c.set_line_width(20); c.stroke_preserve(); c.set_source_rgb(*rgb('#d8694a')[:3]); c.set_line_width(10); c.stroke()
        blob(c, 0, -222, 70, 20, '#c2553c', 2, .02, 10, '#2a1a14', 6); ellipse(c, 0, -248, 18, 16); ink(c, '#f2c85a', 5)
        path(c, [(-30, 2), (-30, -66), (0, -90), (30, -66), (30, 2)]); ink(c, '#7a4a30', 6)
        window(c, -72, -118, 24); window(c, 72, -118, 24)
        path(c, [(-56, -176), (56, -176), (50, -144), (-50, -144)]); ink(c, '#fff0c8', 5)
        path(c, [(-24, -170), (0, -154), (24, -170)], False); c.set_source_rgb(*INKC); c.set_line_width(4); c.stroke()
    def windmill(c):
        path(c, [(-70, 2), (-42, -230), (42, -230), (70, 2)]); ink(c, '#e8d2a0', 7)
        roof(c, -48, -226, 96, 76, '#4f7f86'); window(c, 0, -150, 19); window(c, 0, -76, 15)
    def blades(c):
        for i in range(4):
            c.save(); c.rotate(i * math.pi / 2)
            c.rectangle(10, -5, 130, 10); ink(c, '#7a4a30', 4)
            path(c, [(44, 6), (136, 6), (130, 46), (52, 34)]); ink(c, '#fdf1d0', 4)
            for x in (70, 100):
                c.move_to(x, 8); c.line_to(x + 1, 38); c.set_line_width(2.5); c.stroke()
            c.restore()
        ellipse(c, 0, 0, 18, 18); ink(c, '#d8402c', 5)
    def village(c):
        for x, h, rr, col in ((-120, 86, 76, '#d8533a'), (20, 150, 108, '#e07a3c'), (150, 66, 60, '#b8486a')):
            path(c, [(x - rr * .45, 2), (x - rr * .34, -h), (x + rr * .34, -h), (x + rr * .5, 2)]); ink(c, '#f6e3b8', 6)
            path(c, [(x - rr, -h + 10), (x - rr * .72, -h - rr * .55), (x, -h - rr * .86), (x + rr * .72, -h - rr * .55), (x + rr, -h + 10), (x, -h - 8)]); ink(c, col, 7)
            for dx, dy, dr in ((-.45, -.3, 12), (.2, -.55, 15), (.55, -.2, 9)):
                ellipse(c, x + dx * rr, -h + dy * rr, dr, dr * .8); ink(c, '#fff0d0', 3)
            window(c, x, -h * .55, 14)
            path(c, [(x - 13, 2), (x - 13, -24), (x, -34), (x + 13, -24), (x + 13, 2)]); ink(c, '#7a4a30', 4)
    def great_oak(c):
        path(c, [(-150, 2), (-70, -50), (-62, -200), (-120, -300), (-40, -262), (-6, -340), (30, -262), (130, -310), (66, -190), (70, -50), (156, 2), (50, -14), (0, 2), (-60, -14)]); ink(c, '#8a5c40', 8)
        for x, y, rr in ((-130, -316, 90), (130, -324, 92), (-50, -372, 100), (60, -378, 96), (0, -316, 88)):
            blob(c, x, y, rr, rr * .78, '#5f8f4a', int(x), .1, 11, '#1f2a1c', 6)
            blob(c, x - 18, y - 22, rr * .6, rr * .42, '#8ab45c', int(x) + 1, .18)
        path(c, [(-34, 0), (-36, -66), (0, -100), (36, -66), (34, 0)]); ink(c, '#3a2418', 6)
        for d in (-1, 1):
            c.arc(d * 28, -150, 17, .2, math.pi - .2); c.set_source_rgb(*INKC); c.set_line_width(6); c.stroke()
        window(c, 40, -232, 16)
    def arch(c):  # old stone bridge with a waterfall
        path(c, [(-230, 2), (-230, -150), (230, -150), (230, 2), (120, 2), (100, -70), (0, -104), (-100, -70), (-120, 2)]); ink(c, '#b8ae9a', 7)
        r = random.Random(3)
        for _ in range(60):
            x, y = r.uniform(-216, 200), r.uniform(-140, -20)
            if abs(x) > 122 or y < -116:
                c.rectangle(x, y, r.uniform(20, 38), 14); c.set_source_rgba(*rgb('#5a5448', .55)); c.set_line_width(3); c.stroke()
        for i in range(12):
            blob(c, -220 + i * 40, -152, 30, 13, '#7aa650', i, .2, 9, '#1f2a1c', 3)
    make('mark_house', 460, 290, post_house, 1); make('mark_mill', 180, 320, windmill, 2); make('mark_village', 420, 260, village, 3)
    make('mark_oak', 460, 480, great_oak, 4); make('mark_arch', 480, 190, arch, 5)
    s, c = canvas(300, 300); c.translate(150, 150); blades(c); save(s, out, 'blades', 6)

def critters(out):
    for f, wy in enumerate((-18, 14)):
        s, c = canvas(60, 50); c.translate(30, 28)
        for d in (-1, 1):
            path(c, [(d * 4, -2), (d * 20, wy), (d * 26, wy + 8), (d * 8, 8)]); ink(c, '#e8583c', 3)
        ellipse(c, 0, 4, 13, 10); ink(c, '#4a6a90', 3); pie_eye(c, 4, 1, 4, 6); path(c, [(11, 4), (22, 6), (11, 10)]); ink(c, '#f2b83a', 2)
        save(s, out, f'bird{f}', 80, 8)
        s, c = canvas(40, 34); c.translate(20, 17)
        for d in (-1, 1):
            ellipse(c, d * (9 if f == 0 else 4), -4, 9 if f == 0 else 4, 11, d * .5); ink(c, '#f6d24a', 3)
        hose(c, (0, -8), (1, 0), (0, 9), 4)
        save(s, out, f'fly{f}', 81, 8)
    s, c = canvas(24, 18); path(c, [(2, 9), (12, 2), (22, 9), (12, 16)]); ink(c, '#e0983c', 2.5); save(s, out, 'leaf', 82, 6)

def ground(w, h, ceiling, seed):
    """Organic ground. The walkable surface stays dead flat at y=0 for clear collision."""
    h = min(h, 760); r = random.Random(seed); P = 24
    s, c = canvas(w + P * 2, h + P * 2); c.translate(P, P)
    floating = h < 90
    if floating:  # a mossy ledge with a ragged underside and roots
        pts = [(0, 4), (w, 4), (w + 6, h * .5)]
        n = max(3, w // 34)
        for i in range(n, -1, -1):
            pts.append((i * w / n, h + (r.uniform(-4, 14) if 0 < i < n else -6)))
        pts.append((-6, h * .5))
    else:
        pts = [(0, 4), (w, 4)]
        for i in range(1, 6):
            pts.append((w + r.uniform(-9, 7), h * i / 6))
        pts += [(w - 4, h), (4, h)]
        for i in range(5, 0, -1):
            pts.append((r.uniform(-7, 9), h * i / 6))
    def shape():
        c.move_to(*pts[0]); c.line_to(*pts[1])
        for q in pts[2:]:
            c.line_to(*q)
        c.close_path()
    shape(); vgrad(c, 0, max(h, 160), [(0, '#b97f4e'), (.45, '#8d5a3c'), (1, '#4a3030')]); c.fill()
    c.save(); shape(); c.clip()
    for band in range(3):  # painted strata
        y = 44 + band * 46 + r.uniform(-8, 8)
        c.move_to(-10, y)
        for x in range(0, w + 60, 60):
            c.curve_to(x + 15, y - 14, x + 45, y + 14, x + 60, y + r.uniform(-6, 6))
        c.line_to(w + 40, y + 22); c.line_to(-10, y + 22); c.close_path(); c.set_source_rgba(*rgb(['#c99060', '#6a4030', '#a8704a'][band], .45)); c.fill()
    for _ in range(int(w * min(h, 220) / 5200)):
        x, y, rr = r.uniform(8, w - 8), r.uniform(36, max(37, min(h - 6, 210))), r.uniform(6, 17)
        blob(c, x, y, rr, rr * .72, r.choice(['#b8a488', '#98806a', '#c8b090']), r.randrange(999), .18, 8, '#3a2418', 3)
        dab(c, x - rr * .3, y - rr * .3, rr * .4, rr * .24, '#f0e0c0', .6)
    for _ in range(int(w / 110) + 1):  # roots
        x = r.uniform(10, max(11, w - 10)); y = 22
        c.move_to(x, y)
        for k in range(3):
            nx, ny = x + r.uniform(-20, 20), y + r.uniform(16, 32)
            c.curve_to(x + r.uniform(-14, 14), y + 8, nx + r.uniform(-10, 10), ny - 8, nx, ny); x, y = nx, ny
        c.set_source_rgba(*rgb('#4a2c1c', .75)); c.set_line_width(r.uniform(3, 6)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    soft(c, w / 2, max(h, 90), w, max(h, 90) * .8, '#241820', .6)
    c.restore()
    shape(); c.set_source_rgb(*INKC); c.set_line_width(6); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    # grass cap: flat on top, drooping in uneven tongues underneath
    c.move_to(-8, 2); c.curve_to(-6, -6, 8, -3, 16, -3); c.line_to(w - 16, -3); c.curve_to(w - 8, -3, w + 8, -6, w + 9, 2)
    x = w + 9
    while x > -8:
        step = r.uniform(14, 34); drop = r.uniform(14, 34) if r.random() < .5 else r.uniform(8, 16)
        nx = max(-8, x - step)
        c.curve_to(x, drop * 1.4, nx + 2, drop * 1.4, nx, 12 if nx > -8 else 4); x = nx
    c.close_path(); vgrad(c, -4, 34, [(0, '#c3dc6a'), (.5, '#86b04a'), (1, '#4f7c38')]); c.fill_preserve(); c.set_source_rgb(*INKC); c.set_line_width(5); c.stroke()
    for _ in range(int(w / 9)):
        x = r.uniform(4, w - 4)
        dab(c, x, r.uniform(0, 9), r.uniform(3, 9), 2.6, r.choice(['#e8f29a', '#5a8a3a', '#a8cc58']), .8)
    for _ in range(int(w / 70)):
        x = r.uniform(12, w - 12); y = r.uniform(4, 14)
        for k in range(4):
            a = k * math.pi / 2; ellipse(c, x + math.cos(a) * 3, y + math.sin(a) * 3, 2.6, 2.6); c.set_source_rgba(*rgb('#fff6da')); c.fill()
    return paper(to_image(s), seed % 991, False, 14)

def build(out):
    sky(out); backdrops(out); clouds(out); sun(out); trees(out); plants(out); landmarks(out); critters(out)

if __name__ == '__main__':
    build('../../art/w0')
