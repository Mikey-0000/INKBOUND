"""Draws Fold, the folded-letter courier, into every sprite the game uses.

  python3 tools/fold/build.py      (needs Pillow; run from the repo root)

Replaces art/courier, art/cine and art/w*/hero_*.png. Frame sizes and anchors
are unchanged, so the game code reads them as before."""
import json, math, os, sys
from multiprocessing import Pool
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
import paper_fold as P

TALL = 100.0 / 304.0          # screen pixels per drawing unit in play
GROUND = 320.0
S, C = math.sin, math.cos
TAU = 2 * math.pi

def lerp(a, b, t): return a + (b - a) * t
def clamp(t): return max(0.0, min(1.0, t))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)

def ik(hip, an, l1=50, l2=46):
    dx, dy = an[0] - hip[0], an[1] - hip[1]
    d = max(8.0, min(math.hypot(dx, dy), l1 + l2 - .5))
    a = math.atan2(dy, dx)
    b = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    return (hip[0] + l1 * C(a + b), hip[1] + l1 * S(a + b))

def ribbon(mode, t=0.0):
    if mode == 'hang':
        sway = 4 * S(TAU * t)
        return [(0, 6), (16, 18), (27 + sway * .3, 40), (40 + sway * .6, 54), (48 + sway, 78)]
    if mode == 'up':
        return [(0, 6), (20, -8), (34 + 3 * S(TAU * t), -32), (50, -48), (58 + 4 * S(TAU * t), -74)]
    return [(29 * k, 4 + (2 + 3.2 * k) * S(TAU * 2 * t - k * 1.5)) for k in range(5)]

def body(dy=0.0, lean=0.0, tilt=0.0, feet=((140, 298), (166, 298)), toes=(150, 165),
         arms=((104, 92), (68, 80)), rib='hang', t=0.0, **more):
    """feet: ankle of the near and far leg. toes: screen angle of each foot.
    arms: (upper, fore) angles for near and far arm; 90 is down, 180 forward."""
    hip = (150, 214 + dy)
    def U(x, y):
        ox, oy = x - 150, y - 218
        return (hip[0] + ox * C(lean) - oy * S(lean), hip[1] + ox * S(lean) + oy * C(lean))
    p = dict(hip=hip, lean=lean, tilt=tilt, rib=ribbon(rib, t), **more)
    for i, off in enumerate(((-7, 0), (10, 3))):
        an = feet[i]
        ang = math.radians(toes[i])
        p['an%d' % i] = an
        p['toe%d' % i] = (an[0] + 30 * C(ang), an[1] + 30 * S(ang))
        p['kn%d' % i] = ik((hip[0] + off[0], hip[1] + off[1]), an)
    for i, sh in enumerate((U(126, 134), U(168, 134))):
        a1, a2 = (math.radians(v) for v in arms[i])
        el = (sh[0] + 40 * C(a1), sh[1] + 40 * S(a1))
        wr = (el[0] + 36 * C(a2), el[1] + 36 * S(a2))
        p['el%d' % i], p['wr%d' % i] = el, wr
        p['tip%d' % i] = (wr[0] + 24 * C(a2), wr[1] + 24 * S(a2))
    return p

def gait(u, stride, lift):
    if u < .4:
        k = u / .4
        return (150 - stride / 2 + stride * k, 298), 158 - 90 * max(0, k - .6) / .4
    k = (u - .4) / .6
    x = 150 + stride / 2 - stride * ease(k) + 24 * S(math.pi * k) * (1 - k)
    return (x, 298 - lift * S(math.pi * k ** .8)), lerp(110, 160, ease(k))

def running(u, stride=112, lift=64, lean=-.32, swing=54, bob=9):
    a, ta = gait(u % 1, stride, lift)
    b, tb = gait((u + .5) % 1, stride, lift)
    arms = []
    for ph in (.5, 0):
        sw = C(TAU * (u + ph))
        a1 = 90 + swing * sw
        arms.append((a1, a1 + 32 + 28 * max(0, sw)))
    return body(dy=-bob * abs(S(TAU * (u - .05))), lean=lean, tilt=.04 * S(2 * TAU * u),
                feet=(a, b), toes=(ta, tb), arms=arms, rib='flow', t=u)

def crouch(k, **kw):
    """k: 0 standing, 1 deep crouch."""
    return body(dy=42 * k, lean=-.3 * k, feet=((126, 298), (176, 298)),
                arms=((104 + 46 * k, 92 + 90 * k), (68 - 30 * k, 80 - 50 * k)), **kw)

def stand(u, **kw):
    b = S(TAU * u)
    return body(dy=2.5 * b, arms=((104 + 3 * b, 92), (70 - 3 * b, 82)), t=u, **kw)

def jump(k=0.0, t=0.0):
    return body(dy=-6, tilt=.1, feet=((122, 268 - 8 * k), (188, 284 - 6 * k)), toes=(128, 80),
                arms=((200, 250 + 10 * k), (-28, -62 - 10 * k)), rib='hang', t=t)

def apex(t=0.0):
    w = 6 * S(TAU * t)
    return body(dy=-4, tilt=.04, feet=((164, 296), (212, 236)), toes=(96, 18),
                arms=((188 + w, 250 + w), (28, 30 - w)), rib='flow', t=t)

def fall(t):
    w = 8 * S(TAU * t)
    return body(dy=-4, lean=.08, tilt=-.08, feet=((130, 286), (180, 270)), toes=(108, 80),
                arms=((216 + w, 252), (-36 - w, -72)), rib='up', t=t)

def pose(anim, i, n):
    """The drawing for frame i of n of an animation. Returns (kind, pose)."""
    u = i / n
    k = i / max(1, n - 1)
    if anim == 'idle': return 'fig', stand(u)
    if anim == 'idle_blink': return 'fig', stand(0, blink=i in (1, 2, 3))
    if anim == 'idle_look': return 'fig', stand(k, tilt=.2 * S(TAU * k))
    if anim == 'idle_tap':
        p = stand(0); lift = 14 * max(0, S(TAU * u * 2))
        p['toe0'] = (p['toe0'][0] - 2, p['toe0'][1] - lift); return 'fig', p
    if anim in ('idle_stretch', 'idle_yawn'):
        a = ease(S(math.pi * k) * 1.4)
        return 'fig', body(dy=-6 * a, lean=.1 * a, tilt=.22 * a if anim == 'idle_yawn' else .08 * a,
                           arms=((lerp(104, 232, a), lerp(92, 262, a)), (lerp(68, -52, a), lerp(80, -82, a))),
                           blink=anim == 'idle_yawn' and a > .7)
    if anim == 'surprise':
        a = ease(min(1, i / 3))
        return 'fig', body(dy=-14 * S(math.pi * k), tilt=.18 * a, feet=((136, 298 - 12 * S(math.pi * k)), (170, 298 - 12 * S(math.pi * k))),
                           arms=((lerp(104, 196, a), lerp(92, 240, a)), (lerp(68, -16, a), lerp(80, -60, a))), rib='up' if a > .5 else 'hang')
    if anim == 'wave':
        return 'fig', body(dy=2 * S(TAU * u), tilt=.06, arms=((196, 262 + 26 * S(TAU * u * 2)), (68, 80)), t=u)
    if anim == 'walk': return 'fig', running(u, stride=70, lift=26, lean=-.08, swing=26, bob=4)
    if anim == 'run': return 'fig', running(u)
    if anim == 'sprint': return 'fig', running(u, stride=130, lift=74, lean=-.52, swing=72, bob=11)
    if anim == 'start': return 'fig', running(.1 + u * .35, stride=60 + 50 * k, lift=20 + 40 * k, lean=-.45 * (1 - .4 * k))
    if anim == 'skid':
        return 'fig', body(dy=20, lean=.3, tilt=-.1, feet=((96, 296), (164, 298)), toes=(196, 160),
                           arms=((150 + 6 * S(TAU * u * 3), 170), (12, -20)), rib='up', t=u)
    if anim == 'turn': return 'squash', (running(.2, stride=50, lift=20, lean=-.1), max(.25, abs(C(math.pi * k))))
    if anim == 'antic': return 'fig', crouch(.5 + .3 * k)
    if anim == 'ascent': return 'fig', jump(k, u)
    if anim == 'apex': return 'fig', apex(u)
    if anim == 'fall': return 'fig', fall(u)
    if anim == 'land': return 'fig', crouch(.85 * (1 - ease(k)))
    if anim == 'land_hard': return 'fig', crouch(1.1 * (1 - ease(clamp((k - .3) / .7))), blink=k < .35)
    if anim == 'stomp': return ('env', (i, n))
    if anim == 'bounce':
        return 'fig', jump(1 - k, u) if i > 1 else crouch(.6 - .3 * i)
    if anim == 'wall':
        w = 3 * S(TAU * u)
        return 'fig', body(dy=6 + w, lean=.06, feet=((112, 268 + w), (126, 236 + w)), toes=(200, 205),
                           arms=((206, 232), (176, 214)), rib='up', t=u)
    if anim == 'dash': return 'dart', (i, n)
    if anim == 'glide':
        flap = 10 * S(TAU * u)
        p = body(dy=-2, lean=-.42, tilt=.22, feet=((214, 262 + flap * .3), (230, 244 + flap * .3)), toes=(20, 8), rib='flow', t=u, wings=True)
        p.update(el0=(74, 152 + flap), wr0=(36, 134 + flap * 2), el1=(196, 98 + flap), wr1=(234, 70 + flap * 2))
        return 'fig', p
    if anim == 'ride':
        b = S(TAU * u)
        return 'fig', body(dy=14 + 4 * b, lean=-.1, feet=((122, 298), (182, 298)), arms=((150 + 6 * b, 130), (30 - 6 * b, 46)), rib='flow', t=u)
    if anim == 'celebrate':
        if i < 5: return 'fig', crouch(S(math.pi * i / 8))
        if i < 18:
            h = S(math.pi * (i - 5) / 13)
            p = apex(u); return 'lift', (p, 46 * h)
        return 'fig', body(dy=2 * S(TAU * i / 8), tilt=.14, arms=((206, 254 + 14 * S(TAU * i / 8)), (-30, -70 - 14 * S(TAU * i / 8))), t=i / 8, letter=True)
    if anim == 'hurt':
        a = S(math.pi * min(1, k * 1.3))
        return 'fig', body(dy=4, lean=.45 * a, tilt=-.3 * a, feet=((112, 290), (170, 298)), toes=(190, 150),
                           arms=((190, 150), (10, 40)), rib='up', blink=True)
    if anim == 'recover': return 'fig', crouch(1.1 * (1 - ease(clamp((k - .25) / .6))), tilt=.12 * S(TAU * k * 2))
    if anim == 'read_letter':
        return 'fig', body(dy=4, tilt=-.22 + .02 * S(TAU * u), arms=((128, 196), (112, 170)), letter=True, t=u)
    if anim == 'determined':
        a = ease(min(1, i / 6))
        return 'fig', body(dy=10 * a, lean=-.18 * a, tilt=-.1 * a, feet=((124, 298), (178, 298)),
                           arms=((lerp(104, 130, a), lerp(92, 196, a)), (lerp(68, 30, a), lerp(80, 56, a))), rib='flow', t=u)
    raise KeyError(anim)

CANVAS_W = P.W * P.K

def outline(im, px):
    """A dark ink edge so the pale paper reads against pale scenery."""
    a = im.getchannel('A')
    grown = a.filter(ImageFilter.MaxFilter(2 * px + 1)).filter(ImageFilter.GaussianBlur(.6))
    base = Image.new('RGBA', im.size, (28, 20, 34, 255)); base.putalpha(grown)
    base.alpha_composite(im)
    return base

def render(kind, p):
    """Drawn facing left on the big canvas."""
    if kind == 'dart':
        i, n = p
        im = shift(P.dart().im, -30, 0)
        if i == 0: im = squash(im, .8)
        return im
    if kind == 'env':
        i, n = p
        im = P.envelope().im
        g = (P.OFF + 162) * P.K, (P.OFF + GROUND) * P.K
        sc = .66 + .05 * S(math.pi * i / n)
        small = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        out = Image.new('RGBA', im.size)
        out.paste(small, (int((P.OFF + 150) * P.K - (P.OFF + 162) * P.K * sc), int(g[1] - g[1] * sc)))
        return out
    if kind == 'squash':
        fig, w = p
        return squash(P.figure(fig).im, w)
    if kind == 'lift':
        fig, up = p
        return shift(P.figure(fig).im, 0, -up)
    f = P.figure(p)
    if p.get('letter'):
        x, y = p['wr0'][0] - 12, p['wr0'][1] - 6
        f.flat([(x - 26, y - 20), (x + 18, y - 24), (x + 22, y + 8), (x - 22, y + 12)], (252, 244, 218))
        f.flat([(x - 26, y - 20), (x - 2, y - 4), (x + 18, y - 24)], (236, 224, 190))
        f.flat([(x - 6, y - 9), (x + 2, y - 10), (x + 4, y - 2), (x - 4, y - 1)], (176, 14, 28))
    return f.im

def shift(im, dx, dy):
    out = Image.new('RGBA', im.size)
    out.paste(im, (int(dx * P.K), int(dy * P.K)))
    return out

def squash(im, w):
    cx = (P.OFF + 150) * P.K
    nw = max(1, int(im.width * w))
    out = Image.new('RGBA', im.size)
    out.paste(im.resize((nw, im.height), Image.LANCZOS), (int(cx - cx * w), 0))
    return out

def place(im, size, anchor, per_unit, edge):
    """Scale to sprite pixels, turn to face right and stand on the anchor."""
    k = per_unit / P.K
    small = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    small = small.transpose(Image.FLIP_LEFT_RIGHT)
    gx = small.width - (P.OFF + 150) * per_unit
    gy = (P.OFF + GROUND) * per_unit
    out = Image.new('RGBA', size)
    out.paste(small, (round(anchor[0] - gx), round(anchor[1] - gy)))
    return outline(out, edge)

def sheets(job):
    folder, anim = job
    m = json.load(open(f'{ROOT}/art/{folder}/manifest.json'))
    fw, fh = m['frame']; cols = m['cols']; n = m['anims'][anim]['n']
    per = TALL / (0.43 / m['scale'])
    rows = math.ceil(n / cols)
    out = Image.new('RGBA', (cols * fw, rows * fh))
    for i in range(n):
        im = place(render(*pose(anim, i, n)), (fw, fh), m['anchor'], per, 2 if folder == 'cine' else 1)
        out.paste(im, (i % cols * fw, i // cols * fh))
    out.save(f'{ROOT}/art/{folder}/{anim}.png', optimize=True)
    return f'{folder}/{anim}'

# chapters 2-5: one picture per named frame
NAMES = {'idle': ('idle', 8), 'start': ('start', 2), 'run': ('run', 12), 'turn': ('turn', 2), 'skid': ('skid', 3),
         'antic': ('antic', 1), 'jump': ('ascent', 3), 'apex': ('apex', 2), 'fall': ('fall', 3), 'land': ('land', 4),
         'wall': ('wall', 3), 'dash': ('dash', 3), 'glide': ('glide', 4), 'hurt': ('hurt', 3), 'victory': ('celebrate', 8),
         'ride': ('ride', 4)}
SPRITES = {1: ((240, 210), (120, 192), TALL), 2: ((420, 360), (230, 330), TALL / .43),
           3: ((420, 360), (230, 330), TALL / .43), 4: ((420, 360), (230, 330), TALL / .43)}

def frame_of(key):
    if key == 'idle8': return pose('idle_blink', 2, 5)
    name = key.rstrip('0123456789')
    i = int(key[len(name):])
    anim, n = NAMES[name]
    if name == 'victory':       # ends arms up, holding the letter
        i, n = [2, 4, 8, 12, 15, 20, 24, 28][i], 34
    return pose(anim, i, n)

def hero(key):
    im = render(*frame_of(key))
    for w, (size, anchor, per) in SPRITES.items():
        place(im, size, anchor, per, 1 if w == 1 else 2).save(f'{ROOT}/art/w{w}/hero_{key}.png', optimize=True)
    return key

if __name__ == '__main__':
    jobs = [(f, a) for f in ('courier', 'cine') for a in json.load(open(f'{ROOT}/art/{f}/manifest.json'))['anims']]
    with Pool(os.cpu_count()) as pool:
        print(len(pool.map(sheets, jobs, chunksize=1)), 'sheets')
        print(len(pool.map(hero, list(json.load(open(f'{ROOT}/art/anchors.json'))), chunksize=2)), 'poses x 4 chapters')
