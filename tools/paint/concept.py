"""Concept frame for the Forgotten Grove, built from the same kit as the level."""
import sys
from kit import *
from scenery import *

W, H = 1280, 720
def layer(fn, seed):
    cv = Canvas(W, H, seed); fn(cv); return cv.image()

base = gouache(layer(lambda cv: (sky(cv, 760, 250), shafts(cv, 760, 180)), 1), 1, .7)
far = layer(lambda cv: far_forest(cv, 500), 2).filter(ImageFilter.GaussianBlur(1.6))
base.alpha_composite(gouache(haze(far, rgb('c9b871'), .14), 2, .8))
mid = layer(lambda cv: mid_forest(cv, 610, [930]), 7)
base.alpha_composite(gouache(haze(mid, rgb('6f9a86'), .08), 3))

def front(cv):
    brown, dark, light = rgb('6b463c'), rgb('2c1c30'), rgb('e09a50')
    # ground bank and roots
    ground = spline([(-20, 640), (220, 610), (420, 640), (640, 632), (900, 590), (1100, 612), (1300, 580)], 14)
    cv.fill(ground + [(1300, 740), (-20, 740)], rgb('1f2430'))
    grass(cv, 0, 1280, lambda x: float(np.interp(x, [p[0] for p in ground], [p[1] for p in ground])), [rgb('2f6a48'), rgb('5f9a4c'), rgb('b5bd54')], .9, (8, 24))
    limb(cv, [(-60, 120), (90, 260), (40, 430), (130, 610), (60, 760)], [170, 120, 130, 190, 260], brown, dark, light, INK, 1.2, 3, 1.3, 3)
    limb(cv, [(70, 300), (220, 200), (430, 230), (560, 150), (700, 130)], [80, 60, 40, 24, 5], brown, dark, light, INK, 1, 1)
    limb(cv, [(120, 600), (320, 560), (430, 640), (600, 700)], [90, 60, 40, 12], brown, dark, light, INK, 1, 1)
    limb(cv, [(1340, -20), (1180, 150), (1240, 320), (1160, 480), (1230, 640), (1340, 740)], [130, 110, 96, 120, 180, 240], brown, dark, light, INK, 1.1, 3, 1.2, 3)
    limb(cv, [(1200, 250), (1060, 190), (900, 110), (760, -20)], [70, 46, 30, 14], brown, dark, light, INK, .9)
    limb(cv, [(330, 505), (470, 470), (620, 478), (760, 440)], [44, 36, 28, 8], brown, dark, rgb('f0b860'), INK, 1)
    grass(cv, 340, 740, lambda x: float(np.interp(x, [330, 470, 620, 760], [486, 454, 466, 436])), [rgb('4d8a48'), rgb('c2c456')], .5, (5, 14))
    twigs(cv, 560, 150, 1.4, 110, rgb('c98a58'), 4, 4)
    for x, y, rx, ry in ((40, 70, 260, 120), (330, 30, 280, 90), (1220, 40, 250, 130), (980, -10, 230, 80)):
        foliage(cv, x, y, rx, ry, [rgb('0c2229'), rgb('17403c'), rgb('2f6a4c'), rgb('a9a840')], size=15)
    for x, y, h, rad in ((250, 618, 92, 46), (305, 626, 52, 27), (1060, 610, 130, 58), (1120, 618, 70, 32)):
        mushroom(cv, x, y, h, rad, rgb('d4702c'), rgb('6e3340'), rgb('f2d9a2'), rgb('ffb84a'), 8, INK)
    for x in (180, 390, 880, 1000, 1180):
        fern(cv, x, float(np.interp(x, [p[0] for p in ground], [p[1] for p in ground])) + 8, cv.r.uniform(60, 110), rgb('245a46'), rgb('5c9a52'))
    for x, y in ((520, 650), (760, 640), (820, 660)):
        rock(cv, x, y, cv.r.uniform(30, 60), cv.r.uniform(16, 28), rgb('566066'), rgb('26303e'), rgb('b8ae80'), INK)
    for _ in range(46):
        x, y = cv.r.uniform(60, 1220), cv.r.uniform(200, 640)
        cv.glow(x, y, 9, rgb('fff2a8'), .8); cv.c.arc(x, y, 1.5, 0, TAU); cv.c.set_source_rgb(1, .97, .75); cv.c.fill()

base.alpha_composite(gouache(layer(front, 11), 5))
# vignette
a = np.asarray(base, np.float32)
yy, xx = np.mgrid[0:H, 0:W]
v = 1 - np.clip(np.hypot((xx - 700) / 900, (yy - 330) / 560) - .45, 0, 1) * .55
a = a.copy(); a[..., :3] *= v[..., None]
out = Image.fromarray(a.astype(np.uint8), 'RGBA')
# the courier, for scale
import json
m = json.load(open('../../art/courier/manifest.json'))
fw, fh = m['frame']
hero = Image.open('../../art/courier/idle.png').crop((0, 0, fw, fh))
k = .43 / m['scale']
hero = hero.resize((int(fw * k), int(fh * k)), Image.LANCZOS)
out.alpha_composite(hero, (int(520 - m['anchor'][0] * k), int(462 - m['anchor'][1] * k)))
out.convert('RGB').save(sys.argv[1], quality=93)
