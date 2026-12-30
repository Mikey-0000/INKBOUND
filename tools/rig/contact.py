import sys
from PIL import Image, ImageDraw
import bake
names = sys.argv[2:]
rows = []
for n in names:
    a, ims = bake.frames(n, 0.45)
    w, h = ims[0].size
    row = Image.new('RGBA', (w * min(a.n, 10), h), (150, 180, 165, 255))
    step = max(1, a.n // 10) if a.n > 10 else 1
    for j, i in enumerate(range(0, a.n, step)):
        if j < 10:
            row.alpha_composite(ims[i], (j * w, 0))
    ImageDraw.Draw(row).text((4, 4), n, fill=(0, 0, 0))
    rows.append(row)
page = Image.new('RGBA', (max(r.width for r in rows), sum(r.height for r in rows)), (150, 180, 165, 255))
y = 0
for r in rows:
    page.paste(r, (0, y)); y += r.height
page.save(sys.argv[1])
