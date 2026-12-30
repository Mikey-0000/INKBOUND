"""Pose-to-pose animation: authored keys, eased inbetweens, arcs from splines."""
import math

EASE = dict(
    lin=lambda u: u,
    io=lambda u: u * u * (3 - 2 * u),
    slow_in=lambda u: 1 - (1 - u) ** 2.4,      # arrives gently
    slow_out=lambda u: u ** 2.4,               # leaves gently, then snaps
    over=lambda u: 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2,  # overshoot and settle
    snap=lambda u: 0.0 if u < .999 else 1.0,
)

class Anim:
    def __init__(self, n, keys, fps=14, loop=False, drift=(0, 0)):
        """keys: (frame, {channel: value}, ease-into-next). Channels carry over from the key before."""
        self.n, self.fps, self.loop, self.drift = n, fps, loop, drift
        self.keys = keys

    def poses(self, base):
        full, cur = [], dict(base)
        for t, over, *ease in self.keys:
            cur = dict(cur); cur.pop('smear', None); cur.update(over)
            full.append((t, cur, ease[0] if ease else 'io'))
        if self.loop:
            full.append((self.n, full[0][1], 'io'))
        out = []
        for f in range(self.n):
            i = 0
            while i < len(full) - 1 and full[i + 1][0] <= f:
                i += 1
            t0, a, ease = full[i]
            if i == len(full) - 1 or f <= t0:
                p = dict(a)
                if f != t0:
                    p.pop('smear', None)
                out.append(p); continue
            t1, b, _ = full[i + 1]
            u = EASE[ease]((f - t0) / (t1 - t0))
            m = len(full) - 1
            def key(j):
                if self.loop:
                    return full[j % m][1]
                return full[max(0, min(len(full) - 1, j))][1]
            p = {}
            for ch, va in a.items():
                if ch == 'smear':
                    continue
                vb = b.get(ch, va)
                if isinstance(va, str) or isinstance(va, bool):
                    p[ch] = va
                    continue
                p0, p3 = key(i - 1).get(ch, va), key(i + 2).get(ch, vb)
                if isinstance(va, tuple):
                    p[ch] = tuple(spline1(p0[k], va[k], vb[k], p3[k], u) for k in range(len(va)))
                else:
                    p[ch] = spline1(p0, va, vb, p3, u)
            out.append(p)
        return out

def spline1(p0, p1, p2, p3, u):
    """Catmull-Rom with softened tangents, so paths curve without overshooting wildly."""
    m1, m2 = (p2 - p0) * .35, (p3 - p1) * .35
    if (p1 - p0) * (p2 - p1) <= 0: m1 = 0
    if (p2 - p1) * (p3 - p2) <= 0: m2 = 0
    u2, u3 = u * u, u * u * u
    return (2 * u3 - 3 * u2 + 1) * p1 + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * p2 + (u3 - u2) * m2
