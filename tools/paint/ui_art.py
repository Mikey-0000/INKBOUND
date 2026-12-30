"""Book covers, the menu backdrop and the comic-panel backgrounds, painted in the Grove style."""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from scenery import *
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
G = os.path.join(ROOT, 'art', 'grove')
COV = os.path.join(ROOT, 'art', 'covers')

def draw(w, h, seed, fn):
    cv = Canvas(w, h, seed); fn(cv); return cv.image()

def layer(n):
    return Image.open(f'{G}/{n}.webp').convert('RGBA')

def scene(cx, cy):
    """The Grove as seen with the camera at (cx, cy)."""
    out = layer('sky').crop((0, 0, 1280, 720))
    for n, f in (('far', .15), ('mid', .35), ('near', .6)):
        im = layer(n)
        x, y = int(cx * f), int(cy * f)
        out.alpha_composite(im.crop((x, y, x + 1280, y + 720)))
    return out

def courier(anim, h):
    m = json.load(open(f'{ROOT}/art/courier/manifest.json'))
    a = m['anims'][anim]; fw, fh = m['frame']
    sheet = Image.open(f'{ROOT}/art/courier/{anim}.png').convert('RGBA')
    i = a['n'] // 2
    im = sheet.crop(((i % m['cols']) * fw, (i // m['cols']) * fh, (i % m['cols'] + 1) * fw, (i // m['cols'] + 1) * fh))
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)

def binding(out, seed, gold=(.93, .76, .42)):
    W, H = out.size
    cv = Canvas(W, H, seed); c = cv.c
    g = cairo.LinearGradient(0, 0, 28, 0)
    g.add_color_stop_rgba(0, .03, .02, .05, .85); g.add_color_stop_rgba(.65, .03, .02, .05, .2); g.add_color_stop_rgba(.8, 1, 1, 1, .2); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.rectangle(0, 0, 28, H); c.fill()
    c.rectangle(4, 4, W - 8, H - 8); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    for inset, lw in ((13, 2.5), (19, 1.0)):
        c.rectangle(inset, inset, W - inset * 2, H - inset * 2); c.set_source_rgba(*gold, .95); c.set_line_width(lw); c.stroke()
    for x, y, a in ((13, 13, 0), (W - 13, 13, 1), (W - 13, H - 13, 2), (13, H - 13, 3)):
        c.save(); c.translate(x, y); c.rotate(a * math.pi / 2)
        c.move_to(0, 26); c.curve_to(4, 8, 8, 4, 26, 0); c.curve_to(16, 10, 10, 16, 0, 26); c.set_source_rgb(*gold); c.fill(); c.restore()
    out.alpha_composite(cv.image())

def mode_cover(d):
    W, H = 256, 350
    pals = [('f6d98a', '8fbf8a', '2e6a52'), ('f2b65c', '3f8a80', '143a42'), ('9fb4c8', '3a4a78', '14152e'), ('f4e6c8', 'b8443a', '2a0f18')]
    top, mid, low = (rgb(h) for h in pals[d])
    def fn(cv):
        r = cv.r; c = cv.c
        cv.wash([(0, low, 1), (.2, mid, 1), (.55, top, 1), (1, low, 1)])
        for _ in range(420):
            cv.stroke(r.uniform(0, W), r.uniform(0, H), -1.0 + r.uniform(-.3, .3), r.uniform(12, 40), r.uniform(2, 7), r.choice([top, mid]), r.uniform(.1, .3))
        cv.glow(128, 170, 150, mix(top, (1, 1, .9), .5), .8 if d != 2 else .35)
        trunk = [(rgb('6a5640'), rgb('30262c'), rgb('e0b468')), (rgb('5a5048'), rgb('221e2c'), rgb('c89a52')), (rgb('39395a'), rgb('15142a'), rgb('8aa0c4')), (rgb('4a2830'), rgb('1c0c14'), rgb('d86a4a'))][d]
        for side, x in ((1, 30), (-1, 230)):
            lean = side * (14 + d * 14) if side > 0 else -(30 - d * 4)
            x += 0 if side > 0 else 6
            limb(cv, [(x, 370), (x + lean * 1.4, 260), (x - lean * .3, 170), (x + lean * 2.2, 90), (x + lean * 3.2, 40)], [46, 28, 22, 14 - d * 2, 3], *trunk, INK, .8, 1 if d < 2 else 2, 1 + d * .4, 2)
            twigs(cv, x + lean * 1.6, 120, -math.pi / 2 + side * .9, 46 + d * 6, trunk[0], 3, 3)
        if d < 2:
            for x, y in ((40, 70), (222, 88)):
                foliage(cv, x, y, 60, 30, [rgb('17403a'), rgb('2f6a4e'), rgb('a2b355')], size=8)
        if d == 0:
            house(cv, 190, 268, .85)
            mushroom(cv, 62, 278, 46, 30, rgb('c96a32'), rgb('7a4a30'), rgb('f0d9a8'), rgb('ffc060'), -6, INK)
        elif d == 1:
            village_tree(cv, 190, 290, .26)
            mushroom(cv, 64, 278, 66, 30, rgb('2f8a7c'), rgb('1c4a48'), rgb('d8e8c8'), rgb('9affd8'), 8, INK)
        elif d == 2:
            for _ in range(90):
                x, y = r.uniform(0, W), r.uniform(0, 260)
                cv.line([(x, y), (x - 9, y + 22)], (.82, .9, 1), 1.2, r.uniform(.25, .6))
            cv.line([(176, 66), (160, 112), (178, 112), (150, 176)], (1, .96, .7), 4)
        else:
            for _ in range(5):     # great red strokes across the page
                y = r.uniform(80, 250)
                cv.line([(r.uniform(10, 80), y + 40), (r.uniform(170, 250), y - 40)], rgb('e2402e'), r.uniform(3, 7), .75)
        ledge = [(20, 292), (90, 276), (168, 280), (240, 270)]
        earth(cv, ledge, 90, d + 3)
    out = gouache(draw(W, H, 40 + d, fn), 40 + d, .8).convert('RGBA')
    pose = courier(['wave', 'run', 'determined', 'determined'][d], [104, 108, 108, 112][d]) if os.path.exists(f'{ROOT}/art/courier/determined.png') else courier('wave' if d == 0 else 'run', 106)
    out.alpha_composite(pose, (128 - pose.width // 2, 286 - pose.height))
    binding(out, d, [(.98, .84, .5), (.93, .76, .42), (.72, .82, .95), (1, .55, .42)][d])
    out.save(f'{COV}/mode{d}.webp', quality=92)

def chapter_cover():
    out = scene(3650, 620).crop((330, 0, 887, 720)).resize((232, 300), Image.LANCZOS).convert('RGBA')
    pose = courier('run', 92)
    cv = Canvas(232, 300, 5); earth(cv, [(0, 250), (90, 238), (232, 246)], 60, 5)
    out.alpha_composite(cv.image())
    out.alpha_composite(pose, (60, 248 - pose.height))
    binding(out, 9)
    out.save(f'{COV}/cover0.png')

def intro():
    draw_save = lambda im, n: im.save(f'{G}/{n}.webp', quality=88, method=4)
    def sk(cv):
        sky(cv, cv.w * .66, cv.h * .3); shafts(cv, cv.w * .66, cv.h * .2)
    draw_save(gouache(draw(1400, 780, 11, sk), 1, .7), 'intro_sky')
    draw_save(gouache(haze(draw(1900, 720, 12, lambda cv: far_forest(cv, 470, 7)), rgb('c9b871'), .14), 2, .8), 'intro_far')
    draw_save(gouache(draw(2100, 720, 13, lambda cv: mid_forest(cv, 610, [1150], 8)), 3), 'intro_mid')
    draw_save(gouache(draw(620, 640, 14, lambda cv: village_tree(cv, 310, 590, .82)), 4), 'intro_tree')
    def ground(cv):
        earth(cv, [(0, 40), (140, 34), (320, 44), (520, 36), (700, 40)], 120, 17)
    draw_save(gouache(draw(700, 180, 17, ground), 5), 'intro_ground')

def build():
    os.makedirs(COV, exist_ok=True)
    scene(3650, 560).convert('RGB').save(f'{COV}/back0.webp', quality=86)
    for d in range(4):
        mode_cover(d)
    chapter_cover()
    intro()

if __name__ == '__main__':
    build()
