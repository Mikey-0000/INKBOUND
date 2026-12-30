"""The pen-nib courier's run sheet: clear the paper, hold the face steady sideways, and give each row of
the sheet the same ground line. Frames are not rotated, scaled or squashed."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
from import_frames import main

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sheet = Image.open(f'{ROOT}/art_src/reference/nib_run_sheet.png').convert('RGBA')      # delivered already transparent
cw, ch = sheet.width // 4, sheet.height // 3
cells, faces, lows = [], [], []
for i in range(12):
    c = np.array(sheet.crop((i % 4 * cw, i // 4 * ch, (i % 4 + 1) * cw, (i // 4 + 1) * ch)))
    c[..., 3] = np.clip((c[..., 3].astype(float) - 70) * 255 / 160, 0, 255)     # drop the faint coloured haze
    lab, n = ndimage.label(c[..., 3] > 0)
    size = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    c[..., 3][~np.isin(lab, 1 + np.nonzero(size > 400)[0])] = 0
    r, g, b = [c[..., k].astype(int) for k in range(3)]
    cream = (c[..., 3] > 0) & (r > 230) & (g > 215) & (b > 170) & (b < 232)
    cream[:80] = False; cream[230:] = False                                   # the face, not nib or satchel
    cells.append(Image.fromarray(c)); faces.append(np.nonzero(cream)[1].mean()); lows.append(Image.fromarray(c).getbbox()[3])
ground = [max(lows[r * 4:r * 4 + 4]) for r in range(3)]
mid, floor = np.median(faces), min(ground)
page = Image.new('RGBA', (cw * 4, ch * 3))
for i, (c, f) in enumerate(zip(cells, faces)):
    dx, dy = int(round(mid - f)), floor - ground[i // 4]
    moved = Image.new('RGBA', (cw, ch)); moved.paste(c, (dx, dy))
    page.paste(moved, (i % 4 * cw, i // 4 * ch))
print('sideways', [int(round(mid - f)) for f in faces], 'row drop', [floor - g for g in ground])
page.save(f'{ROOT}/art_src/nib/registered.png')
main('run', f'{ROOT}/art_src/nib/registered.png', 4, 3, 14, f'{ROOT}/art_src/nib')
