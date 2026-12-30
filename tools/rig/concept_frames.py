"""Every courier frame is one of the delivered drawings, placed on a common ground line. Nothing is
squashed, rotated or bounced. Run, sprint and walk play the 12 drawn frames; airborne states hold a drawn
airborne frame; standing states hold the model sheet. Run prep_run.py first, then this, then bake.py."""
import json, os, shutil
import numpy as np
from PIL import Image
from scipy import ndimage
import library
from import_frames import clear

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
W, H, FEET = 648, 494, (324, 456)
STAND = 392                                            # standing height on the canvas

def face_x(im):
    """The cream face, used to hold the head in the same place between drawings."""
    a = np.asarray(im).astype(int)[:int(im.height * .65)]
    cream = (a[..., 3] > 0) & (a[..., 0] > 230) & (a[..., 1] > 215) & (a[..., 2] > 170) & (a[..., 2] < 232)
    cream[:int(im.height * .2)] = False                       # not the pen nib
    return np.nonzero(cream)[1].mean()

def design():
    """The single approved design picture, used for every standing state."""
    c = np.array(clear(Image.open(f'{ROOT}/art_src/reference/nib_design.png').convert('RGBA')))
    lab, n = ndimage.label(c[..., 3] > 0)
    c[..., 3][lab != 1 + np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1)))] = 0
    im = Image.fromarray(c)
    return im.crop(im.getbbox())

strip = Image.open(f'{ROOT}/art_src/nib/run.png').convert('RGBA')
FW = strip.width // 12
RUN = [strip.crop((i * FW, 0, (i + 1) * FW, strip.height)) for i in range(12)]
RUN_SCALE = STAND / np.median([f.getbbox()[3] - f.getbbox()[1] for f in RUN])

def place(im, scale, anchor_x):
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    page = Image.new('RGBA', (W, H))
    page.paste(im, (round(FEET[0] - anchor_x * scale), FEET[1] - im.height))
    return page

side = design()
side_scale = STAND / side.height
# keep the face in the same place when he goes from standing to running
OFFSET = 30
run_anchor = np.mean([face_x(f) for f in RUN]) - OFFSET / RUN_SCALE
RUN_PAGES = [place(f, RUN_SCALE, run_anchor) for f in RUN]
SIDE = FRONT = place(side, side_scale, face_x(side) - OFFSET / side_scale)

def drawing(name):
    """The frame shown for a whole non-running animation."""
    if name in ('ascent', 'antic', 'bounce'):
        return RUN_PAGES[3]
    if name in ('apex', 'dash', 'glide', 'stomp'):
        return RUN_PAGES[4]
    if name in ('fall', 'skid'):
        return RUN_PAGES[10]
    return SIDE

if __name__ == '__main__':
    out = os.path.join(ROOT, 'art_src', 'courier')
    shutil.rmtree(out, ignore_errors=True)
    for name, a in library.A.items():
        os.makedirs(os.path.join(out, name))
        if name in ('run', 'sprint', 'walk'):
            frames, fps = RUN_PAGES, dict(run=18, sprint=21, walk=11)[name]
        else:
            frames, fps = [drawing(name)] * a.n, a.fps
        for i, f in enumerate(frames):
            f.save(os.path.join(out, name, f'{i:02d}.png'))
        json.dump(dict(fps=fps), open(os.path.join(out, name, 'meta.json'), 'w'))
    print(len(library.A), 'animations written')
