"""Level layouts. Writes levels/w*.json and paints every platform to match."""
import json, math, random, sys
from paint import *

FLOOR = 600

class L:
    def __init__(s, world, name, sub, abilities):
        s.d = dict(world=world, name=name, subtitle=sub, abilities=abilities, spawn=[120, FLOOR], solids=[], hazards=[], movers=[], bouncers=[], enemies=[], inks=[], pages=[], checkpoints=[], hints=[], door=[0, 0])
    def ground(s, x0, x1, y=FLOOR): s.d['solids'].append([x0, y, x1 - x0, 780 - y])
    def block(s, x, y, w, h=34): s.d['solids'].append([x, y, w, h])
    def thorns(s, x, w, y=FLOOR, down=False): s.d['hazards'].append([x, y if down else y - 24, w, 24])
    def walker(s, x, rng, y=FLOOR, speed=70): s.d['enemies'].append(dict(type='walker', x=x, y=y, range=rng, speed=speed))
    def flyer(s, x, y, rng, speed=80): s.d['enemies'].append(dict(type='flyer', x=x, y=y, range=rng, speed=speed))
    def bounce(s, x, y=FLOOR): s.d['bouncers'].append([x, y])
    def slide(s, ax, ay, bx, by, w=170, period=5.0, phase=0.0): s.d['movers'].append(dict(path='line', a=[ax, ay], b=[bx, by], w=w, period=period, phase=phase))
    def orbit(s, x, y, r, w=130, period=6.0, phase=0.0): s.d['movers'].append(dict(path='circle', a=[x, y], r=r, w=w, period=period, phase=phase))
    def inks(s, x0, x1, y, n, arc=0):
        for i in range(n):
            t = i / max(1, n - 1)
            s.d['inks'].append([round(x0 + (x1 - x0) * t), round(y - math.sin(t * math.pi) * arc)])
    def page(s, x, y): s.d['pages'].append([x, y])
    def post(s, x, y=FLOOR): s.d['checkpoints'].append([x, y])
    def hint(s, x, text): s.d['hints'].append([x, text])
    def door(s, x, y=FLOOR): s.d['door'] = [x, y]; s.d['width'] = x + 260

def inkwood():
    l = L(0, 'The Inkwood', 'Stomp the blots. Ride the words.', {})
    l.hint(0, 'A / D to run, Space to jump. Land on blots to squash them.')
    l.ground(0, 900); l.walker(620, 140); l.block(330, 490, 150); l.inks(350, 460, 440, 4)
    l.ground(1040, 1600); l.inks(900, 1040, 500, 3, 60); l.thorns(1260, 90); l.walker(1490, 90)
    l.block(1180, 480, 110); l.block(1360, 370, 130); l.page(1425, 310)
    l.ground(1760, 2300); l.post(1810); l.hint(1780, 'Red inkcaps fling you up high.')
    l.bounce(2040); l.block(2150, 350, 150, 430); l.inks(2040, 2040, 300, 1); l.inks(2170, 2280, 300, 4)
    l.ground(2300, 2560); l.walker(2440, 90)
    l.hint(2400, 'Words are solid here. Hop on the balloon.')
    l.slide(2660, 600, 3260, 600, 200, 7.0); l.inks(2750, 3200, 520, 6, 50)
    l.ground(3360, 3900); l.post(3420); l.walker(3640, 160); l.flyer(3800, 430, 90)
    l.slide(4000, 560, 4000, 330, 170, 5.0); l.block(4140, 340, 220); l.page(4250, 270); l.inks(4160, 4340, 300, 4)
    l.slide(4480, 420, 4760, 420, 150, 4.5); l.ground(4880, 5500); l.thorns(5060, 100); l.walker(5260, 100, speed=100)
    l.bounce(5420); l.block(5520, 340, 160, 440); l.page(5420, 190); l.inks(5420, 5420, 260, 1)
    l.ground(5680, 6250); l.door(6050)
    return l.d

def floorboards():
    l = L(1, 'Under the Floorboards', 'Unfold the paper glider.', dict(glide=True))
    l.hint(0, 'Hold Space while falling to glide on paper.')
    l.ground(0, 640); l.block(380, 480, 140); l.block(560, 370, 150); l.inks(720, 1080, 380, 6)
    l.ground(1150, 1600); l.walker(1330, 120); l.thorns(1490, 70)
    l.hint(1500, 'Spools bounce. Bounce, then glide the long way.')
    l.bounce(1700, 640); l.block(1600, 640, 200, 140); l.block(1820, 300, 120); l.page(1880, 230)
    l.inks(2000, 2550, 280, 7); l.ground(2620, 3150); l.post(2680); l.walker(2920, 150, speed=90); l.flyer(3080, 420, 70)
    l.slide(3270, 560, 3270, 360, 150, 4.0); l.orbit(3600, 430, 110, 150, 6.0); l.page(3600, 210)
    l.ground(3850, 4300); l.post(3900); l.thorns(4060, 90); l.block(4200, 470, 100, 310); l.block(4340, 340, 130, 440)
    l.inks(4560, 5200, 330, 8, -40); l.flyer(4850, 520, 60)
    l.ground(5300, 5750); l.walker(5520, 130); l.bounce(5700); l.block(5800, 320, 180, 460); l.page(5700, 170)
    l.ground(5980, 6500); l.thorns(6120, 80); l.door(6350)
    return l.d

def afterhours():
    l = L(2, 'After Hours', 'Wall jumps and ink dashes in the rain.', dict(walljump=True, dash=True))
    l.hint(0, 'Shift dashes. Jump, then dash across wide gaps.')
    l.ground(0, 500); l.inks(560, 780, 470, 4, 50)
    l.ground(860, 1350, 560); l.walker(1100, 150, 560, 90)
    l.ground(1730, 2150, 540); l.inks(1420, 1660, 440, 4, 40); l.post(1780, 540)
    l.hint(1800, 'Hold toward a wall and jump to climb it.')
    l.block(2150, 230, 140, 550); l.inks(2115, 2115, 300, 1); l.page(2220, 160)
    l.ground(2290, 2700, 560); l.walker(2500, 120, 560, 100); l.flyer(2650, 380, 100)
    l.block(2840, 450, 130, 330); l.block(3110, 330, 130, 450); l.page(3175, 250); l.inks(2860, 2950, 400, 3)
    l.ground(3640, 4100, 520); l.post(3690, 520); l.thorns(3900, 100, 520); l.inks(3320, 3560, 300, 4, 30)
    l.block(4230, 200, 90, 400); l.ground(4100, 4230, 700); l.block(4440, 260, 120, 520)
    l.ground(4700, 5200, 500); l.walker(4950, 160, 500, 120); l.flyer(5300, 380, 40)
    l.ground(5600, 5900, 540); l.ground(6250, 6800, 540); l.thorns(5750, 70, 540); l.page(6080, 340); l.door(6600, 540)
    return l.d

def dreamwalker():
    l = L(3, 'Dreamwalker', 'Which way is down tonight?', dict(flip=True))
    l.hint(0, 'Press E to flip gravity.')
    l.ground(0, 700); l.block(350, 0, 900, 70); l.inks(420, 620, 110, 4)
    l.thorns(560, 60); l.ground(1200, 1800); l.inks(760, 1100, 110, 5); l.walker(1500, 140)
    l.block(1550, 0, 1100, 70); l.thorns(1900, 120, 70, True); l.block(1960, 280, 200, 40); l.page(2060, 230)
    l.ground(2600, 3200); l.post(2660); l.thorns(2860, 220); l.block(2700, 0, 560, 70); l.inks(2860, 3080, 120, 4)
    l.walker(3130, 40)
    l.block(3300, 420, 130, 40); l.block(3420, 120, 160, 40); l.block(3720, 440, 140, 40); l.page(3500, 75)
    l.flyer(3620, 300, 60)
    l.ground(3960, 4500); l.post(4010); l.block(4150, 0, 1100, 70); l.thorns(4250, 140); l.thorns(4600, 100, 70, True); l.ground(4500, 4750)
    l.thorns(4500, 200); l.inks(4300, 4500, 120, 4); l.ground(5050, 5500); l.thorns(5050, 90)
    l.block(5300, 0, 500, 70); l.thorns(5380, 120); l.page(5750, 330); l.slide(5650, 420, 5900, 420, 150, 4.0)
    l.ground(6050, 6600); l.door(6400)
    return l.d

def clockwork():
    l = L(4, 'The Clockwork Eraser', 'Everything you know. Do not stop.', dict(glide=True, walljump=True, dash=True))
    l.d['chase'] = dict(speed=185)
    l.hint(0, 'The Eraser is behind you. RUN.')
    l.ground(0, 800); l.walker(560, 100); l.inks(850, 960, 500, 3, 40)
    l.ground(1010, 1400); l.thorns(1180, 80)
    l.orbit(1580, 480, 80, 150, 5.0); l.orbit(1900, 450, 80, 150, 5.0, 0.5); l.page(1900, 260)
    l.ground(2120, 2600); l.post(2180); l.bounce(2420); l.block(2520, 330, 200, 450); l.inks(2420, 2420, 280, 1)
    l.ground(3150, 3600); l.inks(2780, 3100, 290, 6); l.walker(3380, 140, speed=120); l.page(2950, 250)
    l.block(3720, 450, 120, 330); l.block(3960, 310, 130, 470); l.ground(4380, 4850, 520); l.post(4430, 520); l.thorns(4620, 90, 520)
    l.slide(4970, 500, 5300, 500, 170, 3.6); l.flyer(5180, 340, 80); l.ground(5440, 5900); l.thorns(5600, 100); l.walker(5820, 60)
    l.ground(6250, 6650); l.page(6080, 380); l.inks(5950, 6200, 450, 4, 60)
    l.bounce(6560); l.block(6660, 340, 140, 440); l.ground(7150, 7900); l.inks(6850, 7100, 300, 5); l.door(7700)
    return l.d

WORLD_LOOK = [
    dict(body='#1d4a45', dark='#0e2628', cap='#4f9a6a', tuft='#86c97a', stone=True),
    dict(body='#a5673a', dark='#5e3420', cap='#d99a55', tuft=None, stone=False),
    dict(body='#3a2d63', dark='#1c1538', cap='#e0559f', tuft=None, stone=False),
    dict(body='#9a7bc4', dark='#604a8c', cap='#ffe0ee', tuft='#ffd0e4', stone=False),
    dict(body='#4f6b4c', dark='#24382b', cap='#e0a83a', tuft=None, stone=False),
]

def paint_block(world, w, h, ceiling, seed):
    k = WORLD_LOOK[world]; h = min(h, 760); pad = 16
    s, c = canvas(w + pad * 2, h + pad * 2)
    r = random.Random(seed)
    c.translate(pad, pad)
    if ceiling:
        c.translate(0, h); c.scale(1, -1)
    outline = [(2, 4), (w - 2, 4), (w, h - 4), (w * 0.66, h), (w * 0.33, h - 6), (0, h - 2)]
    wobble_path(c, outline, 3, seed)
    g = cairo.LinearGradient(0, 0, 0, min(h, 200)); g.add_color_stop_rgb(0, *rgb(k['body'])[:3]); g.add_color_stop_rgb(1, *rgb(k['dark'])[:3])
    c.set_source(g); c.fill_preserve(); c.save(); c.clip_preserve(); c.new_path()
    if k['stone']:
        y = 26
        while y < h:
            x = r.uniform(-30, 0)
            while x < w:
                rw = r.uniform(34, 74)
                blob(c, x + rw / 2, y + 14, rw / 2 - 3, 14, rgb(mix(k['body'], '#000000', min(0.6, y / 300 + r.uniform(0, 0.2)))), 3)
                c.set_source_rgba(1, 1, 1, 0.10); c.arc(x + rw / 2 - 6, y + 9, rw * 0.18, math.pi, math.pi * 1.8); c.set_line_width(3); c.stroke()
                x += rw
            y += 30
    elif world == 1:
        for y in range(34, h, 36):
            limb(c, [(0, y), (w, y + r.uniform(-3, 3))], 4, k['dark'])
            for _ in range(int(w / 70)):
                x = r.uniform(0, w); limb(c, [(x, y - 22), (x + 26, y - 20 + r.uniform(-5, 5)), (x + 56, y - 22)], 2, k['dark'])
            x = r.uniform(30, 160)
            while x < w:
                limb(c, [(x, y - 34), (x, y)], 4, k['dark']); blob(c, x - 9, y - 17, 3, 3, '#3a2014', 0); x += r.uniform(130, 260)
    elif world == 2:
        for y in range(34, h, 24):
            for x in range(-20 + (y // 24 % 2) * 20, w, 40):
                c.rectangle(x + 2, y, 36, 20); c.set_source_rgba(*rgb(mix(k['body'], '#e0559f' if r.random() < 0.12 else '#000000', r.uniform(0.05, 0.4)))); c.fill()
                if r.random() < 0.04: c.rectangle(x + 8, y + 3, 14, 14); c.set_source_rgba(*rgb('#ffd27a', 0.9)); c.fill()
    elif world == 3:
        for _ in range(int(w * min(h, 200) / 1400)):
            blob(c, r.uniform(0, w), r.uniform(20, min(h, 260)), r.uniform(10, 30), r.uniform(8, 20), rgb('#ffd3ee', r.uniform(0.08, 0.22)), 0)
    else:
        for x in range(46, w, 110):
            for y in range(70, max(71, min(h, 500)), 110):
                for rr in (34, 22):
                    c.arc(x, y, rr, 0, math.tau); c.set_source_rgba(*rgb('#e0a83a', 0.55)); c.set_line_width(4); c.stroke()
                blob(c, x, y, 7, 7, '#e0a83a', 3)
    for _ in range(int(w * min(h, 220) / 500)):
        blob(c, r.uniform(0, w), r.uniform(10, min(h, 260)), 1.6, 1.6, rgb('#ffffff' if r.random() < 0.4 else '#000000', 0.22), 0)
    c.restore(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # cap
    poly(c, [(-6, 0), (w + 6, -2), (w + 4, 15), (w * 0.75, 20), (w * 0.5, 14), (w * 0.25, 21), (-4, 16)], k['cap'], 5, 2, seed + 1)
    limb(c, [(8, 5), (w - 8, 4)], 3, mix(k['cap'], '#ffffff', 0.5))
    if k['tuft']:
        x = r.uniform(6, 30)
        while x < w - 8:
            if world == 0:
                for dx in (-7, 0, 7): poly(c, [(x + dx - 4, 3), (x + dx * 1.8, r.uniform(-13, -6)), (x + dx + 4, 3)], k['tuft'], 2.5)
            else:
                for dx, rr in ((-10, 8), (2, 11), (14, 7)): blob(c, x + dx, 2, rr, rr * 0.8, k['tuft'], 0)
            x += r.uniform(36, 90)
    return texture(to_image(s), 22, 12, seed)

def paint_thorns(world, w, down):
    s, c = canvas(w + 16, 44)
    c.translate(8, 8)
    if down:
        c.translate(0, 28); c.scale(1, -1)
    col = ['#2a1038', '#c9d8de', '#38f2e0', '#e86aa8', '#d8a040'][world]
    n = max(2, w // 22)
    for i in range(n):
        x = i * w / n
        poly(c, [(x, 28), (x + w / n * 0.55, 0 if i % 2 else 6), (x + w / n, 28)], col, 4)
    return to_image(s)

def paint_mover(world, w):
    s, c = canvas(w + 40, 90)
    c.translate(20, 8)
    if world == 0:  # speech balloon
        blob(c, w / 2, 26, w / 2 + 6, 28, '#fffdf4', 6)
        poly(c, [(w * 0.28, 50), (w * 0.2, 76), (w * 0.44, 52)], '#fffdf4', 5)
        blob(c, w * 0.36, 45, 22, 8, '#fffdf4', 0)
        for k in range(3): blob(c, w / 2 - 22 + k * 22, 26, 5, 5, '#140d14', 0)
        limb(c, [(14, 2), (w - 14, 2)], 6, '#140d14')
    elif world == 4:
        poly(c, [(0, 0), (w, 0), (w - 6, 24), (6, 24)], '#c8963c', 6)
        for x in range(16, w, 28): blob(c, x, 12, 5, 5, '#5a4418', 2)
        blob(c, w / 2, 40, 17, 17, '#8a6a2a', 5); blob(c, w / 2, 40, 5, 5, '#ffd98a', 2)
    else:
        col = ['', '#e8c99a', '#5a5a8a', '#f6d8f0'][world]
        poly(c, [(0, 0), (w, 0), (w - 4, 24), (4, 24)], col, 6, 2, w)
        for x in range(20, w - 8, 34): limb(c, [(x, 6), (x + 12, 18)], 3, mix(col, '#000000', 0.35))
        if world == 1:
            limb(c, [(10, 24), (w / 2, 52), (w - 10, 24)], 3)
    return texture(to_image(s), 16, 10, w)

def build(root):
    for i, d in enumerate([f() for f in (inkwood, floorboards, afterhours, dreamwalker, clockwork)]):
        art = f'{root}/art'
        for n, (x, y, w, h) in enumerate(d['solids']):
            save(paint_block(d['world'], w, h, y <= 0, i * 100 + n), f'{art}/l{i}_s{n}.webp', 90)
        for n, (x, y, w, h) in enumerate(d['hazards']):
            paint_thorns(i, w, y == 70).save(f'{art}/l{i}_h{n}.png')
        for n, m in enumerate(d['movers']):
            paint_mover(i, m['w']).save(f'{art}/l{i}_m{n}.png')
        json.dump(d, open(f'{root}/levels/w{i}.json', 'w'), separators=(',', ':'))
        print(d['name'], d['width'], len(d['solids']), 'solids', len(d['enemies']), 'enemies', len(d['inks']), 'drops', len(d['pages']), 'pages')

if __name__ == '__main__':
    build('..')
