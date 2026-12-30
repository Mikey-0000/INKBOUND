"""Draw the whole library to sprite sheets.

  python3 bake.py              sheets + manifest into art/courier/
  python3 bake.py --templates  blank guide sheets for an artist, into art_src/templates/

Any PNG at art_src/courier/<animation>/<frame>.png replaces that drawing."""
import json, math, os, sys
from multiprocessing import Pool
import cairo
import numpy as np
from PIL import Image
import courier, library

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SCALE = 0.6
FW, FH = int(courier.CANVAS[0] * SCALE), int(courier.CANVAS[1] * SCALE)
COLS = 8

def surface(k):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(courier.CANVAS[0] * k), int(courier.CANVAS[1] * k))
    c = cairo.Context(s); c.scale(k, k); c.translate(*courier.ANCHOR)
    return s, c

def to_image(s):
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_width(), 4).astype(np.float32)
    al = a[..., 3:4]
    rgb = np.where(al > 0, a[..., 2::-1] * 255.0 / np.maximum(al, 1), 0)
    # warm print tone and paper grain, fixed to the page so it does not crawl
    rng = np.random.default_rng(7)
    small = rng.normal(0, 1, (s.get_height() // 3 + 2, s.get_width() // 3 + 2))
    grain = np.asarray(Image.fromarray(small.astype(np.float32), 'F').resize((s.get_width() + 8, s.get_height() + 8), Image.BICUBIC))[:s.get_height(), :s.get_width()]
    rgb = rgb * np.array([1.01, .975, .91]) + np.array([6, 3, 0]) + grain[..., None] * 5.0
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al[..., 0]]).astype(np.uint8), 'RGBA')

def draw(name, i, poses, fx, k):
    s, c = surface(k)
    prev = poses[i - 1] if i else poses[-1]
    courier.figure(c, poses[i], fx[i], seed=i * 31 + len(name), prev=prev)
    return to_image(s)

def frames(name, k=SCALE):
    a, poses, fx = library.build(name)
    out = []
    meta = os.path.join(ROOT, 'art_src', 'courier', name, 'meta.json')
    if os.path.exists(meta):                 # delivered drawings decide their own count and speed
        a.fps = json.load(open(meta))['fps']
        a.n = len([f for f in os.listdir(os.path.dirname(meta)) if f.endswith('.png')])
    for i in range(a.n):
        override = os.path.join(ROOT, 'art_src', 'courier', name, f'{i:02d}.png')
        if os.path.exists(override):
            im = Image.open(override).convert('RGBA').resize((int(courier.CANVAS[0] * k), int(courier.CANVAS[1] * k)), Image.LANCZOS)
        else:
            im = draw(name, i, poses, fx, k)
        out.append(im)
    return a, out

def sheet(name):
    a, ims = frames(name)
    rows = math.ceil(len(ims) / COLS)
    out = Image.new('RGBA', (COLS * FW, rows * FH))
    for i, im in enumerate(ims):
        out.paste(im, (i % COLS * FW, i // COLS * FH))
    out.save(os.path.join(ROOT, 'art', 'courier', name + '.png'), optimize=True)
    return name, dict(n=a.n, fps=a.fps, loop=a.loop)

def templates():
    """Onion-skin guides: ground line, anchor and the code drawing faintly underneath."""
    out = os.path.join(ROOT, 'art_src', 'templates'); os.makedirs(out, exist_ok=True)
    for name in library.A:
        a, ims = frames(name, 1.0)
        w, h = courier.CANVAS
        page = Image.new('RGBA', (COLS * w, math.ceil(a.n / COLS) * h), (255, 255, 255, 255))
        from PIL import ImageDraw
        d = ImageDraw.Draw(page)
        for i, im in enumerate(ims):
            x, y = i % COLS * w, i // COLS * h
            faint = im.copy(); faint.putalpha(im.getchannel('A').point(lambda v: v // 3))
            page.alpha_composite(faint, (x, y))
            d.rectangle([x, y, x + w - 1, y + h - 1], outline=(120, 160, 255, 255))
            d.line([x + 20, y + courier.ANCHOR[1], x + w - 20, y + courier.ANCHOR[1]], fill=(255, 90, 90, 255))
            d.line([x + courier.ANCHOR[0], y + courier.ANCHOR[1] - 14, x + courier.ANCHOR[0], y + courier.ANCHOR[1] + 14], fill=(255, 90, 90, 255))
            d.text((x + 8, y + 8), f'{name} {i:02d}  {a.fps}fps', fill=(60, 60, 60, 255))
        page.save(os.path.join(out, name + '.png'), optimize=True)

CINE = dict(run=None, fall=None, bounce=None, read_letter=None, wave=None, surprise=None, determined=None, idle_look=None)
CINE_SCALE = 1.2

def cine(name):
    """Bigger drawings of the same performance, for close shots."""
    a, ims = frames(name, CINE_SCALE)
    w, h = ims[0].size
    cols = 5
    out = Image.new('RGBA', (cols * w, math.ceil(len(ims) / cols) * h))
    for i, im in enumerate(ims):
        out.paste(im, (i % cols * w, i // cols * h))
    out.save(os.path.join(ROOT, 'art', 'cine', name + '.png'), optimize=True)
    return name, dict(n=a.n, fps=a.fps, loop=a.loop)

def build():
    os.makedirs(os.path.join(ROOT, 'art', 'courier'), exist_ok=True)
    with Pool() as pool:
        meta = dict(pool.map(sheet, list(library.A)))
    man = dict(frame=[FW, FH], cols=COLS, anchor=[courier.ANCHOR[0] * SCALE, courier.ANCHOR[1] * SCALE], scale=SCALE, anims=meta)
    json.dump(man, open(os.path.join(ROOT, 'art', 'courier', 'manifest.json'), 'w'), indent=1)
    os.makedirs(os.path.join(ROOT, 'art', 'cine'), exist_ok=True)
    with Pool() as pool:
        big = dict(pool.map(cine, list(CINE)))
    json.dump(dict(frame=[int(courier.CANVAS[0] * CINE_SCALE), int(courier.CANVAS[1] * CINE_SCALE)], cols=5,
                   anchor=[courier.ANCHOR[0] * CINE_SCALE, courier.ANCHOR[1] * CINE_SCALE], scale=CINE_SCALE, anims=big),
              open(os.path.join(ROOT, 'art', 'cine', 'manifest.json'), 'w'), indent=1)
    print(len(meta), 'animations,', sum(m['n'] for m in meta.values()), 'drawings')

if __name__ == '__main__':
    templates() if '--templates' in sys.argv else build()
