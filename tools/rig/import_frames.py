"""Turn hand-drawn frames into a transparent sprite sheet, a pivot file and a looping preview GIF.

  python3 import_frames.py <name> <sheet.png> <columns> <rows> [fps]

The sheet is a grid of equal cells, read left to right, on transparent or plain paper. Frames are never
moved, rotated or squashed on their own: every cell gets the same crop and scale, so what was drawn is
what plays."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

def clear(cell):
    a = np.asarray(cell.convert('RGBA')).copy()
    if a[..., 3].min() < 16:
        return Image.fromarray(a)
    rgb = a[..., :3].astype(float)
    paper = np.median(np.concatenate([rgb[:6].reshape(-1, 3), rgb[-6:].reshape(-1, 3)]), axis=0)
    lab, _ = ndimage.label(np.sqrt(((rgb - paper) ** 2).sum(-1)) < 24)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    a[..., 3][np.isin(lab, edge[edge > 0])] = 0
    return Image.fromarray(a)

def main(name, path, cols, rows, fps=14, out='.'):
    sheet = Image.open(path).convert('RGBA')
    w, h = sheet.width // cols, sheet.height // rows
    cells = [clear(sheet.crop((i % cols * w, i // cols * h, (i % cols + 1) * w, (i // cols + 1) * h))) for i in range(cols * rows)]
    boxes = [c.getbbox() for c in cells]
    if None in boxes:
        sys.exit('frame %d is empty' % (boxes.index(None) + 1))
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    frames = [c.crop((x0, y0, x1, y1)) for c in cells]
    fw, fh = frames[0].size
    strip = Image.new('RGBA', (fw * len(frames), fh))
    for i, f in enumerate(frames):
        strip.paste(f, (i * fw, 0))
    strip.save(os.path.join(out, name + '.png'))
    json.dump(dict(frame=[fw, fh], n=len(frames), fps=fps, pivot=[w // 2 - x0, fh]), open(os.path.join(out, name + '.json'), 'w'))
    gif = []
    for f in frames:
        bg = Image.new('RGBA', f.size, (222, 208, 170, 255)); bg.alpha_composite(f); gif.append(bg.convert('RGB'))
    gif[0].save(os.path.join(out, name + '.gif'), save_all=True, append_images=gif[1:], duration=round(1000 / fps), loop=0)
    print(len(frames), 'frames of', fw, 'x', fh)

if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], int(a[2]), int(a[3]), *[int(x) for x in a[4:5]])
