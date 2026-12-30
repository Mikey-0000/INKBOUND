"""Stand-in animation from the three concept poses: every frame is the original artwork, moved and
squashed about the feet. Writes art_src/courier/<anim>/<NN>.png, which bake.py uses instead of its own
drawing. Replace these with real drawn frames as they arrive."""
import math, os, shutil
from PIL import Image
import concept_cut, library

ROOT = concept_cut.ROOT
W, H, FEET = 648, 494, (324, 456)
S = 370 / 748                                   # one scale for all poses, so proportions never change
BODY_X = [330, 910, 1520]                       # torso centre of each pose on the sheet
STAND, RUN, LETTER = 0, 1, 2

art = []
for k, p in enumerate(concept_cut.cut()):
    im = p.resize((round(p.width * S), round(p.height * S)), Image.LANCZOS)
    art.append((im, (BODY_X[k] - concept_cut.BOXES[k][0]) * S))

def frame(pose, sx=1.0, sy=1.0, rot=0.0, dx=0.0, dy=0.0):
    im, cx = art[pose]
    im2 = im.resize((max(1, round(im.width * sx)), max(1, round(im.height * sy))), Image.BICUBIC)
    page = Image.new('RGBA', (W, H))
    page.paste(im2, (round(FEET[0] - cx * sx + dx), round(FEET[1] - im2.height + dy)))
    if rot:
        page = page.rotate(rot, Image.BICUBIC, center=(FEET[0] + dx, FEET[1] - 150 + dy))
    return page

def move(name, t):
    """t runs 0..1 through the animation."""
    w, ease = math.sin(t * math.tau), (1 - t) ** 2
    if name in ('run', 'sprint'):
        b = abs(math.sin(t * math.tau))
        return dict(pose=RUN, dy=-16 * b, rot=(-4 if name == 'sprint' else 0) + 2 * w, sy=1 + .03 * (b - .5), sx=1 - .02 * (b - .5))
    if name == 'walk':
        b = abs(math.sin(t * math.tau))
        return dict(pose=LETTER, dy=-9 * b, rot=1.5 * w)
    if name == 'start':
        return dict(pose=RUN, rot=8 * ease, sy=1 - .06 * ease)
    if name == 'dash':
        return dict(pose=RUN, rot=-10, sx=1.08, sy=.93)
    if name == 'ascent':
        return dict(pose=RUN, rot=12, sy=1.04, sx=.97)
    if name == 'apex':
        return dict(pose=RUN, rot=4, dy=-3 * math.sin(t * math.pi))
    if name in ('fall', 'glide'):
        return dict(pose=RUN, rot=(-8 if name == 'fall' else -2) + 2 * w, sy=1 + .015 * w)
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
