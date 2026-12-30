"""Chapters 2 to 5: the same drawn courier, finished in each chapter's style. Run after the style builds."""
import glob, os, re
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
import concept_frames as cf

def base(state, i):
    if state in ('run', 'start', 'turn'):
        return cf.RUN_PAGES[i % 12]
    if state in ('jump', 'antic'):
        return cf.RUN_PAGES[3]
    if state in ('apex', 'glide', 'dash'):
        return cf.RUN_PAGES[4]
    if state in ('fall', 'skid'):
        return cf.RUN_PAGES[10]
    if state == 'victory':
        return cf.FRONT
    return cf.SIDE

def keep(rgb, a):
    o = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA'); o.putalpha(a); return o

def outline(im, size, col):
    line = Image.new('RGBA', im.size, col + (0,))
    line.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(size)))
    line.alpha_composite(im)
    return line

def pixel(im):
    s = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    a = s.getchannel('A').point(lambda v: 255 if v > 110 else 0)
    o = s.convert('RGB').quantize(32, dither=Image.Dither.NONE).convert('RGBA'); o.putalpha(a)
    return outline(o, 3, (26, 14, 36)).resize(im.size, Image.NEAREST)

def woodblock(im):
    rgb = im.convert('RGB').quantize(20, dither=Image.Dither.NONE).convert('RGB')
    x = np.asarray(rgb, float)
    grain = ndimage.gaussian_filter(np.random.default_rng(3).normal(0, 1, x.shape[:2]), (.8, 5))
    x = x * [1.02, .97, .9] + grain[..., None] * 30
    return outline(keep(x, im.getchannel('A')), 3, (30, 26, 40))

def crayon(im):
    x = np.asarray(im.convert('RGB'), float)
    stroke = ndimage.uniform_filter1d(np.random.default_rng(4).normal(0, 1, x.shape[:2]), 5, axis=0)
    x = 255 - (255 - x) * .9 + (stroke * 48)[..., None]
    return keep(x, im.getchannel('A'))

def collage(im):
    o = im.convert('RGB').quantize(24, dither=Image.Dither.NONE).convert('RGBA'); o.putalpha(im.getchannel('A'))
    return outline(o, 7, (250, 244, 230))

STYLE = {1: (pixel, 118), 2: (woodblock, 280), 3: (crayon, 280), 4: (collage, 280)}

if __name__ == '__main__':
    for w, (finish, height) in STYLE.items():
        for path in glob.glob(f'{cf.ROOT}/art/w{w}/hero_*.png'):
            state, i = re.match(r'hero_([a-z]+)(\d+)', os.path.basename(path)).groups()
            size = Image.open(path).size
            k = height / cf.STAND
            src = base(state, int(i))
            small = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS)
            page = Image.new('RGBA', size)
            foot = round(size[1] * (.914 if w == 1 else .917))
            page.paste(small, (size[0] // 2 - round(cf.FEET[0] * k), foot - round(cf.FEET[1] * k)))
            finish(page).save(path, optimize=True)
        print('chapter', w + 1, 'done')
