"""Level layouts. Writes levels/w*.json and paints every platform to match."""
import importlib, json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles"))
import inkwood_set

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

def arena(l, hp=3):
    """A boss room on the end of the level; the exit is behind the boss."""
    dx, fy = l.d['door']
    a = dx - 40
    end = max(r[0] + r[2] for r in l.d['solids'] if r[1] == fy and r[0] <= dx <= r[0] + r[2])
    if end < a + 1280:
        l.ground(end, a + 1280, fy)
    l.post(a - 80, fy)
    w = l.d['world']
    if w == 1:
        l.bounce(a + 250, fy); l.bounce(a + 1030, fy)
    if w == 3:
        l.block(a, 0, 1280, 70)
    l.d['boss'] = dict(type=w, arena=a, floor=fy, hp=hp)
    l.d['door'] = [a + 1150, fy]
    l.d['width'] = a + 1280
    return l.d

def inkwood():
    l = L(0, 'The Inkwood', 'Stomp the grumps. Ride the clouds.', {})
    l.hint(0, 'A / D to run, Space to jump. Land on grumps to squash them.')
    l.ground(0, 900); l.walker(620, 140); l.block(330, 490, 150); l.inks(350, 460, 440, 4)
    l.ground(1040, 1600); l.inks(900, 1040, 500, 3, 60); l.thorns(1260, 90); l.walker(1490, 90)
    l.block(1180, 480, 110); l.block(1360, 370, 130); l.page(1425, 310)
    l.ground(1760, 2300); l.post(1810); l.hint(1780, 'Red mushrooms fling you up high.')
    l.bounce(2040); l.block(2150, 350, 150, 430); l.inks(2040, 2040, 300, 1); l.inks(2170, 2280, 300, 4)
    l.ground(2300, 2560); l.walker(2440, 90)
    l.hint(2400, 'Catch a ride on the sleepy cloud.')
    l.slide(2660, 600, 3260, 600, 200, 7.0); l.inks(2750, 3200, 520, 6, 50)
    l.ground(3360, 3900); l.post(3420); l.walker(3640, 160); l.flyer(3800, 430, 90)
    l.slide(4000, 560, 4000, 330, 170, 5.0); l.block(4140, 340, 220); l.page(4250, 270); l.inks(4160, 4340, 300, 4)
    l.slide(4480, 420, 4760, 420, 150, 4.5); l.ground(4880, 5500); l.thorns(5060, 100); l.walker(5260, 100, speed=100)
    l.bounce(5420); l.block(5520, 340, 160, 440); l.page(5420, 190); l.inks(5420, 5420, 260, 1)
    l.ground(5680, 6250); l.door(6050)
    return arena(l)

def floorboards():
    l = L(1, 'The Moonlit Keep', 'Spread your cape to glide.', dict(glide=True))
    l.hint(0, 'Hold Space while falling to glide.')
    l.ground(0, 640); l.block(380, 480, 140); l.block(560, 370, 150); l.inks(720, 1080, 380, 6)
    l.ground(1150, 1600); l.walker(1330, 120); l.thorns(1490, 70)
    l.hint(1500, 'Velvet springs bounce. Bounce, then glide the long way.')
    l.bounce(1700, 640); l.block(1600, 640, 200, 140); l.block(1820, 300, 120); l.page(1880, 230)
    l.inks(2000, 2550, 280, 7); l.ground(2620, 3150); l.post(2680); l.walker(2920, 150, speed=90); l.flyer(3080, 420, 70)
    l.slide(3270, 560, 3270, 360, 150, 4.0); l.orbit(3600, 430, 110, 150, 6.0); l.page(3600, 210)
    l.ground(3850, 4300); l.post(3900); l.thorns(4060, 90); l.block(4200, 470, 100, 310); l.block(4340, 340, 130, 440)
    l.inks(4560, 5200, 330, 8, -40); l.flyer(4850, 520, 60)
    l.ground(5300, 5750); l.walker(5520, 130); l.bounce(5700); l.block(5800, 320, 180, 460); l.page(5700, 170)
    l.ground(5980, 6500); l.thorns(6120, 80); l.door(6350)
    return arena(l)

def afterhours():
    l = L(2, 'After Hours', 'Wall jumps and ink dashes under a red moon.', dict(walljump=True, dash=True))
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
    return arena(l)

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
    return arena(l)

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
    return arena(l, 4)

def build(root):
    for i, d in enumerate([f() for f in (inkwood, floorboards, afterhours, dreamwalker, clockwork)]):
        style = importlib.import_module(f'w{i}')
        out = f'{root}/art/w{i}'
        os.makedirs(out, exist_ok=True)
        for n, (x, y, w, h) in enumerate(d['solids']):
            if i == 0:  # organic painted ground; see styles/inkwood_set.py
                inkwood_set.ground(w, h, False, n * 7 + 3).save(f'{out}/s{n}.webp', quality=92, method=4)
            else:
                style.block(w, h, y <= 0, i * 100 + n).save(f'{out}/s{n}.webp', quality=90, method=4)
        for n, (x, y, w, h) in enumerate(d['hazards']):
            style.hazard(w, y == 70).save(f'{out}/h{n}.png')
        for n, m in enumerate(d['movers']):
            style.mover(m['w']).save(f'{out}/m{n}.png')
        json.dump(d, open(f'{root}/levels/w{i}.json', 'w'), separators=(',', ':'))
        print(d['name'], d['width'], len(d['solids']), 'solids')

if __name__ == '__main__':
    build('..')
