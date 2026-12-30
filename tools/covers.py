"""Chapter covers, composed from each world's art."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'styles'))
from common import *
import json

CW, CH = 232, 300

def img(w, n):
    for ext in ('png', 'webp'):
        p = f'../art/w{w}/{n}.{ext}'
        if os.path.exists(p):
            return Image.open(p).convert('RGBA')
    raise FileNotFoundError(n)

def fit(im, h, nearest=False):
    im = im.crop(im.getbbox())
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.NEAREST if nearest else Image.LANCZOS)

def cover(w):
    out = Image.new('RGBA', (CW, CH))
    sx, mx = [700, 640, 690, 0, 700][w], [300, 40, 500, 1100, 200][w]
    out.alpha_composite(img(w, 'sky').crop((sx, 0, sx + 500, 647)).resize((CW, CH), Image.LANCZOS))
    for n, x in (('far', mx), ('mid', mx + 200)):
        out.alpha_composite(img(w, n).crop((x, 120, x + 520, 720)).resize((CW, 268), Image.LANCZOS), (0, 32))
    px = w == 1
    boss = fit(img(w, 'boss_attack'), 138, px)
    out.alpha_composite(boss, ((CW - boss.width) // 2 + 22, 66))
    s = img(w, 's0').crop((10, 6, 10 + CW + 8, 100))
    out.alpha_composite(s, (-4, 226))
    if w == 0:   # a drawing from the courier's wave
        m = json.load(open('../art/courier/manifest.json'))
        i, (fw, fh) = m['anims']['wave']['n'] // 2, m['frame']
        sheet = Image.open('../art/courier/wave.png').convert('RGBA')
        x, y = (i % m['cols']) * fw, (i // m['cols']) * fh
        hero = fit(sheet.crop((x, y, x + fw, y + fh)), 100)
    else:
        hero = fit(img(w, 'hero_victory3'), 96, px)
    out.alpha_composite(hero, (14, 238 - hero.height + 4))
    # binding and ink border
    s, c = canvas(CW, CH)
    g = cairo.LinearGradient(0, 0, 26, 0); g.add_color_stop_rgba(0, .05, .02, .05, .75); g.add_color_stop_rgba(.6, .05, .02, .05, .15); g.add_color_stop_rgba(.75, 1, 1, 1, .18); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.rectangle(0, 0, 26, CH); c.fill()
    wobble_path(c, [(3, 3), (CW - 4, 4), (CW - 3, CH - 4), (4, CH - 3)], 1.6, w, True, 30)
    c.set_source_rgb(.08, .05, .08); c.set_line_width(7); c.stroke()
    c.rectangle(11, 11, CW - 22, CH - 22); c.set_source_rgba(1, .95, .82, .7); c.set_line_width(2); c.stroke()
    out.alpha_composite(to_image(s))
    out.save(f'../art/covers/cover{w}.png')

def build():
    os.makedirs('../art/covers', exist_ok=True)
    for w in range(1, 5):      # chapter 1 is tools/paint/ui_art.py
        cover(w)

if __name__ == '__main__':
    build()
