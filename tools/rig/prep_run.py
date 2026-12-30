"""Clean the delivered run sheet: drop cell borders and ground lines, and register every frame on the
beret so the head doesn't jitter sideways. Heights are left exactly as drawn."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
from import_frames import clear, main

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sheet = Image.open(f'{ROOT}/art_src/reference/courier_run_sheet.png').convert('RGB')
cw, ch = sheet.width // 4, sheet.height // 3
cells, hats = [], []
for i in range(12):
    a = np.array(sheet.crop((i % 4 * cw, i // 4 * ch, (i % 4 + 1) * cw, (i // 4 + 1) * ch)))
    a[:5] = a[-5:] = 253; a[:, :5] = a[:, -5:] = 253
    r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    band = np.zeros(r.shape, bool); band[322:342] = True
    a[band & (a.mean(-1) > 118) & (r - b < 70)] = 253
    c = np.array(clear(Image.fromarray(a).convert('RGBA')))
    lab, n = ndimage.label(c[..., 3] > 0)
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    c[..., 3][~np.isin(lab, 1 + np.nonzero(sizes > 400)[0])] = 0
    # paper trapped in the outline: near-white patches that touch empty space (eyes are ringed in ink, so they stay)
    white = (c[..., 3] > 0) & (c[..., :3].min(-1) > 232)
    wl, wn = ndimage.label(white)
    touching = np.unique(wl[ndimage.binary_dilation(c[..., 3] == 0, iterations=2) & white])
    c[..., 3][np.isin(wl, touching[touching > 0])] = 0
    big = ndimage.sum(np.ones(wl.shape), wl, range(1, wn + 1))
    low = np.array([o[0].start > 200 for o in ndimage.find_objects(wl)])        # below the face
    c[..., 3][np.isin(wl, 1 + np.nonzero((big > 25) & low)[0])] = 0
    top = c[:170]
    purple = (top[..., 3] > 0) & (top[..., 2].astype(int) > top[..., 1] + 6) & (top[..., 0] < 140)
    cells.append(Image.fromarray(c)); hats.append(np.nonzero(purple)[1].mean())
mid = np.median(hats)
page = Image.new('RGBA', (cw * 4, ch * 3))
for i, (c, h) in enumerate(zip(cells, hats)):
    page.paste(c, (i % 4 * cw + int(round(mid - h)), i // 4 * ch))
print('sideways corrections', [int(round(mid - h)) for h in hats])
page.save(f'{ROOT}/art_src/run/registered.png')
main('run', f'{ROOT}/art_src/run/registered.png', 4, 3, 14, f'{ROOT}/art_src/run')
