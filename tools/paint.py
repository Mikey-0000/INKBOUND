"""Shared painting helpers (pycairo + numpy + Pillow)."""
import math, random
import cairo, numpy as np
from PIL import Image, ImageFilter

INK = (0.078, 0.05, 0.078)

def rgb(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def mix(a, b, t):
    A, B = rgb(a), rgb(b)
    return '#%02x%02x%02x' % tuple(int(255 * (A[i] * (1 - t) + B[i] * t)) for i in range(3))

def canvas(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    return s, c

def to_image(s):
    w, h = s.get_width(), s.get_height()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w].astype(np.float32)
    al = a[..., 3:4]
    col = np.where(al > 0, a[..., 2::-1] * 255 / np.maximum(al, 1), 0)
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), al[..., 0]]).astype(np.uint8), 'RGBA')

def noise(w, h, scale, seed, wrap=False):
    r = np.random.default_rng(seed)
    gw, gh = max(2, w // scale), max(2, h // scale)
    g = (r.random((gh, gw)) * 255).astype(np.uint8)
    if wrap:
        g = np.tile(g, (1, 3))
        im = Image.fromarray(g).resize((w * 3, h), Image.BICUBIC).crop((w, 0, w * 2, h))
    else:
        im = Image.fromarray(g).resize((w, h), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255 - 0.5

def texture(im, amount=26, grain=10, seed=1, wrap=False):
    """Watercolour mottling plus paper grain, respecting alpha."""
    a = np.asarray(im, np.float32).copy()
    h, w = a.shape[:2]
    m = noise(w, h, 90, seed, wrap) * amount + noise(w, h, 24, seed + 1, wrap) * amount * 0.6 + noise(w, h, 2, seed + 2, wrap) * grain
    a[..., :3] = np.clip(a[..., :3] + m[..., None], 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def save(im, path, q=86):
    im.save(path, 'WEBP', quality=q, method=4)

def wobble_path(c, pts, amp, seed, closed=True, step=18):
    r = random.Random(seed)
    out = []
    n = len(pts) if closed else len(pts) - 1
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        d = math.hypot(x1 - x0, y1 - y0); k = max(1, int(d / step))
        for j in range(k):
            t = j / k
            j_amp = amp if j else amp * 0.4
            out.append((x0 + (x1 - x0) * t + r.uniform(-j_amp, j_amp), y0 + (y1 - y0) * t + r.uniform(-j_amp, j_amp)))
    if not closed:
        out.append(pts[-1])
    c.move_to(*out[0])
    for i in range(1, len(out)):
        c.line_to(*out[i])
    if closed:
        c.close_path()

def ellipse(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry)
    c.new_sub_path(); c.arc(0, 0, 1, 0, math.tau); c.restore()

def fill_stroke(c, fill, line=5, ink=INK):
    c.set_source_rgba(*(rgb(fill) if isinstance(fill, str) else fill))
    if line:
        c.fill_preserve(); c.set_source_rgb(*ink[:3]); c.set_line_width(line); c.stroke()
    else:
        c.fill()

def blob(c, x, y, rx, ry, fill, line=5, rot=0):
    ellipse(c, x, y, rx, ry, rot); fill_stroke(c, fill, line)

def poly(c, pts, fill, line=5, amp=0, seed=1):
    if amp:
        wobble_path(c, pts, amp, seed)
    else:
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
    fill_stroke(c, fill, line)

def limb(c, pts, width, fill='#140d14'):
    c.move_to(*pts[0])
    if len(pts) == 3:
        (x0, y0), (cx, cy), (x1, y1) = pts
        c.curve_to(cx, cy, cx, cy, x1, y1)
    else:
        c.line_to(*pts[1])
    c.set_source_rgba(*rgb(fill)); c.set_line_width(width); c.stroke()

def glow_sprite(size, colour):
    y, x = np.mgrid[0:size, 0:size]
    d = np.hypot(x - size / 2 + 0.5, y - size / 2 + 0.5) / (size / 2)
    a = np.clip(1 - d, 0, 1) ** 2.2
    r, g, b, _ = rgb(colour)
    out = np.zeros((size, size, 4), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = int(r * 255), int(g * 255), int(b * 255)
    out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')
