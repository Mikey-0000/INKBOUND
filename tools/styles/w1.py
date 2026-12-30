"""World 2: gothic pixel art. Everything is drawn small and scaled 3x with hard edges."""
from common import *
import pixel as S
from pixel import bands, sprite, PAL
R = S.R
K = 3

def up(im):
    return im.resize((im.width * K, im.height * K), Image.NEAREST)

def outline(im, col=(18, 8, 26, 255)):
    a = im.split()[3].point(lambda v: 255 if v > 127 else 0)
    grown = a.filter(ImageFilter.MaxFilter(3))
    out = Image.new('RGBA', im.size, col); out.putalpha(grown)
    hard = im.copy(); hard.putalpha(a); out.alpha_composite(hard)
    return out

def new(w, h):
    im = Image.new('RGBA', (w, h)); return im, ImageDraw.Draw(im)

HEAD = S.HERO.strip('\n').split('\n')[:22]

def hero(name, f):
    p = pose(name, f)
    im, d = new(80, 70)
    ox, oy = 40, 64
    m = lambda x, y: (round(ox + x / 6.5), round(oy + y / 6.5))
    bob = round(p['bob'] / 6.5)
    tail = [m(*q) for q in tail_pts(p)]
    d.polygon([(x, y + 1 + bob) for x, y in tail], fill='#e0324a', outline='#12081a')
    for i, hip in enumerate([(-10, -52), (14, -52)]):
        fx, fy = m(*p['feet'][i])
        d.line([m(hip[0], hip[1] + p['bob']), (fx, fy - 2)], fill='#12081a', width=3)
        d.rectangle([fx - 3, fy - 3, fx + 4, fy], fill='#8a3226', outline='#12081a'); d.point((fx + 2, fy - 2), fill='#d0643a')
    body = sprite('\n'.join(r[:19] for r in HEAD), PAL)
    lean = round(p['lean'] * 12)
    hx, hy = ox - 11 + lean, oy - 31 + bob
    if p['sy'] < .9:
        hy += 3
    im.alpha_composite(body, (hx, hy))
    d = ImageDraw.Draw(im)
    coat = [(ox - 5 + lean, oy - 14 + bob), (ox + 5 + lean, oy - 14 + bob), (ox + 7, oy - 6 + bob), (ox - 7, oy - 6 + bob)]
    d.polygon(coat, fill='#3a6ea8', outline='#12081a'); d.rectangle([ox - 7, oy - 11 + bob, ox - 2, oy - 8 + bob], fill='#b9813f', outline='#12081a'); d.point((ox + 2, oy - 10 + bob), fill='#ffd45a')
    for i, sh in enumerate([(-22, -92), (24, -92)]):
        hxh, hyh = m(*p['hands'][i])
        d.line([m(sh[0], sh[1] + p['bob']), (hxh, hyh)], fill='#24426e', width=3)
        d.ellipse([hxh - 2, hyh - 2, hxh + 2, hyh + 2], fill='#ffffff', outline='#12081a')
    if p['eyes'] != 'open':
        ex, ey = hx + 10, hy + 9
        d.rectangle([ex - 1, ey, ex + 6, ey + 4], fill='#f6e2c0'); d.line([ex, ey + 2, ex + 1, ey + 2], fill='#12081a'); d.line([ex + 4, ey + 2, ex + 5, ey + 2], fill='#12081a')
    if p['glide']:
        d.polygon([(ox - 24, oy - 40), (ox - 8, oy - 50), (ox, oy - 45), (ox + 8, oy - 50), (ox + 24, oy - 40), (ox + 10, oy - 43), (ox, oy - 38), (ox - 10, oy - 43)], fill='#8c1538', outline='#12081a')
        d.line([m(-46, -214), (ox, oy - 40)], fill='#e8c070'); d.line([m(56, -214), (ox, oy - 40)], fill='#e8c070')
    return up(im)

def walker(f):
    im, d = new(46, 40); q = [0, 2, 0, -2][f]
    b = abs(q) // 2
    for dx, s in ((-8, q), (8, -q)):
        d.line([(23 + dx, 28), (23 + dx + s, 36)], fill='#c8bca0', width=2); d.rectangle([23 + dx + s - 3, 36, 23 + dx + s + 2, 38], fill='#e8dcc8')
    d.ellipse([10, 6 - b, 36, 28 - b], fill='#e8dcc8'); d.rectangle([15, 22 - b, 31, 32 - b], fill='#e8dcc8')
    for x in (14, 25):
        d.ellipse([x, 13 - b, x + 7, 21 - b], fill='#12081a'); d.rectangle([x + 3, 16 - b, x + 4, 17 - b], fill='#7affc0')
    d.polygon([(21, 22 - b), (25, 22 - b), (23, 19 - b)], fill='#6a5060')
    for x in range(17, 31, 3):
        d.line([(x, 27 - b), (x, 31 - b)], fill='#6a5060')
    d.line([(28, 7 - b), (26, 11 - b), (29, 13 - b)], fill='#8a7a6a')
    return up(outline(im))

def flyer(f):
    im, d = new(54, 38); wy = [-9, -3, 7, -3][f]
    for s in (-1, 1):
        d.polygon([(27 + s * 9, 16), (27 + s * 26, 16 + wy), (27 + s * 22, 22 + wy // 2), (27 + s * 19, 19 + wy // 2), (27 + s * 15, 25), (27 + s * 9, 23)], fill='#fff2d8')
    d.rectangle([17, 10, 37, 30], fill='#a8243e'); d.rectangle([17, 10, 20, 30], fill='#6a1430')
    d.rectangle([21, 26, 37, 28], fill='#fff2d8')
    for x in (23, 31):
        d.rectangle([x, 14, x + 3, 17], fill='#ffd45a'); d.point((x + 2, 15), fill='#12081a')
    d.rectangle([23, 20, 34, 23], fill='#12081a')
    for x in range(23, 35, 3):
        d.point((x, 20), fill='#ffffff'); d.point((x + 1, 23), fill='#ffffff')
    return up(outline(im))

def block(w, h, ceiling, seed):
    h = min(h, 760); r = random.Random(seed)
    lw, lh = max(2, w // K), max(2, h // K); pad = 6
    im, d = new((w + 32) // K + 1, (h + 32) // K + 1)
    x0 = y0 = 16 // K
    d.rectangle([x0, y0, x0 + lw, y0 + lh], fill='#2c2246')
    for row in range(y0 + 7, y0 + lh, 9):
        off = (row // 9 % 2) * 9
        for x in range(x0 - off, x0 + lw, 18):
            a, b = max(x0, x + 1), min(x0 + lw, x + 16)
            if b > a:
                depth = min(1, (row - y0) / 90)
                d.rectangle([a, row, b, min(y0 + lh, row + 7)], fill=mix(r.choice(['#4a3a68', '#42345e', '#52407a']), '#140c24', depth * .7))
                d.line([a, row, b, row], fill=mix('#6c5a90', '#241838', depth))
    ty = y0 + lh - 5 if ceiling else y0
    d.rectangle([x0, ty, x0 + lw, ty + 5], fill='#7a66a8'); d.line([x0, ty + (5 if ceiling else 0), x0 + lw, ty + (5 if ceiling else 0)], fill='#d8c4ff')
    for x in range(x0 + 2, x0 + lw - 3, 11):
        d.rectangle([x, ty - 3 if ceiling else ty + 6, x + 3, ty - 1 if ceiling else ty + 8], fill='#7a66a8')
    d.rectangle([x0, y0, x0 + lw, y0 + lh], outline='#12081a')
    return up(im).crop((0, 0, w + 32, h + 32))

def hazard(w, down):
    im, d = new((w + 16) // K + 1, 15)
    x0, y0 = 3, 3
    n = max(2, w // 24)
    for i in range(n):
        a = x0 + i * (w // K) / n; b = a + (w // K) / n
        d.polygon([(a, y0 + 9), ((a + b) / 2, y0 - 1), (b, y0 + 9)], fill='#b8c8d8', outline='#12081a'); d.line([((a + b) / 2, y0), ((a + b) / 2 - 1, y0 + 8)], fill='#ffffff')
    d.rectangle([x0, y0 + 8, x0 + w // K, y0 + 10], fill='#4a3a64')
    if down:
        im = im.crop((0, 0, im.width, 15)).transpose(Image.FLIP_TOP_BOTTOM)
    return up(im).crop((0, 0, w + 16, 44))

def mover(w):
    lw = w // K
    im, d = new((w + 40) // K + 1, 30); x0, y0 = 7, 3
    d.polygon([(x0, y0), (x0 + lw, y0), (x0 + lw - 6, y0 + 9), (x0 + lw // 2, y0 + 14), (x0 + 6, y0 + 9)], fill='#4a3a68', outline='#12081a')
    d.rectangle([x0, y0, x0 + lw, y0 + 3], fill='#7a66a8'); d.line([x0, y0, x0 + lw, y0], fill='#d8c4ff')
    for x in (x0 + 8, x0 + lw - 9):
        d.line([x, y0 + 9, x, y0 + 17], fill='#8a7a6a'); d.ellipse([x - 2, y0 + 16, x + 2, y0 + 20], fill='#7affc0')
    d.ellipse([x0 + lw // 2 - 3, y0 + 4, x0 + lw // 2 + 3, y0 + 10], fill='#e8a03a', outline='#12081a')
    return up(im).crop((0, 0, w + 40, 90))

def bouncer(f):
    im, d = new(44, 27); q = f * 4
    d.rectangle([9, 21, 35, 25], fill='#b8862e', outline='#12081a')
    d.line([(14, 21), (30, 17), (14, 14 + q), (30, 11 + q)], fill='#c8c8d8', width=2)
    d.rounded_rectangle([3, 4 + q, 40, 13 + q], 4, fill='#a8243e', outline='#12081a'); d.line([(7, 6 + q), (36, 6 + q)], fill='#e86a7a')
    for x in (4, 39):
        d.line([(x, 12 + q), (x, 17 + q)], fill='#ffd45a'); d.point((x, 18 + q), fill='#ffd45a')
    return up(im).crop((0, 0, 130, 80))

def door():
    im, d = new(44, 57)
    d.rectangle([4, 20, 39, 56], fill='#3a2e58'); d.pieslice([4, 2, 39, 38], 180, 360, fill='#3a2e58', outline='#12081a')
    d.rectangle([11, 22, 32, 56], fill='#ffd45a'); d.pieslice([11, 11, 32, 33], 180, 360, fill='#ffd45a')
    d.rectangle([15, 26, 28, 56], fill='#ffe8a0'); d.pieslice([15, 18, 28, 34], 180, 360, fill='#ffe8a0')
    for y in range(24, 56, 7):
        d.line([4, y, 10, y], fill='#12081a'); d.line([33, y, 39, y], fill='#12081a')
    d.rectangle([4, 20, 39, 56], outline='#12081a')
    return up(im).crop((0, 0, 130, 170))

def post(lit):
    im, d = new(34, 50)
    d.rectangle([15, 26, 18, 47], fill='#4a3a64', outline='#12081a'); d.rectangle([11, 46, 22, 49], fill='#4a3a64', outline='#12081a')
    d.polygon([(9, 12), (24, 12), (21, 27), (12, 27)], fill='#ffb03a' if lit else '#2c2246', outline='#12081a')
    d.polygon([(7, 12), (16, 3), (26, 12)], fill='#7a66a8', outline='#12081a')
    if lit:
        d.rectangle([14, 16, 19, 23], fill='#ffe8a0'); d.point((16, 18), fill='#ffffff')
    return up(im).crop((0, 0, 100, 150))

def drop(f):
    im, d = new(21, 21); w = [8, 6, 2, 6][f % 4]
    d.ellipse([10 - w, 2, 10 + w, 18], fill='#ff4a6a', outline='#12081a')
    d.line([10 - w // 2, 6, 10 - w // 2, 10], fill='#ffc0c8')
    return up(im)

def page():
    im, d = new(33, 37)
    d.rectangle([5, 4, 27, 32], fill='#e8d8a8', outline='#12081a'); d.rectangle([3, 2, 29, 6], fill='#c8a870', outline='#12081a'); d.rectangle([3, 30, 29, 34], fill='#c8a870', outline='#12081a')
    d.polygon([tuple(map(int, q)) for q in star(16, 18, 9, 4)], fill='#e0324a', outline='#12081a')
    return up(im)

def heart(full):
    im, d = new(21, 25); col = '#e0324a' if full else '#3a2e58'
    d.ellipse([1, 3, 11, 13], fill=col); d.ellipse([9, 3, 19, 13], fill=col); d.polygon([(1, 9), (19, 9), (10, 21)], fill=col)
    if full:
        d.line([4, 6, 6, 6], fill='#ffb0b8')
    return up(outline(im))

def backgrounds(out):
    pw, ph = 427, 241
    im = bands(['#0b0620', '#1c0f3e', '#3a1a5e', '#72285e', '#c4485a'], ph, pw); d = ImageDraw.Draw(im)
    for _ in range(140):
        d.point((R.randrange(pw), R.randrange(120)), fill=R.choice(['#8d7ac0', '#ffffff', '#c8b8ff']))
    mx, my = 318, 62
    for rr, col in ((52, '#6a3a78'), (45, '#a85a80'), (38, '#f4c9a0'), (35, '#ffe6c0')):
        d.ellipse([mx - rr, my - rr, mx + rr, my + rr], fill=col)
    for x, y, rr in ((-14, -12, 8), (14, 8, 10), (-6, 18, 4), (18, -18, 4)):
        d.ellipse([mx + x - rr, my + y - rr, mx + x + rr, my + y + rr], fill='#edc49c')
    up(im).crop((0, 0, W, H)).save(f'{out}/sky.webp', lossless=True)
    lw = 854
    def castle(d, base, col, lit, seed, hmin, hmax):
        r = random.Random(seed); x = 0
        while x < lw - 12:
            w = min(r.randint(14, 28), lw - x); h = r.randint(hmin, hmax); top = base - h
            d.rectangle([x, top, x + w, ph], fill=col)
            if r.random() < .6:
                d.polygon([(x - 2, top), (x + w // 2, top - r.randint(18, 42)), (x + w + 2, top)], fill=col); d.line([(x + w // 2, top - 46), (x + w // 2, top - 18)], fill=col)
            else:
                for k in range(x, x + w, 6):
                    d.rectangle([k, top - 4, k + 2, top], fill=col)
            for wy in range(top + 6, base - 6, 13):
                if r.random() < .3:
                    d.rectangle([x + w // 2 - 1, wy, x + w // 2 + 1, wy + 4], fill=lit); d.point((x + w // 2, wy - 1), fill=lit)
            x += w + r.randint(0, 5)
        d.rectangle([0, base, lw, ph], fill=col)
    im, d = new(lw, ph); castle(d, 180, '#4a2260', '#e8908a', 3, 24, 78); up(im).save(f'{out}/far.webp', lossless=True)
    im, d = new(lw, ph)
    castle(d, 214, '#2a1244', '#ffc46a', 8, 10, 34)
    glass = ['#b8324e', '#e8a03a', '#3a8a8c', '#6a3ab0', '#2a5ab0']
    for n, ax in enumerate((30, 250, 470, 690)):
        d.rectangle([ax, 78, ax + 58, ph], fill='#241a38'); d.pieslice([ax, 50, ax + 58, 108], 180, 360, fill='#241a38')
        d.pieslice([ax + 9, 62, ax + 49, 104], 180, 360, fill='#120c22'); d.rectangle([ax + 9, 83, ax + 49, 176], fill='#120c22')
        for i in range(5):
            for j in range(6):
                x, y = ax + 11 + i * 8, 80 + j * 15
                d.polygon([(x + 3, y), (x + 6, y + 7), (x + 3, y + 14), (x, y + 7)], fill=glass[(i + j * 2 + n) % 5]); d.point((x + 2, y + 5), fill='#ffffff')
        d.ellipse([ax + 20, 62, ax + 38, 80], outline='#e8a03a', fill='#b8324e'); d.ellipse([ax + 26, 68, ax + 32, 74], fill='#ffe08a')
        for y in range(84, ph, 9):
            d.line([ax, y, ax + 8, y], fill='#120c22'); d.line([ax + 50, y, ax + 58, y], fill='#120c22')
        d.line([ax + 8, 83, ax + 8, 176], fill='#4a3a64')
        bx = ax + 118
        d.polygon([(bx, 66), (bx + 18, 66), (bx + 18, 124), (bx + 9, 115), (bx, 124)], fill='#8c1538'); d.rectangle([bx - 2, 64, bx + 20, 67], fill='#e8a03a'); d.ellipse([bx + 5, 82, bx + 13, 90], fill='#ffd45a'); d.line([(bx + 9, 90), (bx + 9, 104)], fill='#ffd45a')
    up(im).save(f'{out}/mid.webp', lossless=True)
    im, d = new(lw, ph)
    for px in range(60, lw, 213):
        d.rectangle([px, 0, px + 7, 16], fill='#0a0514')
        for k in range(16, 44, 5):
            d.ellipse([px + 1, k, px + 6, k + 6], outline='#0a0514')
        d.rectangle([px - 6, 44, px + 13, 48], fill='#0a0514')
    for x in range(0, lw, 9):
        d.line([x + 4, 226, x + 4, ph], fill='#0a0514', width=2); d.polygon([(x + 2, 227), (x + 4, 221), (x + 6, 227)], fill='#0a0514')
    d.rectangle([0, 232, lw, 234], fill='#0a0514')
    up(im).save(f'{out}/near.webp', lossless=True)
