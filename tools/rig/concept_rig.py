"""Cut-out rig for the running pose: the legs are cut from the concept art into thigh and boot pieces and
posed through a real run cycle; the body keeps the original pixels, with a ripple along the trailing cape."""
import math
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFilter

def D(*pts):                 # measured on a 2x zoom that starts at y=300 of the cut-out pose
    return [(x / 2, 300 + y / 2) for x, y in pts]

THIGH = D((515, 385), (640, 345), (720, 372), (600, 545), (500, 560), (443, 525), (425, 445), (470, 425))
SHIN = D((382, 545), (455, 500), (500, 540), (440, 600), (425, 615), (375, 670), (335, 710), (300, 805), (245, 805), (232, 715), (290, 578), (350, 570))
FRONT = D((698, 368), (770, 330), (840, 262), (900, 222), (1045, 232), (1120, 305), (1065, 445), (945, 455), (890, 500), (880, 625), (665, 625), (665, 480), (710, 420))
HIP = D((650, 390))[0]
KNEE = D((470, 522))[0]
SOLE = D((272, 785))[0]
BACK_HEM = D((505, 383), (725, 365), (640, 480), (600, 560), (420, 600), (220, 690), (215, 815), (480, 815), (460, 610), (520, 570), (600, 560))
PAD = 260

def ang(a, b):
    """Degrees from straight down, positive = forward (towards +x)."""
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))

def part(img, poly):
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(.7))
    out = img.copy()
    out.putalpha(Image.fromarray((np.asarray(img.getchannel('A'), np.uint16) * np.asarray(m, np.uint16) // 255).astype(np.uint8)))
    return out

class Rig:
    def __init__(self, pose):
        self.size = (pose.width + PAD * 2, pose.height + PAD * 2)
        base = Image.new('RGBA', self.size); base.paste(pose, (PAD, PAD))
        P = lambda pts: [(x + PAD, y + PAD) for x, y in pts]
        self.thigh, self.shin = part(base, P(THIGH)), part(base, P(SHIN))
        hole = Image.new('L', self.size, 0); d = ImageDraw.Draw(hole)
        for poly in (THIGH, SHIN, FRONT):
            d.polygon(P(poly), fill=255)
        a = np.asarray(base.getchannel('A')).copy(); a[np.asarray(hole) > 0] = 0
        lab, n = ndimage.label(a > 8)
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
        a[~np.isin(lab, 1 + np.nonzero(sizes > 2000)[0])] = 0        # crumbs left round the cut legs
        self.body = base.copy(); self.body.putalpha(Image.fromarray(a))
        self.hip, self.knee, self.sole = [(x + PAD, y + PAD) for x, y in (HIP, KNEE, SOLE)]
        self.thigh_rest, self.shin_rest = ang(self.hip, self.knee), ang(self.knee, self.sole)

    def leg(self, th, bend, far):
        L = math.dist(self.hip, self.knee)
        hip = (self.hip[0] + (26 if far else -6), self.hip[1] - (6 if far else 0))
        knee = (hip[0] + L * math.sin(math.radians(th)), hip[1] + L * math.cos(math.radians(th)))
        out = Image.new('RGBA', self.size)
        for img, pivot, to, turn in ((self.shin, self.knee, knee, th - bend - self.shin_rest), (self.thigh, self.hip, hip, th - self.thigh_rest)):
            r = img.rotate(turn, Image.BICUBIC, center=pivot, translate=(to[0] - pivot[0], to[1] - pivot[1]))
            out.alpha_composite(r)
        if far:
            a = np.asarray(out).astype(np.float32); a[..., :3] *= (.68, .64, .72)
            out = Image.fromarray(a.astype(np.uint8), 'RGBA')
        return out

    def ripple(self, phase, amp):
        a = np.asarray(self.body)
        h, w = a.shape[:2]
        x = np.arange(w) - PAD
        k = np.clip((250 - x) / 250, 0, 1.4)
        shift = np.rint(amp * k * np.sin(x / 42.0 + phase)).astype(int)
        rows = (np.arange(h)[:, None] - shift[None, :]) % h
        return Image.fromarray(a[rows, np.arange(w)[None, :]], 'RGBA')

    def pose(self, near, far, phase=0.0, amp=10.0):
        """Returns the figure and the y of its lowest boot pixel, in cut-out coordinates."""
        legs = self.leg(*far, True); legs.alpha_composite(self.leg(*near, False))
        low = legs.getchannel('A').point(lambda v: 255 if v > 90 else 0).getbbox()[3]
        legs.alpha_composite(self.ripple(phase, amp))
        return legs, low - PAD

# thigh angle, knee bend: contact, down, passing, toe-off, then the leg swings through
RUN = [(36, 14), (16, 42), (-8, 24), (-38, 18), (-46, 80), (-16, 122), (28, 108), (50, 54)]

def cycle(t, keys=RUN):
    n = len(keys); f = (t % 1) * n; i = int(f); k = f - i
    p = [keys[(i + j - 1) % n] for j in range(4)]
    return tuple(.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3) for a, b, c, d in zip(*p))
