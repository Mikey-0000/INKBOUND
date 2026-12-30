"""The courier's animation library: every action as keys, breakdowns and follow-through."""
import math
from anim import Anim
from courier import BASE, cape_root, curl_root, torso_pt, head_center

IDLE = {}
def K(t, ease='io', **over):
    return (t, over, ease)

def cycle(half, n):
    """Build the second half of a walk or run by swapping the near and far limbs."""
    out = list(half)
    for t, p, e in half:
        q = dict(p)
        for a, b in (('lf', 'rf'), ('lfa', 'rfa'), ('lh', 'rh'), ('la', 'ra')):
            va, vb = p.get(a), p.get(b)
            if a in ('lfa', 'rfa', 'la', 'ra'):
                va = va if va is not None else BASE[a]
                vb = vb if vb is not None else BASE[b]
            if a == 'lf' and va is not None: q['rf'], q['lf'] = (va[0] + 6, va[1]), (vb[0] - 6, vb[1])
            elif a == 'lfa': q['rfa'], q['lfa'] = va, vb
            elif a == 'la': q['ra'], q['la'] = va, vb
            elif a == 'lh' and va is not None: q['rh'], q['lh'] = (va[0] + 14, va[1] - 2), (vb[0] - 14, vb[1] + 2)
        out.append((t + n // 2, q, e))
    return out

A = {}

# ---- standing about ---------------------------------------------------------
A['idle'] = Anim(16, [
    K(0), K(6, hip=(0, -59), st=.965, lh=(-61, -53), rh=(65, -55), tilt=.02),
    K(11, hip=(0, -63), st=1.035, lh=(-57, -63), rh=(61, -65), tilt=-.02)], fps=10, loop=True)
A['idle_blink'] = Anim(5, [K(0), K(1, eo=.4), K(2, eo=0), K(3, eo=.5), K(4)], fps=16)
A['idle_look'] = Anim(34, [
    K(0), K(3, 'slow_out', eo=.1), K(6, turn=-.55, pupil=(-6, 2), neck=(-7, 1), tilt=-.1, mouth='flat', eo=1.15),
    K(12, pupil=(-6, -3), brow=-.4, bh=4), K(15, eo=.2, turn=0.0), K(18, 'slow_in', turn=.9, pupil=(6, -4), neck=(9, -4), tilt=.13, eo=1.2, lean=.09),
    K(25, pupil=(6, -5)), K(28, turn=.55, pupil=(3, 3), neck=(0, 0), tilt=.16, mouth='smile', brow=0, bh=0, eo=1), K(33, tilt=0, lean=.02)], fps=12)
A['idle_tap'] = Anim(12, [
    K(0, lh=(-24, -66), rh=(30, -68), lb=30, rb=-30, lshape='fist', rshape='fist', brow=.4, mouth='flat', tilt=.1, pupil=(6, 0)),
    K(3, rf=(40, -10), rfa=-.55, hip=(0, -63), tilt=.12), K(5, 'snap', rf=(40, -10), rfa=.08, hip=(0, -60), tilt=.07),
    K(8, rfa=-.5, hip=(0, -63)), K(10, 'snap', rfa=.08, hip=(0, -60))], fps=12, loop=True)
A['idle_stretch'] = Anim(30, [
    K(0), K(4, 'slow_out', hip=(0, -52), st=.86, lh=(-40, -40), rh=(46, -40), eyes='shut', mouth='flat', tilt=.14),
    K(9, 'over', hip=(0, -70), st=1.24, lh=(-30, -232), rh=(40, -238), lshape='splay', rshape='splay', la=-1.8, ra=-1.3, lb=-10, rb=10, mouth='grit', lf=(-20, -10), rf=(24, -10), tilt=-.14, eyes='squeeze'),
    K(14, lean=-.14, bend=-.6, lh=(-70, -224), rh=(16, -236), mouth='grit'),
    K(19, lean=.16, bend=.6, lh=(-4, -232), rh=(78, -222)),
    K(23, lean=.02, bend=0, hip=(0, -56), st=.9, lh=(-70, -52), rh=(74, -54), lshape='relax', rshape='relax', la=2.3, ra=.7, eyes='happy', mouth='o', mo=.8, tilt=.08, lb=14, rb=-14),
    K(29, st=1.0, hip=(0, -62), lh=(-58, -58), rh=(62, -60), eyes='pie', mouth='smile', mo=1, tilt=0, lf=(-26, -10), rf=(30, -10))], fps=12)
A['idle_yawn'] = Anim(32, [
    K(0), K(4, eo=.45, mouth='o', mo=.5, tilt=.08, brow=-.5),
    K(10, 'slow_in', mouth='yawn', mo=1.15, eyes='shut', tilt=-.3, neck=(-4, -8), st=1.13, hip=(0, -66), rh=(46, -108), rshape='splay', ra=-1.6, rb=-24, lh=(-74, -46), lshape='splay'),
    K(17, mo=.95, tilt=-.33, rh=(58, -104), ra=-1.4), K(19, rh=(46, -108)), K(21, rh=(58, -102), mo=.7),
    K(24, 'over', mouth='wobble', mo=1, tilt=.18, st=.9, hip=(0, -56), rh=(60, -54), rshape='relax', ra=.7, lshape='relax', lh=(-58, -52), rb=-14, neck=(0, 3), eyes='shut'),
    K(27, eyes='pie', eo=.35, st=1, hip=(0, -62), mouth='flat', tilt=.05, brow=0), K(31, eo=1, mouth='smile', tilt=0, neck=(0, 0))], fps=11)
A['surprise'] = Anim(10, [
    K(0, 'slow_out'), K(2, 'over', hip=(0, -52), st=.8, eo=.4, mouth='flat'),
    K(4, hip=(-6, -84), st=1.26, lean=-.14, lf=(-30, -38), rf=(34, -30), lh=(-92, -122), rh=(94, -126), lshape='splay', rshape='splay', la=-2.6, ra=-.5, eo=1.45, mouth='o', mo=1.1, pupil=(2, 0), bh=13, brow=-.6, tilt=-.1, marks='surprise'),
    K(7, hip=(-8, -68), st=1.0, lf=(-34, -10), rf=(30, -10), lh=(-80, -94), rh=(82, -98)),
    K(9, hip=(-8, -62), lh=(-70, -80), rh=(72, -84), eo=1.25, mouth='o', mo=.7, marks='')], fps=14)
A['wave'] = Anim(16, [
    K(0, rh=(74, -160), rb=-28, ra=-1.6, rshape='splay', eyes='happy', mouth='grin', tilt=.12, lh=(-52, -64), hip=(0, -63)),
    K(4, rh=(108, -148), ra=-.9, tilt=.06, hip=(0, -60)), K(8, rh=(74, -162), ra=-1.6, tilt=.12, hip=(0, -63)), K(12, rh=(46, -156), ra=-2.2, tilt=.17, hip=(0, -60))], fps=12, loop=True)

# ---- on the move ------------------------------------------------------------
_walk = [
    K(0, 'lin', hip=(0, -60), rf=(40, -12), rfa=-.3, lf=(-40, -16), lfa=.45, rh=(30, -60), lh=(-30, -64), lean=.07, st=.97, tilt=.02),
    K(2, 'lin', hip=(0, -56), rf=(22, -10), rfa=0, lf=(-42, -32), lfa=.8, rh=(46, -54), lh=(-48, -56), st=.94),
    K(4, 'lin', hip=(0, -64), rf=(-2, -10), lf=(2, -38), lfa=.3, rh=(62, -58), lh=(-56, -62), st=1.01, tilt=-.02),
    K(6, 'lin', hip=(0, -69), rf=(-22, -10), rfa=.15, lf=(32, -26), lfa=-.35, rh=(70, -70), lh=(-62, -72), st=1.05),
]
A['walk'] = Anim(16, cycle(_walk, 16), fps=14, loop=True, drift=(5, 0))
for k in A['walk'].keys: k[1].update(eyes='pie', mouth='smile', rshape='relax', lshape='relax')

_run = [
    # contact, down (squash), push off, flight (stretch)
    K(0, 'lin', hip=(2, -58), rf=(36, -14), rfa=-.35, lf=(-52, -46), lfa=1.0, rh=(-24, -70), lh=(52, -96), lean=.22, st=.94, tilt=.04, ra=2.6, la=-.4),
    K(2, 'lin', hip=(3, -50), rf=(8, -10), rfa=0, lf=(-44, -60), lfa=1.3, rh=(-6, -58), lh=(40, -78), st=.83, tilt=.1),
    K(4, 'lin', hip=(3, -66), rf=(-36, -18), rfa=.6, lf=(22, -52), lfa=.1, rh=(52, -72), lh=(-24, -70), st=1.04, tilt=0, ra=.4, la=2.2),
    K(6, 'lin', hip=(2, -79), rf=(-60, -40), rfa=1.0, lf=(52, -38), lfa=-.4, rh=(90, -102), lh=(-66, -84), st=1.14, tilt=-.07, ra=-.3, la=2.7),
]
A['run'] = Anim(16, cycle(_run, 16), fps=18, loop=True, drift=(13, 0))
for k in A['run'].keys: k[1].update(lshape='fist', rshape='fist', mouth='smile', brow=.15, lb=22, rb=-22)

A['sprint'] = Anim(8, [K(f, 'lin', hip=(14, -62 - (f % 2) * 6), lean=.55, bend=.5, st=1.05 + (f % 2) * .05, wheel=.01 + f / 8 * math.tau,
                        lh=(-82, -74 - (f % 2) * 5), rh=(-44, -96 - ((f + 1) % 2) * 5), la=3.2, ra=3.0, lshape='splay', rshape='splay', lb=-8, rb=8,
                        eo=.75, brow=.9, mouth='grit' if f % 4 < 2 else 'tongue', tilt=-.22, pupil=(6, 2), neck=(8, 4)) for f in range(8)], fps=20, loop=True, drift=(22, 0))

A['start'] = Anim(7, [
    K(0, 'slow_out'), K(2, 'snap', hip=(-18, -50), lean=-.2, st=.8, lf=(-30, -10), rf=(40, -40), rfa=.3, lh=(20, -96), rh=(-60, -84), eyes='squeeze', mouth='grit', tilt=-.1),
    K(3, hip=(20, -64), lean=.62, st=1.34, lf=(-64, -16), lfa=.9, rf=(30, -34), lh=(-86, -88), rh=(94, -92), eyes='pie', brow=.8, smear='body feet hands', tilt=-.2),
    K(6, hip=(6, -58), lean=.3, st=1.0, lf=(-44, -36), rf=(36, -14), lh=(-40, -72), rh=(58, -84), mouth='smile')], fps=20, drift=(9, 0))

A['skid'] = Anim(10, [
    K(0, 'slow_in', hip=(-6, -60), lean=-.1, lf=(-8, -10), rf=(52, -14), rfa=-.4, lh=(-60, -96), rh=(70, -90), eo=1.3, mouth='o', mo=.6),
    K(3, hip=(-20, -46), lean=-.46, st=.86, bend=.4, lf=(10, -10), lfa=-.55, rf=(70, -16), rfa=-.7, lh=(-86, -130), rh=(84, -138), lshape='splay', rshape='splay', la=-2.5, ra=-.7, eyes='squeeze', mouth='grit', tilt=.14, marks='sweat'),
    K(5, hip=(-22, -44), lh=(-98, -104), rh=(62, -150)), K(7, hip=(-18, -48), lh=(-80, -138), rh=(96, -116)),
    K(9, 'io', hip=(-12, -52), lean=-.3, lh=(-90, -112), rh=(80, -132))], fps=16, drift=(6, 0))

A['turn'] = Anim(7, [
    K(0, 'slow_out', turn=-.5, lean=-.18, hip=(-4, -56), st=.9, lf=(-10, -10), rf=(36, -12), lh=(30, -84), rh=(-30, -88), eyes='pie'),
    K(2, 'snap', turn=-.25, st=.82, hip=(0, -52), lh=(52, -100), rh=(-52, -100), mouth='flat'),
    K(3, turn=0.0, lean=0, st=1.16, hip=(0, -68), lf=(-14, -10), rf=(18, -20), lh=(-88, -92), rh=(92, -96), smear='hands', mouth='o', mo=.6),
    K(4, turn=.55, lean=.22, st=1.06, lf=(-40, -20), rf=(36, -10), lh=(-70, -70), rh=(70, -82)),
    K(6, turn=.55, lean=.14, st=.97, hip=(0, -59), lh=(-54, -66), rh=(62, -68), mouth='smile')], fps=18)

# ---- in the air -------------------------------------------------------------
A['antic'] = Anim(3, [
    K(0, 'slow_out', hip=(0, -44), st=.74, lf=(-40, -10), rf=(44, -10), lh=(-82, -40), rh=(86, -40), eyes='squeeze', mouth='grit', lb=26, rb=-26),
    K(1, hip=(0, -38), st=.66, neck=(0, 6)),
    K(2, hip=(0, -70), st=1.3, lf=(-18, -10), rf=(22, -10), lh=(-30, -60), rh=(56, -130), eyes='pie', mouth='o', neck=(0, -4), smear='hands')], fps=24)
A['ascent'] = Anim(6, [
    K(0, 'slow_in', hip=(0, -82), st=1.36, lf=(-16, 4), rf=(14, -4), lfa=.9, rfa=.7, lh=(-52, -44), rh=(52, -206), rshape='fist', ra=-1.5, mouth='grin', turn=.55, tilt=-.14, pupil=(3, -5)),
    K(2, hip=(0, -76), st=1.2, lf=(-28, -18), rf=(22, -30), lh=(-70, -70), rh=(68, -196)),
    K(5, hip=(0, -68), st=1.06, lf=(-40, -28), lfa=.5, rf=(36, -44), rfa=.2, lh=(-80, -100), rh=(80, -164), mouth='smile')], fps=14, drift=(3, -9))
A['apex'] = Anim(6, [
    K(0, hip=(0, -66), st=.96, lean=-.05, lf=(-48, -34), rf=(46, -42), lh=(-94, -112), rh=(96, -120), lshape='splay', rshape='splay', la=-2.9, ra=-.25, eyes='happy', mouth='grin', tilt=-.08),
    K(2, hip=(0, -68), lf=(-52, -40), rf=(50, -46), lh=(-98, -122), rh=(100, -130)),
    K(5, hip=(0, -66), lf=(-44, -30), rf=(42, -36), lh=(-92, -118), rh=(94, -124), tilt=.03)], fps=12, drift=(5, 0))
A['fall'] = Anim(6, [K(f, 'lin', hip=(0, -66), st=1.1 + .03 * math.sin(f * math.tau / 3), lean=-.08, lf=(-36 + 10 * math.cos(f / 6 * math.tau), -12 - 18 * math.sin(f / 6 * math.tau)),
                      rf=(40 - 10 * math.cos(f / 6 * math.tau), -26 + 18 * math.sin(f / 6 * math.tau)), lh=(-86 - 8 * math.cos(f / 3 * math.pi), -150 + 34 * math.sin(f / 3 * math.pi)),
                      rh=(90 + 8 * math.cos(f / 3 * math.pi), -156 - 34 * math.sin(f / 3 * math.pi)), lshape='splay', rshape='splay', la=-2.2, ra=-.9,
                      eo=1.35, mouth='o', mo=.9, bh=10, brow=-.5, pupil=(2, 6), tilt=.06) for f in range(6)], fps=14, loop=True, drift=(2, 11))
A['land'] = Anim(8, [
    K(0, 'snap', hip=(0, -40), st=.66, lf=(-52, -10), rf=(56, -10), lh=(-100, -52), rh=(102, -52), lshape='splay', rshape='splay', la=2.9, ra=.2, eyes='squeeze', mouth='grit', neck=(0, 8)),
    K(2, 'slow_in', hip=(0, -36), st=.64, lh=(-104, -34), rh=(108, -34), neck=(0, 12), tilt=.08),
    K(4, hip=(0, -74), st=1.18, lf=(-34, -10), rf=(38, -10), lh=(-66, -92), rh=(70, -96), eyes='pie', mouth='smile', neck=(0, -5), tilt=-.04, lshape='relax', rshape='relax', la=2.3, ra=.7),
    K(6, hip=(0, -57), st=.94, lh=(-62, -48), rh=(66, -50), neck=(0, 2)), K(7, hip=(0, -62), st=1.0, lf=(-28, -10), rf=(32, -10))], fps=18)
A['land_hard'] = Anim(14, [
    K(0, 'snap', hip=(0, -28), st=.48, lf=(-66, -10), rf=(70, -10), lh=(-112, -34), rh=(116, -34), lshape='splay', rshape='splay', la=2.8, ra=.3, eyes='squeeze', mouth='grit', neck=(0, 16)),
    K(3, hip=(0, -30), st=.52, lh=(-116, -20), rh=(120, -20), mouth='wobble', eyes='x', neck=(0, 14)),
    K(6, 'over', hip=(0, -86), st=1.34, lf=(-22, -26), rf=(26, -32), lh=(-78, -140), rh=(82, -144), eyes='pie', eo=1.4, mouth='o', neck=(0, -12)),
    K(9, hip=(0, -46), st=.78, lf=(-42, -10), rf=(46, -10), lh=(-74, -44), rh=(78, -44), eyes='squeeze', mouth='grit', neck=(0, 6)),
    K(11, hip=(0, -68), st=1.08, eyes='pie', eo=1, lh=(-64, -68), rh=(68, -70), mouth='wobble', lshape='relax', rshape='relax', la=2.3, ra=.7),
    K(13, hip=(0, -62), st=1.0, lf=(-26, -10), rf=(30, -10), lh=(-58, -58), rh=(62, -60), mouth='smile', neck=(0, 0))], fps=16)
A['stomp'] = Anim(8, [
    K(0, 'snap', hip=(0, -48), st=.6, lf=(-20, 2), rf=(22, 2), lh=(-96, -96), rh=(100, -96), eyes='happy', mouth='grin', neck=(0, 8), lshape='splay', rshape='splay'),
    K(2, 'over', hip=(0, -90), st=1.34, lf=(-20, -30), rf=(24, -40), lh=(-60, -60), rh=(48, -214), rshape='fist', ra=-1.5, eyes='happy', tilt=-.14, smear='feet'),
    K(5, hip=(0, -74), st=1.08, lf=(-46, -42), rf=(44, -30), lh=(-86, -110), rh=(70, -196)),
    K(7, hip=(0, -68), st=1.0, lf=(-40, -30), rf=(38, -34), lh=(-84, -112), rh=(84, -150))], fps=16, drift=(3, -7))
A['bounce'] = Anim(9, [
    K(0, 'snap', hip=(0, -34), st=.56, lf=(-56, -10), rf=(60, -10), lh=(-90, -26), rh=(94, -26), eyes='squeeze', mouth='grit', neck=(0, 10)),
    K(2, 'over', hip=(0, -92), st=1.5, lf=(-10, 10), rf=(12, 6), lfa=1.1, rfa=1.0, lh=(-22, -236), rh=(34, -242), lshape='point', rshape='point', la=-1.6, ra=-1.5, eyes='happy', mouth='o', mo=1.1, smear='body feet'),
    K(5, hip=(0, -76), st=1.18, turn=0.0, lf=(-38, -24), rf=(40, -24), lh=(-102, -140), rh=(106, -140), lshape='splay', rshape='splay', la=-2.4, ra=-.7, mouth='grin'),
    K(8, hip=(0, -68), st=1.02, turn=.55, lf=(-44, -34), rf=(42, -40), lh=(-92, -120), rh=(94, -126))], fps=16, drift=(2, -9))
A['wall'] = Anim(8, [
    K(0, 'slow_in', hip=(14, -66), lean=-.24, st=1.08, turn=-.35, lf=(58, -48), lfa=-1.4, rf=(62, -12), rfa=-1.45, rh=(66, -178), lh=(-66, -84), rshape='splay', lshape='splay', ra=-.7, la=2.8, eo=1.3, mouth='grit', pupil=(-4, 4), marks='sweat'),
    K(2, rh=(66, -164), lf=(58, -38), rf=(62, -6), st=1.02),
    K(4, rh=(66, -154), lf=(58, -44), rf=(62, -16), lh=(-78, -108), eyes='squeeze'),
    K(6, rh=(66, -166), lf=(58, -36), rf=(62, -8), lh=(-60, -96), eyes='pie')], fps=12, loop=True, drift=(0, 4))
A['dash'] = Anim(8, [
    K(0, 'snap', hip=(-14, -54), lean=-.28, st=.72, lf=(-20, -20), rf=(30, -30), lh=(-20, -96), rh=(-44, -90), eyes='squeeze', mouth='grit'),
    K(1, hip=(26, -68), lean=1.16, st=1.75, lf=(-112, -46), rf=(-94, -20), lfa=1.3, rfa=1.1, lh=(-60, -96), rh=(150, -96), rshape='fist', ra=0, eyes='pie', eo=.7, brow=1, mouth='o', tilt=-.8, neck=(6, 0), smear='body hands feet'),
    K(3, st=1.5, rh=(136, -94), smear='body'), K(5, hip=(16, -66), lean=.9, st=1.3, lf=(-96, -40), rf=(-72, -22), rh=(120, -96), tilt=-.62),
    K(7, hip=(4, -64), lean=.4, st=1.05, lf=(-58, -34), rf=(-24, -26), rh=(86, -100), lh=(-72, -90), eo=1, brow=.3, tilt=-.2)], fps=20, drift=(20, 0))
A['glide'] = Anim(12, [K(f, 'lin', hip=(3 * math.sin(f / 12 * math.tau), -64 + 4 * math.sin(f / 6 * math.tau)), lean=.1 * math.sin(f / 12 * math.tau), st=1.04,
                        lf=(-22 + 16 * math.sin(f / 12 * math.tau - .9), -14 - 8 * math.sin(f / 6 * math.tau)), rf=(24 + 16 * math.sin(f / 12 * math.tau - 1.4), -6 + 8 * math.sin(f / 6 * math.tau)),
                        lfa=.5, rfa=.4, lh=(-34, -228), rh=(46, -230), lshape='fist', rshape='fist', la=-1.6, ra=-1.5, lb=-18, rb=18, eyes='happy', mouth='grin', tilt=.06 * math.sin(f / 12 * math.tau + .6)) for f in range(12)], fps=12, loop=True, drift=(8, 2))
A['ride'] = Anim(10, [K(f, 'lin', hip=(5 * math.sin(f / 10 * math.tau), -50 - 10 * abs(math.sin(f / 10 * math.tau))), lean=.22 * math.sin(f / 10 * math.tau), st=.92 + .14 * abs(math.sin(f / 10 * math.tau)),
                       lf=(-50, -10), rf=(52, -10), lh=(-106, -110 + 40 * math.sin(f / 10 * math.tau)), rh=(104, -190 - 30 * math.sin(f / 10 * math.tau - 1.0)), lshape='splay', rshape='fist', la=2.9, ra=-1.3,
                       mouth='grin', eyes='happy' if f % 10 > 4 else 'pie', lb=24, rb=-24) for f in range(10)], fps=14, loop=True, drift=(7, 0))

# ---- moments ----------------------------------------------------------------
A['celebrate'] = Anim(34, [
    K(0, 'slow_out'), K(4, hip=(0, -40), st=.68, lf=(-42, -10), rf=(46, -10), lh=(-70, -36), rh=(74, -36), eyes='squeeze', mouth='grit'),
    K(7, hip=(0, -128), st=1.34, turn=-.3, lf=(-20, -58), rf=(24, -50), lh=(-60, -190), rh=(56, -268), lshape='splay', rshape='splay', eyes='happy', mouth='grin', smear='body'),
    K(10, hip=(0, -148), st=1.0, turn=0.0, lf=(-58, -90), rf=(60, -90), lh=(-110, -190), rh=(112, -200), la=-2.3, ra=-.8, prop=''),
    K(13, hip=(0, -126), turn=.55, lf=(-46, -62), rf=(30, -76), lh=(-84, -110), rh=(52, -232), rshape='fist', ra=-1.5, prop='letter'),
    K(16, 'snap', hip=(0, -42), st=.68, lf=(-50, -10), rf=(52, -10), lh=(-86, -60), rh=(60, -150), lshape='fist'),
    K(20, 'over', hip=(0, -66), st=1.1, lf=(-40, -10), rf=(34, -26), rfa=-.3, lh=(-24, -70), lb=30, rh=(56, -228), lean=-.1, tilt=-.14),
    K(24, hip=(0, -60), st=.98, rh=(54, -220), tilt=.1), K(28, hip=(0, -66), st=1.05, rh=(58, -232), tilt=-.1), K(33, hip=(0, -61), st=1.0, rh=(55, -224), tilt=.02)], fps=14)
A['hurt'] = Anim(10, [
    K(0, 'snap', hip=(-10, -74), lean=-.5, st=1.34, turn=0.0, lf=(-40, -52), rf=(62, -44), lh=(-104, -160), rh=(100, -164), lshape='splay', rshape='splay', eyes='x', mouth='yawn', mo=.7, tilt=-.2, smear='body'),
    K(2, hip=(-16, -76), lean=-.66, st=.78, lh=(-112, -118), rh=(112, -104), lf=(-58, -36), rf=(70, -30)),
    K(4, hip=(-14, -72), lean=-.42, st=1.16, turn=.55, lh=(-90, -160), rh=(86, -90)),
    K(6, lean=-.3, st=.9, lh=(-100, -100), rh=(94, -150), mouth='wobble'), K(9, hip=(-6, -66), lean=-.12, st=1.02, lf=(-36, -22), rf=(40, -18), lh=(-72, -90), rh=(74, -90), eyes='squeeze')], fps=16)
A['recover'] = Anim(30, [
    K(0, 'snap', hip=(4, -26), st=.55, lean=.35, lf=(-64, -12), rf=(62, -12), lfa=-.5, rfa=-.5, lh=(-70, -12), rh=(84, -12), eyes='spiral', mouth='wobble', tilt=.3, marks='stars', wind=(0, 0.0), lshape='relax'),
    K(4, tilt=-.25, wind=(0, 1.6), lean=-.15), K(8, tilt=.3, wind=(0, 3.3), lean=.3), K(12, tilt=-.2, wind=(0, 5.0), lean=-.1),
    K(14, hip=(0, -54), st=.9, lean=0, eyes='squeeze', mouth='grit', tilt=0, marks='', lf=(-30, -10), rf=(34, -10), lfa=0, rfa=0, lh=(-56, -50), rh=(60, -50)),
    # shake it off: the whole head blurs side to side
    K(16, 'snap', turn=-.8, tilt=-.3, neck=(-12, 0)), K(17, 'snap', turn=.9, tilt=.3, neck=(12, 0), smear=''), K(18, 'snap', turn=-.8, tilt=-.3, neck=(-12, 0)), K(19, 'snap', turn=.9, tilt=.28, neck=(10, 0)),
    K(20, 'snap', turn=-.6, tilt=-.2, neck=(-8, 0)), K(22, turn=.55, tilt=.05, neck=(0, 0), eyes='pie', eo=1.3, mouth='o', mo=.6, hip=(0, -66), st=1.08),
    K(26, eo=1, eyes='happy', mouth='grin', rh=(52, -108), rshape='fist', ra=-1.6, st=.96, hip=(0, -58)), K(29, eyes='pie', mouth='smile', rh=(62, -60), rshape='relax', ra=.7, hip=(0, -62), st=1)], fps=13)
A['read_letter'] = Anim(20, [
    K(0, rh=(34, -100), lh=(-16, -88), prop='letter', rshape='fist', lshape='relax', la=-.3, ra=-2.6, tilt=.16, pupil=(5, 6), mouth='flat', lean=.04),
    K(6, pupil=(-2, 7), tilt=.2), K(10, pupil=(6, 7), mouth='smile', hip=(0, -60)), K(14, eyes='happy', mouth='grin', tilt=.05, hip=(0, -66), st=1.06), K(19, eyes='happy', tilt=.12, hip=(0, -62), st=1)], fps=10)
A['determined'] = Anim(14, [
    K(0, eo=1.35, mouth='o', mo=.5, bh=10, brow=-.7, pupil=(2, 0)),
    K(4, eyes='shut', mouth='flat', bh=0, brow=.3, hip=(0, -54), st=.9, tilt=.12),
    K(7, 'over', eyes='pie', eo=.8, brow=1.25, bh=-3, mouth='grit', st=1.1, hip=(0, -68), lean=.1, tilt=-.06, rh=(70, -128), rshape='fist', ra=-1.4, rb=-30, lh=(-70, -74), lshape='fist'),
    K(10, mouth='grin', rh=(84, -138)), K(13, rh=(78, -132))], fps=12)

# ---- follow-through ---------------------------------------------------------
def chain_step(chain, root, lengths, wind, stiff):
    chain[0] = root
    for i in range(1, len(chain)):
        px, py = chain[i]; ax, ay = chain[i - 1]
        dx, dy = wind; d = math.hypot(dx, dy) or 1
        tx, ty = ax + dx / d * lengths, ay + dy / d * lengths
        k = stiff * (1 - i * .09)
        px += (tx - px) * k; py += (ty - py) * k
        d = math.hypot(px - ax, py - ay) or 1
        chain[i] = (ax + (px - ax) / d * lengths, min(-4.0, ay + (py - ay) / d * lengths))

def follow(anim, poses):
    """Secondary action, worked out straight ahead: cape, scarf end, hood curl and satchel lag behind."""
    dvx, dvy = anim.drift
    first = poses[0]
    r = cape_root(first)
    cape = [(r[0] - i * 17, r[1] + i * 9) for i in range(7)]
    t0 = torso_pt(first, -18, -42)
    tail = [(t0[0] - 22, t0[1] + 6), (t0[0] - 40, t0[1] + 14)]
    curl, cvel, sat, svel = -1.2, 0.0, 0.0, 0.0
    prev = head_center(first)
    out = []
    runs = 4 if anim.loop else 1
    if not anim.loop:
        for _ in range(8):
            chain_step(cape, cape_root(first), 25, (-.35 - dvx * .16, 1.0 - dvy * .12), .5)
    for run in range(runs):
        out = []
        for n, p in enumerate(poses):
            h = head_center(p)
            # how fast he is really moving: authored travel plus the pose's own motion
            mx, my = h[0] - prev[0] + dvx, h[1] - prev[1] + dvy
            prev = h
            flap = math.sin((n + run * len(poses)) / max(4.0, len(poses) / 2.0) * math.tau)
            wind = (-.35 - mx * .12, 1.0 - my * .11 + flap * (.08 + abs(mx) * .012))
            chain_step(cape, cape_root(p), 25, wind, .62)
            troot = torso_pt(p, -18, -42)
            tl = [troot] + tail
            chain_step(tl, troot, 21, (-.8 - mx * .1, .7 - my * .12 - flap * .12), .55)
            tail = tl[1:]
            want = -1.15 - max(-1.3, min(1.0, mx * .05)) + max(-1.2, min(1.2, my * .06))
            cvel = cvel * .55 + (want - curl) * .42
            curl += cvel
            svel = svel * .6 + (-mx * .02 + my * .025 - sat) * .35
            sat += svel
            out.append(dict(cape=list(cape), scarf=list(tail), curl=curl, satchel=max(-.7, min(.7, sat))))
    return out

def build(name):
    a = A[name]
    poses = a.poses(BASE)
    return a, poses, follow(a, poses)
