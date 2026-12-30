"""Ink-and-paint primitives: every outline is slightly hand-wobbled, shapes are cel shaded."""
import math, random
import cairo

INK = (0.08, 0.05, 0.07)

def hexc(h, a=1.0):
    if not isinstance(h, str):
        return (h[0], h[1], h[2], a)
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def shade(h, k):
    r, g, b, _ = hexc(h)
    return (r * k, g * k, b * k * 1.04, 1.0)

def spline(c, pts, closed=True):
    n = len(pts)
    c.move_to(*pts[0])
    for i in range(n if closed else n - 1):
        p0 = pts[i - 1] if closed or i > 0 else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if closed:
        c.close_path()

class Pen:
    """A cairo context plus the 'boil': a different tiny wobble on every drawing."""
    def __init__(self, c, seed=0, wobble=1.0):
        self.c, self.r, self.w = c, random.Random(seed), wobble
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)

    def j(self, pts):
        return [(x + self.r.uniform(-1, 1) * self.w, y + self.r.uniform(-1, 1) * self.w) for x, y in pts]

    def shape(self, pts, fill, lw=6, cel=0.78, light=(-7, -8), closed=True):
        c = self.c; pts = self.j(pts)
        spline(c, pts, closed)
        if cel:
            c.save(); c.clip_preserve()
            c.set_source_rgba(*shade(fill, cel)); c.fill()
            c.translate(*light); spline(c, pts, closed); c.set_source_rgba(*hexc(fill)); c.fill(); c.restore()
            c.new_path(); spline(c, pts, closed)
        else:
            c.set_source_rgba(*hexc(fill)); c.fill_preserve()
        if lw:
            c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()
        else:
            c.new_path()

    def oval(self, x, y, rx, ry, fill, lw=6, ang=0, cel=0.0, n=10):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for i in range(n):
            a = i / n * math.tau
            px, py = math.cos(a) * rx, math.sin(a) * ry
            pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
        self.shape(pts, fill, lw, cel, (-rx * .18, -ry * .2))

    def dot(self, x, y, rx, ry, col=INK, a=1.0):
        c = self.c
        c.save(); c.translate(x, y); c.scale(max(.1, rx), max(.1, ry)); c.arc(0, 0, 1, 0, math.tau); c.restore()
        c.set_source_rgba(*col[:3], a); c.fill()

    def line(self, pts, w=5, col=INK, a=1.0):
        c = self.c; pts = self.j(pts)
        spline(c, pts, False); c.set_source_rgba(*col[:3], a); c.set_line_width(w); c.stroke()

    def hose(self, a, m, b, w, fill=None):
        """A rubber-hose limb: ink, or a coloured tube with an ink edge."""
        c = self.c
        a, b = self.j([a, b])
        c.move_to(*a); c.curve_to(*m, *m, *b); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()
        if fill:
            c.move_to(*a); c.curve_to(*m, *m, *b); c.set_source_rgba(*hexc(fill)); c.set_line_width(w - 8); c.stroke()
