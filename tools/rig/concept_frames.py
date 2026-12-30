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
STAND = 372                                            # standing height on the canvas

def beret_x(im):
    a = np.asarray(im)[:im.height // 2]
    purple = (a[..., 3] > 0) & (a[..., 2].astype(int) > a[..., 1] + 6) & (a[..., 0] < 140)
    return np.nonzero(purple)[1].mean()

def figure(box):
    sheet = Image.open(f'{ROOT}/art_src/reference/courier_model_sheet.png').convert('RGB').crop(box)
    a = np.array(sheet)
    r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    band = np.zeros(r.shape, bool); band[int(a.shape[0] * .965):] = True      # the drawn ground shadow
    a[band & (a.mean(-1) > 105) & (r - b < 75)] = a[0, 0]
    c = np.array(clear(Image.fromarray(a).convert('RGBA')))
    lab, n = ndimage.label(c[..., 3] > 0)
    c[..., 3][lab != 1 + np.argmax(ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1)))] = 0
    im = Image.fromarray(c)
    return im.crop(im.getbbox())

strip = Image.open(f'{ROOT}/art_src/run/run.png').convert('RGBA')
FW = strip.width // 12
RUN = [strip.crop((i * FW, 0, (i + 1) * FW, strip.height)) for i in range(12)]
RUN_SCALE = STAND / 319                                 # curl to ground on the run sheet

def place(im, scale, anchor_x):
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    page = Image.new('RGBA', (W, H))
    page.paste(im, (round(FEET[0] - anchor_x * scale), FEET[1] - im.height))
    return page

side, front = figure((585, 0, 900, 634)), figure((100, 0, 540, 634))
side_scale, front_scale = STAND / side.height, STAND / front.height
# keep the beret in the same place when he goes from standing to running
HEAD = np.mean([beret_x(f) for f in RUN])
OFFSET = 14
run_anchor = HEAD - OFFSET / RUN_SCALE
RUN_PAGES = [place(f, RUN_SCALE, run_anchor) for f in RUN]
SIDE = place(side, side_scale, beret_x(side) - OFFSET / side_scale)
FRONT = place(front, front_scale, front.width / 2)

def drawing(name):
    """The frame shown for a whole non-running animation."""
    if name in ('ascent', 'antic', 'bounce'):
        return RUN_PAGES[4]
    if name in ('apex', 'dash', 'glide', 'stomp'):
        return RUN_PAGES[5]
    if name in ('fall', 'skid'):
        return RUN_PAGES[11]
    if name in ('wave', 'celebrate', 'read_letter', 'idle_look'):
        return FRONT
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
