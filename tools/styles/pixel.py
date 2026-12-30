from common import *
R = random.Random(9)
PW, PH = 320, 180
HERO = """
...........KK...........
..........KHHK..........
.........KHHKHK.........
.......KKKHHK.K.........
.....KKHHHHHHKK.........
....KHHPPHHHHHHK........
...KHHPPHHHHHHHHK.......
...KHPHHHKKKKKKHHK......
..KHHPHHKSSSSSSSKK......
..KHHHHKSSSSSSSSSK......
..KHHHHKSSKWSSKWSK......
..KHHHHKSSKKSSKKSK......
..KDHHHKSSKKSSKKSK......
..KDHHHKsRSSSSSRsK......
...KDHHHKsSSKKSsK.......
....KDDHHKKsssKK........
..KKKKRRRRRRRRRK........
KKRRRRRrRRRRRrrK........
KRrrKKKKrrrrrKK.........
.KK..KBBBBGBBBK.........
.....KBbBBBBBKKK........
....KBbBLLLBBKWWK.......
..KKKBbBLGLBBKWWK.......
..KWWKbBLLLBBbKK........
..KWWKbbBBBGbbK.........
...KKKbbbbbbbbK.........
.....KKKKKKKKK..........
......KKK..KKK..........
.....KNNK..KNNK.........
....KNnNK..KNnNNK.......
....KNNNNK.KNNNNK.......
....KKKKKK.KKKKKK.......
"""
PAL = dict(K='#12081a', H='#3b2a5c', P='#8a6ec8', D='#241540', S='#f6e2c0', s='#d9a98a', W='#ffffff', R='#e0324a', r='#8c1538', B='#3a6ea8', b='#24426e', L='#b9813f', G='#ffd45a', N='#8a3226', n='#d0643a')
def sprite(rows, pal):
    lines = [l for l in rows.strip('\n').split('\n')]
    im = Image.new('RGBA', (max(map(len, lines)), len(lines)))
    for y, l in enumerate(lines):
        for x, ch in enumerate(l):
            if ch in pal: im.putpixel((x, y), tuple(int(v * 255) for v in rgb(pal[ch])))
    return im
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
def bands(cols, h, w=PW):
    """Dithered vertical gradient."""
    a = np.zeros((h, w, 3), np.uint8)
    n = len(cols) - 1
    for y in range(h):
        t = y / max(1, h - 1) * n; i = min(int(t), n - 1); f = t - i
        for x in range(w):
            c = cols[i + 1] if f > BAYER[y % 4, x % 4] else cols[i]
            a[y, x] = [int(v * 255) for v in rgb(c)[:3]]
    return Image.fromarray(a).convert('RGBA')
def render():
    im = bands(['#0b0620', '#1c0f3e', '#3a1a5e', '#72285e', '#c4485a'], PH)
    d = ImageDraw.Draw(im)
    for _ in range(90): d.point((R.randrange(PW), R.randrange(90)), fill=R.choice(['#8d7ac0', '#ffffff', '#c8b8ff']))
    # huge moon
    for r, col in ((46, '#6a3a78'), (40, '#a85a80'), (34, '#f4c9a0'), (31, '#ffe6c0')): d.ellipse([228 - r, 46 - r, 228 + r, 46 + r], fill=col)
    for x, y, r in ((216, 36, 7), (240, 52, 9), (222, 62, 4), (244, 30, 4)): d.ellipse([x - r, y - r, x + r, y + r], fill='#edc49c')
    def castle(base, col, lit, seed, hmin, hmax):
        r = random.Random(seed); x = -6
        while x < PW:
            w = r.randint(12, 26); h = r.randint(hmin, hmax); top = base - h
            d.rectangle([x, top, x + w, PH], fill=col)
            if r.random() < .6:
                d.polygon([(x - 2, top), (x + w // 2, top - r.randint(14, 34)), (x + w + 2, top)], fill=col); d.line([(x + w // 2, top - 36), (x + w // 2, top - 14)], fill=col)
            else:
                for k in range(x, x + w, 6): d.rectangle([k, top - 4, k + 2, top], fill=col)
            for wy in range(top + 6, base - 6, 13):
                if r.random() < .3: d.rectangle([x + w // 2 - 1, wy, x + w // 2 + 1, wy + 4], fill=lit); d.point((x + w // 2, wy - 1), fill=lit)
            x += w + r.randint(0, 6)
    castle(128, '#4a2260', '#e8908a', 3, 18, 58)
    castle(150, '#2a1244', '#ffc46a', 8, 14, 44)
    # gothic arcade with stained glass
    stone, hi, lo = '#241a38', '#4a3a64', '#120c22'
    for ax in (6, 98):
        d.rectangle([ax, 40, ax + 58, 152], fill=stone)
        d.pieslice([ax, 12, ax + 58, 70], 180, 360, fill=stone)
        d.pieslice([ax + 9, 24, ax + 49, 66], 180, 360, fill=lo); d.rectangle([ax + 9, 45, ax + 49, 132], fill=lo)
        for i, col in enumerate(['#b8324e', '#e8a03a', '#3a8a8c', '#6a3ab0', '#2a5ab0']):
            for j in range(6):
                c2 = ['#b8324e', '#e8a03a', '#3a8a8c', '#6a3ab0', '#2a5ab0'][(i + j * 2 + ax) % 5]
                x, y = ax + 11 + i * 8, 40 + j * 15
                d.polygon([(x + 3, y), (x + 6, y + 7), (x + 3, y + 14), (x, y + 7)], fill=c2); d.point((x + 2, y + 5), fill='#ffffff')
        d.ellipse([ax + 20, 24, ax + 38, 42], outline='#e8a03a', fill='#b8324e'); d.ellipse([ax + 26, 30, ax + 32, 36], fill='#ffe08a')
        for y in range(44, 150, 9):
            d.line([ax, y, ax + 8, y], fill=lo); d.line([ax + 50, y, ax + 58, y], fill=lo); d.point((ax + 2, y + 2), fill=hi); d.point((ax + 52, y + 2), fill=hi)
        d.line([ax + 8, 45, ax + 8, 132], fill=hi); d.line([ax + 29, 45, ax + 29, 132], fill=lo)
    # banner
    d.polygon([(76, 30), (92, 30), (92, 82), (84, 74), (76, 82)], fill='#8c1538'); d.rectangle([74, 28, 94, 31], fill='#e8a03a'); d.ellipse([80, 44, 88, 52], fill='#ffd45a'); d.line([(84, 52), (84, 66)], fill='#ffd45a')
    def floor(x0, x1, y):
        d.rectangle([x0, y, x1, PH], fill='#2c2246')
        for row in range(y + 7, PH, 9):
            off = (row // 9 % 2) * 9
            for x in range(x0 - off, x1, 18):
                d.rectangle([max(x0, x + 1), row, min(x1, x + 16), row + 7], fill=R.choice(['#3a2e58', '#42345e', '#33284e']))
                d.line([max(x0, x + 1), row, min(x1, x + 16), row], fill='#5c4a80')
        d.rectangle([x0, y, x1, y + 5], fill='#7a66a8'); d.line([x0, y, x1, y], fill='#d8c4ff'); d.line([x0, y + 5, x1, y + 5], fill='#120c22')
        for x in range(x0 + 2, x1, 11): d.rectangle([x, y + 6, x + 3, y + 8], fill='#7a66a8')
        d.rectangle([x0, y, x1, PH], outline='#12081a')
    floor(-1, 168, 150); floor(206, 320, 138)
    glow = Image.new('RGBA', im.size)
    g = ImageDraw.Draw(glow)
    def candle(x, y):
        for r, a in ((16, 26), (10, 40), (5, 70)): g.ellipse([x - r, y - 26 - r, x + r, y - 26 + r], fill=(255, 170, 70, a))
        d.rectangle([x - 1, y - 22, x + 1, y - 1], fill='#e8c070'); d.rectangle([x - 4, y - 2, x + 4, y], fill='#b8862e'); d.rectangle([x - 2, y - 13, x + 2, y - 12], fill='#b8862e')
        d.point((x, y - 23), fill='#12081a'); d.rectangle([x - 1, y - 27, x + 1, y - 24], fill='#ffb03a'); d.point((x, y - 28), fill='#ffe08a'); d.point((x, y - 25), fill='#ffffff')
    for x, y in ((16, 150), (158, 150), (306, 138)): candle(x, y)
    im.alpha_composite(glow); d = ImageDraw.Draw(im)
    # flying spell-books with teeth, a skull that is pleased to see you
    BOOK = """
....WW......WW....
..WWwwW....WwwWW..
.WwwwwwW..WwwwwwW.
.WwwKKwwKKwwKKwwW.
..WwKGKKRRKKGKwW..
...WKKKRRRRKKKW...
....KRRRRRRRRK....
....KRWRWRWRRK....
....KWKWKWKWKK....
....KRRRrrRRRK....
.....KKKKKKKK.....
"""
    bk = sprite(BOOK, dict(K='#12081a', W='#fff2d8', w='#c8b090', R='#a8243e', r='#e86a7a', G='#ffd45a'))
    im.alpha_composite(bk, (178, 82)); im.alpha_composite(bk.transpose(Image.FLIP_LEFT_RIGHT), (70, 96))
    SKULL = """
....KKKKKK....
..KKWWWWWWKK..
.KWWWWWWWWWWK.
.KWKKWWWWKKWK.
KWKKGKWWKGKKWK
KWKKKKWWKKKKWK
KWWKKWKKWKKWWK
.KWWWWKKWWWWK.
..KWKWWWWKWK..
..KWKWKKWKWK..
...KKKKKKKK...
"""
    im.alpha_composite(sprite(SKULL, dict(K='#12081a', W='#e8dcc8', G='#7affc0')), (262, 127))
    hero_im = sprite(HERO, PAL)
    d.ellipse([112, 147, 134, 152], fill='#140c24')
    im.alpha_composite(hero_im, (110, 119))
    # after-images, a signature of the genre
    for i, a in ():
        ghost = hero_im.copy(); arr = np.array(ghost); m = arr[..., 3] > 0; arr[m] = [90, 110, 255, a]
        g2 = Image.new('RGBA', im.size); g2.alpha_composite(Image.fromarray(arr), (110 - i * 13, 119)); g2.alpha_composite(im.crop((0, 0, 0, 0))) if False else None
        mask = Image.new('L', im.size, 255); mask.paste(0, (110, 119), hero_im.split()[3])
        g2.putalpha(ImageChops.multiply(g2.split()[3], mask)); im.alpha_composite(g2)
    d = ImageDraw.Draw(im)
    # ornate HUD
    d.rectangle([6, 6, 86, 20], fill='#12081a', outline='#e8a03a'); d.rectangle([20, 10, 82, 16], fill='#4a1028'); d.rectangle([20, 10, 66, 16], fill='#e0324a'); d.line([20, 11, 66, 11], fill='#ff9a8a')
    d.ellipse([2, 3, 22, 23], fill='#3b2a5c', outline='#ffd45a'); d.ellipse([9, 8, 15, 14], fill='#ffd45a'); d.polygon([(9, 12), (15, 12), (12, 19)], fill='#ffd45a')
    # foreground pillars
    for px in (-8, 300):
        d.rectangle([px, 0, px + 16, PH], fill='#0a0514'); d.rectangle([px - 3, 40, px + 19, 46], fill='#0a0514'); d.line([px + 15, 0, px + 15, PH], fill='#2a1a48')
    return im.convert('RGB').resize((W, H), Image.NEAREST)
