"""Backdrops for the five worlds: sky plus three tileable parallax layers."""
import math, random
from paint import *

W, H = 2560, 720

WORLDS = [
    dict(sky=('#0b2432', '#2f7f72'), far='#245a62', mid='#163f48', near='#04090d', accent='#c9f27a', light='#bdf4e0'),
    dict(sky=('#5a2a1e', '#f2a44c'), far='#b8663a', mid='#7a3b2a', near='#1e0b08', accent='#ffe08a', light='#ffe6b0'),
    dict(sky=('#120f35', '#7a2f7e'), far='#3b2766', mid='#221a48', near='#08061a', accent='#38f2e0', light='#ff7ad9'),
    dict(sky=('#6d5bb0', '#ffc4b8'), far='#a988c4', mid='#7c66a8', near='#2c1f45', accent='#fff3a6', light='#fff0f6'),
    dict(sky=('#0f2a26', '#c98a2b'), far='#6e5a28', mid='#2f4a37', near='#07130f', accent='#5affb0', light='#ffd98a'),
]

def wrap(c, x, fn):
    for dx in (-W, 0, W):
        c.save(); c.translate(x + dx, 0); fn(c); c.restore()

def leaf_clump(c, x, y, r, col, rng, dots=None):
    for _ in range(int(r * 0.9)):
        a, d = rng.uniform(0, math.tau), rng.random() ** 0.5 * r
        shade = mix(col, '#000000', rng.uniform(0, 0.35)) if rng.random() < 0.7 else mix(col, '#ffffff', rng.uniform(0.04, 0.16))
        blob(c, x + math.cos(a) * d, y + math.sin(a) * d * 0.7, rng.uniform(8, 16), rng.uniform(6, 11), shade, 0, rng.uniform(0, 3))
    if dots:
        for _ in range(int(r / 7)):
            a, d = rng.uniform(0, math.tau), rng.random() ** 0.5 * r
            c.set_source_rgba(*rgb(dots, rng.uniform(0.35, 0.9)))
            c.arc(x + math.cos(a) * d, y + math.sin(a) * d * 0.7, rng.uniform(1.2, 2.8), 0, math.tau); c.fill()

def spiral(c, x, y, r, col, width):
    c.set_source_rgba(*rgb(col)); c.set_line_width(width)
    for i in range(70):
        t = i / 69 * 3.6 * math.pi
        p = (x + math.cos(t) * r * i / 69, y + math.sin(t) * r * i / 69)
        c.line_to(*p) if i else c.move_to(*p)
    c.stroke()

def monolith(c, h, w, col, rng):
    top = 720 - h
    c.move_to(-w / 2, 760); c.curve_to(-w * 0.62, top + h * 0.4, -w * 0.55, top, 0, top)
    c.curve_to(w * 0.55, top, w * 0.5, top + h * 0.5, w * 0.6, 760); c.close_path()
    fill_stroke(c, col, 6, rgb(mix(col, '#000000', 0.6)))
    for i in range(int(h / 90)):
        spiral(c, rng.uniform(-w * 0.2, w * 0.2), top + 60 + i * 86, rng.uniform(w * 0.18, w * 0.3), mix(col, '#000000', 0.45), 7)

def pencil(c, h, w, col, lean):
    c.translate(0, 720); c.rotate(lean)
    poly(c, [(-w / 2, 0), (-w / 2, -h), (w / 2, -h), (w / 2, 0)], col, 6)
    c.rectangle(-w / 6, -h, w / 3, h); c.set_source_rgba(1, 1, 1, 0.14); c.fill()
    poly(c, [(-w / 2, -h), (0, -h - w * 1.3), (w / 2, -h)], '#e8b98a', 6)
    poly(c, [(-w / 6, -h - w * 0.87), (0, -h - w * 1.3), (w / 6, -h - w * 0.87)], '#2b1c22', 4)

def book(c, x, y, w, h, col):
    poly(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], col, 5, 1.5, int(x + y) & 999)
    for f in (0.14, 0.82):
        c.rectangle(x + w * f, y + 4, 8, h - 8); c.set_source_rgba(1, 0.85, 0.5, 0.5); c.fill()

def gear(c, x, y, r, col, teeth, line=6):
    pts = []
    for i in range(teeth * 4):
        a = math.tau * i / (teeth * 4)
        rr = r if i % 4 < 2 else r * 0.84
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    poly(c, pts, col, line)
    blob(c, x, y, r * 0.55, r * 0.55, mix(col, '#000000', 0.35), line)
    for i in range(6):
        a = math.tau * i / 6
        limb(c, [(x, y), (x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55)], r * 0.1, col)
    blob(c, x, y, r * 0.14, r * 0.14, col, line)

def far_layer(i, p, c, rng):
    col = p['far']
    for n in range(11):
        x = n * W / 11 + rng.uniform(-60, 60)
        def draw(c, n=n):
            r = random.Random(100 * i + n)
            if i == 0:
                monolith(c, r.uniform(380, 640), r.uniform(100, 170), col, r)
            elif i == 1:
                pencil(c, r.uniform(280, 520), r.uniform(50, 80), mix(col, r.choice(['#ffd45a', '#e2573f', '#5aa0a8']), 0.35), r.uniform(-0.16, 0.16)) if n % 2 else [book(c, -90 + k * 7, 640 - k * 58, 190, 54, mix(col, r.choice(['#3d6b63', '#c4533b', '#e0a84a']), 0.4)) for k in range(r.randint(2, 6))]
            elif i == 2:
                h, w = r.uniform(230, 480), r.uniform(120, 210)
                poly(c, [(-w / 2, 760), (-w / 2, 720 - h), (w / 2, 720 - h), (w / 2, 760)], col, 0)
                for yy in range(int(740 - h), 700, 34):
                    for xx in range(int(-w / 2) + 14, int(w / 2) - 16, 30):
                        if r.random() < 0.3:
                            c.set_source_rgba(*rgb(r.choice(['#ffd27a', '#38f2e0', '#ff7ad9']), 0.55)); c.rectangle(xx, yy, 11, 15); c.fill()
                if n % 3 == 0:
                    limb(c, [(0, 720 - h), (0, 650 - h)], 5, col)
            elif i == 3:
                y = r.uniform(230, 520); w = r.uniform(70, 150)
                c.move_to(-w, y); c.curve_to(-w * 0.5, y + w * 1.3, w * 0.3, y + w * 1.5, w, y); c.close_path(); fill_stroke(c, col, 0)
                blob(c, 0, y, w, w * 0.22, mix(col, '#ffffff', 0.25), 0)
                limb(c, [(0, y), (8, y - 40), (-4, y - 90)], 9, mix(col, '#000000', 0.2))
                for k in range(5):
                    blob(c, -4 + r.uniform(-40, 40), y - 100 + r.uniform(-25, 25), 34, 28, mix(col, '#ffc4d8', 0.4), 0)
            else:
                w = 190
                c.move_to(-w / 2, 760); c.line_to(-w / 2, 340); c.arc(0, 340, w / 2, math.pi, math.tau); c.line_to(w / 2, 760); c.close_path()
                fill_stroke(c, col, 8, rgb(mix(col, '#000000', 0.5)))
                for k in (0.34, 0.24):
                    c.arc(0, 340, w * k, 0, math.tau); c.set_source_rgba(*rgb('#ffd98a', 0.55)); c.set_line_width(5); c.stroke()
                if n % 2: gear(c, 0, r.uniform(120, 220), r.uniform(70, 120), mix(col, '#000000', 0.2), 12)
        wrap(c, x, draw)

def mid_layer(i, p, c, rng):
    col = p['mid']
    for n in range(14):
        x = n * W / 14 + rng.uniform(-40, 40)
        def draw(c, n=n):
            r = random.Random(500 * i + n)
            if i == 0:
                leaf_clump(c, 0, r.uniform(640, 700), r.uniform(100, 170), mix(col, '#3f8f68', r.random() * 0.5), r, p['accent'])
                if n % 3 == 0:
                    for k in (-1, 1): blob(c, k * 40, 590, 55, 55, mix(col, '#000000', 0.15), 5); spiral(c, k * 40, 590, 40, '#0b1d22', 5)
            elif i == 1:
                if n % 3 == 0:
                    y = 640
                    poly(c, [(-62, y - 130), (62, y - 130), (62, y), (-62, y)], mix(col, '#d94f43', 0.4), 5)
                    for k in range(12):
                        limb(c, [(-60, y - 118 + k * 10), (60, y - 112 + k * 10)], 4, mix('#d94f43', '#000000', 0.2))
                    for yy in (y - 142, y): blob(c, 0, yy, 84, 20, mix(col, '#e8b98a', 0.5), 5)
                elif n % 3 == 1:
                    rr = r.uniform(55, 90); blob(c, 0, 690 - rr, rr, rr, mix(col, r.choice(['#5aa0a8', '#e0a84a', '#8a4fa0']), 0.5), 6)
                    for k in range(4): blob(c, (-1) ** k * rr * 0.22, 690 - rr + (rr * 0.22 if k > 1 else -rr * 0.22), rr * 0.11, rr * 0.11, col, 4)
                else:
                    for k in range(r.randint(2, 4)): book(c, -110 + r.uniform(-20, 20), 650 - k * 46, 220, 44, mix(col, r.choice(['#3d6b63', '#c4533b', '#e0a84a']), 0.35))
            elif i == 2:
                h = r.uniform(90, 200)
                poly(c, [(-100, 760), (-100, 720 - h), (100, 720 - h), (100, 760)], col, 5)
                poly(c, [(-112, 720 - h), (112, 720 - h), (112, 738 - h), (-112, 738 - h)], mix(col, '#ff7ad9', 0.25), 4)
                if n % 3 == 0:
                    for sx in (-34, 34): limb(c, [(sx, 720 - h), (sx * 0.6, 660 - h)], 8, col)
                    poly(c, [(-48, 660 - h), (48, 660 - h), (44, 575 - h), (-44, 575 - h)], mix(col, '#000000', 0.2), 5)
                    poly(c, [(-54, 575 - h), (0, 545 - h), (54, 575 - h)], col, 5)
                if n % 3 == 1:
                    colr = r.choice(['#38f2e0', '#ff7ad9', '#ffd27a'])
                    c.rectangle(-70, 745 - h, 140, 52); c.set_source_rgba(*rgb(colr)); c.set_line_width(5); c.stroke()
                    c.select_font_face('DejaVu Sans', 0, 1); c.set_font_size(30)
                    word = r.choice(['NOODLES', 'INK CO', 'LATE POST', 'TEA 24H'])
                    c.set_font_size(24); e = c.text_extents(word); c.move_to(-e.width / 2, 780 - h); c.show_text(word)
            elif i == 3:
                y = r.uniform(600, 700)
                for k in range(8):
                    blob(c, r.uniform(-90, 90), y + r.uniform(-10, 50), r.uniform(45, 75), r.uniform(35, 55), mix(col, '#ffd3e0', r.uniform(0.15, 0.55)), 0)
                if n % 3 == 0:
                    limb(c, [(0, y), (30, y - 90), (0, y - 170)], 10, col)
                    for k in range(6): blob(c, math.cos(k) * 34, y - 170 + math.sin(k) * 34, 28, 16, mix(col, '#fff3a6', 0.45), 4, k)
                    blob(c, 0, y - 170, 20, 20, '#fff3a6', 4)
            else:
                if n % 2: gear(c, 0, r.uniform(620, 720), r.uniform(80, 150), mix(col, '#c98a2b', r.random() * 0.4), 14)
                else:
                    for k in (-46, 26):
                        poly(c, [(k, 760), (k, 500), (k + 30, 500), (k + 30, 760)], mix(col, '#c98a2b', 0.3), 5)
                        for yy in range(520, 700, 70): poly(c, [(k - 7, yy), (k + 37, yy), (k + 37, yy + 14), (k - 7, yy + 14)], '#8a6a2a', 4)
        wrap(c, x, draw)

def near_layer(i, p, c, rng):
    """Dark framing silhouettes hugging the bottom and top edges."""
    col = p['near']
    for n in range(20):
        x = n * W / 20 + rng.uniform(-40, 40)
        def draw(c, n=n):
            r = random.Random(900 * i + n)
            if i in (0, 3):
                for k in range(r.randint(3, 8)):
                    bx = r.uniform(-60, 60); limb(c, [(bx, 740), (bx + r.uniform(-30, 30), 690), (bx + r.uniform(-60, 60), r.uniform(640, 700))], r.uniform(7, 14), col)
                leaf_clump(c, 0, 735, r.uniform(40, 80), col, r)
                if n % 2:
                    h = r.uniform(30, 150) if i == 0 else r.uniform(10, 50)
                    poly(c, [(-70, -10), (70, -10), (20, h * 0.4), (0, h), (-24, h * 0.35)], col, 0, 4, n)
            elif i == 1:
                if n % 3 == 0: pencil(c, r.uniform(20, 70), 36, col, r.uniform(-0.6, 0.6))
                else: blob(c, 0, 745, r.uniform(60, 130), r.uniform(30, 55), col, 0)
                if n % 4 == 0: limb(c, [(0, -10), (r.uniform(-60, 60), 80), (0, r.uniform(60, 130))], 5, col); blob(c, 0, 110, 12, 12, col, 0)
            elif i == 2:
                poly(c, [(-70, 760), (-70, r.uniform(670, 710)), (70, r.uniform(670, 710)), (70, 760)], col, 0)
                if n % 3 == 0: limb(c, [(0, 700), (0, 620)], 6, col); limb(c, [(-24, 634), (24, 634)], 5, col)
                if n % 5 == 0: limb(c, [(-200, -5), (0, 80), (200, -5)], 4, col)
            else:
                gear(c, 0, 765 if n % 2 else -25, r.uniform(55, 100), col, 11, 0)
        wrap(c, x, draw)

def build(out):
    for i, p in enumerate(WORLDS):
        s, c = canvas(1280, 720)
        g = cairo.LinearGradient(0, 0, 0, 720)
        g.add_color_stop_rgb(0, *rgb(p['sky'][0])[:3]); g.add_color_stop_rgb(1, *rgb(p['sky'][1])[:3])
        c.set_source(g); c.paint()
        rng = random.Random(i)
        for _ in range(60):
            blob(c, rng.uniform(0, 1280), rng.uniform(0, 720), rng.uniform(50, 220), rng.uniform(30, 120), rgb(rng.choice([p['light'], p['sky'][0], p['far']]), 0.07), 0)
        mx, my = [(940, 150), (330, 190), (1000, 130), (880, 170), (640, 200)][i]
        for rr, a in ((230, 0.05), (160, 0.09), (110, 0.14)):
            blob(c, mx, my, rr, rr, rgb(p['light'], a), 0)
        blob(c, mx, my, 70, 70, rgb(p['light'], 0.9), 0)
        if i == 2: blob(c, mx + 26, my - 14, 58, 58, rgb('#2a1a52'), 0)
        if i in (2, 3):
            for _ in range(170):
                blob(c, rng.uniform(0, 1280), rng.uniform(0, 420), 1.6, 1.6, rgb('#ffffff', rng.uniform(0.2, 0.8)), 0)
        save(texture(to_image(s), 24, 9, i), f'{out}/w{i}_sky.webp')
        for name, fn, blur, haze in (('far', far_layer, 3.0, 0.42), ('mid', mid_layer, 0.8, 0.12), ('near', near_layer, 0, 0)):
            s, c = canvas(W, H)
            fn(i, p, c, random.Random(i * 7 + len(name)))
            im = to_image(s)
            if haze:
                a = np.asarray(im, np.float32).copy()
                fog = np.array(rgb(mix(p['sky'][1], p['light'], 0.2))[:3]) * 255
                t = (haze * np.linspace(0.55, 1.15, H))[:, None, None]
                a[..., :3] = a[..., :3] * (1 - t) + fog * t
                im = Image.fromarray(a.astype(np.uint8), 'RGBA')
            im = texture(im, 22, 9, i * 3 + len(name), wrap=True)
            if blur:
                wide = Image.new('RGBA', (W + 40, H))
                wide.paste(im.crop((W - 20, 0, W, H)), (0, 0)); wide.paste(im, (20, 0)); wide.paste(im.crop((0, 0, 20, H)), (W + 20, 0))
                im = wide.filter(ImageFilter.GaussianBlur(blur)).crop((20, 0, W + 20, H))
            save(im, f'{out}/w{i}_{name}.webp', 84)
