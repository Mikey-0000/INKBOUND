"""Stand-in animation from the three concept poses: every frame is the original artwork, moved and
squashed about the feet. Writes art_src/courier/<anim>/<NN>.png, which bake.py uses instead of its own
drawing. Replace these with real drawn frames as they arrive."""
import math, os, shutil
from PIL import Image, ImageFilter
import concept_cut, concept_rig, library

ROOT = concept_cut.ROOT
W, H, FEET = 648, 494, (324, 456)
S = 430 / 748                                   # one scale for all poses, so proportions never change
BODY_X = [330, 910, 1520]                       # torso centre of each pose on the sheet
STAND, RUN, LETTER = 0, 1, 2

art = []
for k, p in enumerate(concept_cut.cut()):
    im = p.resize((round(p.width * S), round(p.height * S)), Image.LANCZOS)
    art.append((im, (BODY_X[k] - concept_cut.BOXES[k][0]) * S))

RIG = concept_rig.Rig(concept_cut.cut()[1])

def frame(pose, sx=1.0, sy=1.0, rot=0.0, dx=0.0, dy=0.0, legs=None):
    im, cx = art[pose]
    if legs:
        # rigged: legs = (near, far, cape phase); stand the lowest boot on the ground
        fig, low = RIG.pose(legs[0], legs[1], legs[2])
        pad = concept_rig.PAD
        fig = fig.crop((0, 0, fig.width, low + pad))
        im = fig.resize((round(fig.width * S), round(fig.height * S)), Image.LANCZOS)
        cx = (BODY_X[RUN] - concept_cut.BOXES[RUN][0] + pad) * S
    im2 = im.resize((max(1, round(im.width * sx)), max(1, round(im.height * sy))), Image.BICUBIC)
    page = Image.new('RGBA', (W, H))
    page.paste(im2, (round(FEET[0] - cx * sx + dx), round(FEET[1] - im2.height + dy)))
    if rot:
        page = page.rotate(rot, Image.BICUBIC, center=(FEET[0] + dx, FEET[1] - 150 + dy))
    return ink(page)

def ink(page):
    """A bold cartoon outline round the whole figure."""
    line = Image.new('RGBA', page.size, (38, 18, 22, 0))
    line.putalpha(page.getchannel('A').filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(.6)))
    line.alpha_composite(page)
    return line

def move(name, t):
    """t runs 0..1 through the animation."""
    w, ease = math.sin(t * math.tau), (1 - t) ** 2
    cyc = concept_rig.cycle
    if name in ('run', 'sprint'):
        flight = max(0.0, math.sin(t * math.tau * 2 - math.pi / 2))
        hop = math.cos(t * math.tau * 2 - math.pi)
        return dict(pose=RUN, legs=(cyc(t), cyc(t + .5), t * math.tau * 2), dy=-30 * flight, rot=-5 if name == 'sprint' else 0, sy=1 + .06 * hop, sx=1 - .045 * hop)
    if name == 'walk':
        n, f = cyc(t), cyc(t + .5)
        small = lambda p: (p[0] * .55, p[1] * .4)
        return dict(pose=RUN, legs=(small(n), small(f), t * math.tau), rot=5, dy=-5 * abs(w))
    if name == 'ascent':
        return dict(pose=RUN, legs=((55, 95), (-30, 30), t * math.tau), rot=8, dy=-8)
    if name == 'apex':
        return dict(pose=RUN, legs=((45, 85), (5, 70), t * math.tau), dy=-10)
    if name in ('fall', 'glide'):
        return dict(pose=RUN, legs=((24, 30), (-18, 48), t * math.tau * 2), rot=-6 + 2 * w)
    if name == 'start':
        return dict(pose=RUN, rot=8 * ease, sy=1 - .06 * ease)
    if name == 'dash':
        return dict(pose=RUN, rot=-10, sx=1.08, sy=.93)
    if name == 'skid':
        return dict(pose=RUN, rot=18)
    if name in ('stomp', 'bounce'):
        return dict(pose=RUN, sy=1 - .14 * ease, sx=1 + .1 * ease, rot=-5)
    if name in ('wave', 'read_letter'):
        return dict(pose=LETTER, sy=1 + .012 * w, rot=1.5 * w)
    if name == 'celebrate':
        b = abs(math.sin(t * math.tau * 2))
        return dict(pose=LETTER, dy=-34 * b, sy=1 + .05 * b, rot=3 * w)
    if name in ('land', 'land_hard'):
        k = (.14 if name == 'land' else .24) * ease
        return dict(pose=STAND, sy=1 - k, sx=1 + k * .7)
    if name in ('antic', 'recover'):
        k = .1 * math.sin(t * math.pi)
        return dict(pose=STAND, sy=1 - k, sx=1 + k * .6)
    if name == 'hurt':
        return dict(pose=STAND, rot=16 * (1 - t), dx=-18 * (1 - t))
    if name == 'surprise':
        k = math.sin(min(1, t * 2) * math.pi)
        return dict(pose=STAND, sy=1 + .07 * k, sx=1 - .04 * k, dy=-30 * k)
    if name == 'wall':
        return dict(pose=STAND, rot=-6)
    return dict(pose=STAND, sy=1 + .014 * w, sx=1 - .008 * w)          # idles: breathing

out = os.path.join(ROOT, 'art_src', 'courier')
shutil.rmtree(out, ignore_errors=True)
for name, a in library.A.items():
    os.makedirs(os.path.join(out, name))
    for i in range(a.n):
        frame(**move(name, i / max(1, a.n))).save(os.path.join(out, name, f'{i:02d}.png'))
print(len(library.A), 'animations written')
