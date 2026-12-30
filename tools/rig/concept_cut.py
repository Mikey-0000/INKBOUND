"""Cut the three poses out of the concept sheet (art_src/reference), keeping the original pixels."""
import os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')

BOXES = []

def toon(pose):
    """Cartoon finish: smooth the paper grain into flat bands of brighter colour."""
    a = pose.getchannel('A')
    rgb = pose.convert('RGB').filter(ImageFilter.MedianFilter(5))
    h, s, v = [np.asarray(c).astype(np.float32) for c in rgb.convert('HSV').split()]
    step = 46.0
    k = v / step; base = np.floor(k); t = np.clip((k - base - .5) * 4 + .5, 0, 1)      # soft-edged steps
    v = np.clip((.55 * (base + t) * step + .45 * v - 128) * 1.06 + 139, 0, 255)
    s = np.clip(s * 1.22, 0, 255)
    out = Image.merge('HSV', [Image.fromarray(c.astype(np.uint8)) for c in (h, s, v)]).convert('RGBA')
    out.putalpha(a)
    return out

def cut():
    im = np.asarray(Image.open(f'{ROOT}/art_src/reference/courier_concept.png').convert('RGB')).astype(float)
    bg = ndimage.median_filter(im[::8, ::8], size=(3, 3, 1))[0:, 0:]
    paper = np.median(np.concatenate([im[:40].reshape(-1, 3), im[-30:].reshape(-1, 3)]), axis=0)
    dist = np.sqrt(((im - paper) ** 2).sum(-1))
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    # ground shadows: greyish pink under the boots, treated as paper
    shadow = (np.arange(im.shape[0])[:, None] > 770) & (r > 120) & (r < 245) & (r - b < 75) & (g > 90)
    near = (dist < 24) | shadow
    lab, _ = ndimage.label(near)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    back = np.isin(lab, list(edge))
    fig = ~back
    fig = ndimage.binary_opening(fig, iterations=1)
    lab, n = ndimage.label(fig)
    sizes = ndimage.sum(fig, lab, range(1, n + 1))
    poses = []
    big = sorted(np.argsort(sizes)[::-1][:3] + 1, key=lambda i: ndimage.center_of_mass(lab == i)[1])
    for i in big:
        m = lab == i
        a = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
        rgba = Image.fromarray(im.astype(np.uint8)).convert('RGBA'); rgba.putalpha(a)
        box = a.getbbox()
        poses.append(toon(rgba.crop(box)))
        BOXES.append(box)
    return poses

if __name__ == '__main__':
    sheet = Image.new('RGBA', (1800, 850), (40, 110, 80, 255))
    x = 10
    for k, p in enumerate(cut()):
        print(p.size); sheet.alpha_composite(p, (x, 20)); x += p.width + 20
    sheet.convert('RGB').resize((1200, 567)).save('/tmp/cut.png')
