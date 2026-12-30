"""Cut the title screen into layers from the approved concept (art_src/reference/title_concept.png).
The artwork is used as drawn; the menu text is removed so the game can draw live buttons over it."""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = f'{ROOT}/art/title'
im = np.array(Image.open(f'{ROOT}/art_src/reference/title_concept.png').convert('RGB'))
H, W = im.shape[:2]
art = im.copy()
DARK = np.median(im[560:580, 10:40].reshape(-1, 3), axis=0).astype(np.uint8)
r, g, b = [im[..., k].astype(int) for k in range(3)]
red = (r > 170) & (g < 110) & (b < 100)
cream = (r > 200) & (g > 180) & (b > 140)

def save(a, mask, name, box=None, grow=1):
    """Write the masked pixels with a soft edge; returns their position."""
    if grow:
        mask = ndimage.binary_dilation(mask, iterations=grow)
    alpha = ndimage.gaussian_filter((mask * 255).astype(float), .6)
    rgba = Image.fromarray(np.dstack([a, alpha.astype(np.uint8)]))
    box = box or rgba.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    rgba.crop(box).save(f'{OUT}/{name}.png')
    print(name, box)

def within(box):
    m = np.zeros((H, W), bool); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = True; return m

def pieces(mask, keep):
    lab, n = ndimage.label(mask)
    out = np.zeros(mask.shape, bool)
    for i, s in enumerate(ndimage.find_objects(lab), 1):
        if keep(s, lab[s] == i):
            out[s] |= lab[s] == i
    return out

# logo and tagline: the cream and red lettering that sits inside their box
box = (30, 55, 740, 350)
logo = pieces((cream | red) & within(box), lambda s, m: s[1].stop < box[2] - 6 and s[0].stop < box[3] - 4 and m.sum() > 12)
save(im, logo, 'logo')
art[ndimage.binary_dilation(logo, iterations=4)] = DARK

# button lettering and icons, as white masks the game can tint
for name, box in (('t_begin', (90, 425, 545, 485)), ('t_chapters', (90, 548, 470, 605)), ('t_settings', (90, 662, 470, 720)), ('t_room', (65, 772, 400, 815)), ('t_version', (30, 885, 200, 915))):
    plate = np.median(im[box[1]:box[3], box[0]:box[2]].reshape(-1, 3), axis=0)
    crop = im[box[1]:box[3], box[0]:box[2]].astype(float)
    a = np.clip((np.sqrt(((crop - plate) ** 2).sum(-1)) - 30) / 150, 0, 1)
    if name == 't_begin':
        a *= (crop[..., 1] > 90)                      # the cream only, not the red seal
    rgba = np.dstack([np.full(crop.shape, 255.0), a * 255]).astype(np.uint8)
    Image.fromarray(rgba).save(f'{OUT}/{name}.png')
for x0, y0, x1, y1 in ((45, 355, 618, 512), (50, 526, 560, 628), (50, 640, 560, 745), (62, 762, 405, 822), (28, 880, 200, 920)):
    art[y0:y1, x0:x1] = DARK

# the cape, on its own layer so it can ripple
lab, _ = ndimage.label(red & within((980, 20, 1672, 640)))
cape = lab == lab[470, 1300] if lab[470, 1300] else lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1
cape = ndimage.binary_fill_holes(ndimage.binary_closing(cape, iterations=3))
save(art, cape, 'cape', grow=2)
hole = ndimage.binary_dilation(cape, iterations=4)
near = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
art[hole] = art[near[0][hole], near[1][hole]]

# the top-left branch, which sits on plain dark and can sway
leafy = pieces(((b > 60) & (b > r + 20) & within((0, 0, 330, 120))), lambda s, m: m.sum() > 200)
save(art, leafy, 'branch')
art[ndimage.binary_dilation(leafy, iterations=3)] = DARK

# one small red leaf, for the ones that drift down
lab, n = ndimage.label(red & within((1440, 500, 1672, 640)))
sizes = ndimage.sum(np.ones_like(r), lab, range(1, n + 1))
pick = 1 + int(np.argmin(np.abs(sizes - 900)))
save(im, lab == pick, 'leaf', grow=0)

# paint out the eyes so the game can draw living ones
paint = Image.fromarray(art); d = ImageDraw.Draw(paint)
face = tuple(int(v) for v in np.median(im[405:420, 1070:1090].reshape(-1, 3), axis=0))
d.ellipse([1029, 353, 1056, 423], fill=face)
d.polygon([(1096, 358), (1138, 330), (1137, 375), (1128, 397), (1116, 402), (1103, 395), (1097, 378)], fill=face)
paint.save(f'{OUT}/art.png')
print('face', face, 'dark', DARK)

# where the sky and the far forest are, so each difficulty can recolour the weather around the courier
keep = Image.new('L', (W, H), 0)
k = 1.3333
ImageDraw.Draw(keep).polygon([(int(x * k), int(y * k)) for x, y in ((650, 500), (690, 345), (770, 225), (870, 135), (1070, 62), (1015, 195), (1040, 300), (1000, 385), (1020, 440), (1140, 438), (1254, 470), (1254, 706), (420, 706), (430, 668), (560, 548), (660, 535))], fill=255)
a = art.astype(float)
free = (np.array(keep) == 0) & within((560, 0, W, H))
sky = free & (np.sqrt(((a - [253, 233, 201]) ** 2).sum(-1)) < 60)
wood = free & (np.sqrt(((a - [50, 47, 92]) ** 2).sum(-1)) < 45)
mask = np.dstack([sky * 255, wood * 255, np.zeros((H, W))]).astype(np.uint8)
Image.fromarray(mask).save(f'{OUT}/mood.png')
