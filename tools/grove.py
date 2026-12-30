"""Chapter One, page 1: The Forgotten Grove. One description of the geometry
writes both the collision for all four difficulties and the paintings."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'paint'))
ROOT = os.path.join(HERE, '..')

W, H = 6360, 1440
E, N, HARD, X = 0, 1, 2, 3
ALL = (E, N, HARD, X)

# ---- what every difficulty shares (painted into the terrain)
EARTH = [  # walkable ground lines
    [(0, 1180), (420, 1180), (620, 1120), (820, 1120), (960, 1180), (1100, 1180)],
    [(1400, 1180), (1720, 1180), (1860, 1130), (2100, 1130), (2250, 1180), (2600, 1180)],
    [(3960, 1180), (4200, 1180)],
    [(4900, 1180), (5100, 1180), (5340, 1045), (5500, 1045)],
    [(5800, 640), (6360, 640)],
]
BRANCHES = [  # (top line, thickness)
    ([(380, 1010), (600, 992)], 40), ([(660, 885), (880, 868)], 38),
    ([(1150, 905), (1360, 890)], 46),
    ([(1440, 1062), (1590, 1056)], 34), ([(1600, 940), (1750, 936)], 34),
    ([(1420, 824), (1570, 818)], 34), ([(1610, 712), (1770, 712)], 34),
    ([(1470, 600), (1620, 598)], 34), ([(1710, 492), (1980, 480), (2300, 472)], 52),
    ([(2370, 565), (2560, 652)], 38),
    ([(1220, 700), (1400, 700)], 30),                       # floor of the hidden hollow
    ([(4150, 980), (4360, 962)], 34), ([(4480, 882), (4720, 878)], 36),
    ([(5560, 932), (5710, 928)], 34), ([(5390, 820), (5540, 822)], 34), ([(5590, 712), (5750, 702)], 34),
]
DECKS = [  # the small folk's bridges and platforms
    [(2600, 1180), (2750, 1214), (2900, 1180)],
    [(2960, 1108), (3120, 1108)],
    [(3320, 862), (3520, 862)],
    [(3090, 736), (3210, 736)],
]
STONES = [[(1160, 1172), (1222, 1172)], [(1288, 1160), (1352, 1160)]]
CEILINGS = [[1800, 940, 300, 50]]          # the root arch over the low path
WATER = [[1100, 1246, 300], [2600, 1330, 1360], [4200, 1300, 700], [5500, 1330, 300]]

# ---- moving boughs and the erased things
MOVERS = [dict(path='line', a=[3232, 1096], b=[3232, 858], w=110, period=5.0, phase=0.0)]
SWITCH = [3478, 826, 1]                     # the paint lantern
BRIDGE = dict(p=[[3120, 1180], [3970, 1180]], sw=1)
PHANTOMS = {   # (x0, x1, y, period, share of the time it exists, phase)
    E:    [(4230, 4400, 1120, 0, 1, 0), (4440, 4610, 1060, 0, 1, 0), (4660, 4830, 1120, 0, 1, 0)],
    N:    [(4250, 4380, 1120, 6.0, .78, 0.0), (4455, 4585, 1050, 6.0, .78, .3), (4660, 4790, 1120, 6.0, .78, .6)],
    HARD: [(4280, 4375, 1115, 4.4, .62, 0.0), (4475, 4565, 1035, 4.4, .62, .28), (4675, 4765, 1110, 4.4, .62, .56)],
    X:    [(4290, 4360, 1110, 3.6, .55, 0.0), (4490, 4550, 1020, 3.6, .55, .3), (4690, 4750, 1105, 3.6, .55, .6)],
}
EXTRA = {      # safety boards on Storybook
    E: [[(1096, 1188), (1404, 1188)], [(2596, 1196), (2966, 1196)], [(5500, 1085), (5640, 1085)]],
}
ERASED = [(3560, 1150, 520, 330), (4550, 1050, 560, 420), (5650, 1250, 240, 220)]   # colour rubbed away

def walker(x, y, r, speed=60): return dict(type='walker', x=x, y=y, range=r, speed=speed)
def hopper(x, y, r, speed=70, period=1.7): return dict(type='hopper', x=x, y=y, range=r, speed=speed, period=period)
def charger(x, y, r, period=3.6, phase=0.0): return dict(type='charger', x=x, y=y, range=r, speed=0, period=period, phase=phase)
def spitter(x, y, aim, period=3.2, phase=0.0): return dict(type='spitter', x=x, y=y, range=0, speed=0, aim=aim, period=period, phase=phase)
def moth(x, y, r, speed=70): return dict(type='flyer', x=x, y=y, range=r, speed=speed)

ENEMIES = {
    E:    [walker(700, 1120, 70, 45), walker(2420, 1180, 90, 45), walker(5000, 1180, 60, 45)],
    N:    [walker(700, 1120, 80), walker(1960, 1130, 120), moth(2040, 400, 150), walker(2420, 1180, 110),
           walker(4060, 1180, 80), walker(5000, 1180, 70, 75)],
    HARD: [walker(700, 1120, 80, 80), charger(1960, 1130, 110), moth(2040, 400, 190, 100), hopper(2420, 1180, 120),
           spitter(3050, 1108, -1, 3.4), walker(4060, 1180, 90, 90), charger(5000, 1180, 80, 3.2), moth(5640, 620, 110)],
    X:    [hopper(700, 1120, 80, 90, 1.3), charger(1960, 1130, 115, 2.9), moth(2040, 400, 220, 130), moth(1600, 520, 100, 90), hopper(2420, 1180, 140, 100, 1.3),
           spitter(3050, 1108, -1, 2.6), spitter(3380, 862, -1, 3.0, .5), charger(4060, 1180, 90, 2.8), spitter(4870, 1180, -1, 2.8), hopper(5000, 1180, 70, 90, 1.2), moth(5640, 620, 130, 110)],
}
THORNS = {HARD: [[1500, 1156, 70], [2160, 1158, 60]], X: [[300, 1156, 64], [1500, 1156, 90], [2150, 1158, 80]]}
CHECKS = {E: [(1470, 1180), (1800, 480), (2500, 1180), (3360, 862), (4000, 1180), (4960, 1180), (5850, 640)],
          N: [(2500, 1180), (4000, 1180), (5850, 640)], HARD: [(2500, 1180), (4000, 1180)], X: [(2500, 1180), (4960, 1180)]}
PAGES = [[1262, 660], [3150, 694], [4640, 838]]
SEAL = {HARD: [1950, 896], X: [3060, 600]}             # a mastery seal off the easy path
BOUNCERS = [[1040, 1180]]
HINTS = [(0, 'A / D to run, Space to jump. The old boughs will hold you.'), (900, 'Red caps fling you high.'),
         (2620, 'Something rubbed the bridge out. The folk kept a paint lantern up high.'), (3980, 'Faded boughs come and go. Watch the pencil lines.')]

def inks():
    out = []
    def arc(x0, x1, y, n, h=0):
        for i in range(n):
            t = i / max(1, n - 1); out.append([round(x0 + (x1 - x0) * t), round(y - math.sin(t * math.pi) * h)])
    arc(240, 360, 1140, 3); arc(420, 560, 952, 4); arc(700, 850, 828, 4); arc(1040, 1040, 900, 1); arc(1180, 1330, 1110, 3, 40)
    arc(1480, 1560, 1018, 2); arc(1780, 2250, 436, 8); arc(1880, 2040, 1086, 4); arc(2660, 2840, 1140, 4)
    arc(3232, 3232, 800, 1); arc(3600, 3900, 1136, 5); arc(4200, 4330, 918, 3); arc(4500, 4600, 838, 2)
    arc(5180, 5420, 990, 4, 30); arc(5400, 5520, 778, 3); arc(5900, 6050, 596, 3)
    return out

def level(d):
    ledges = [dict(p=[list(p) for p in line], kind='earth') for line in EARTH]
    ledges += [dict(p=[list(p) for p in line], kind='branch') for line, _ in BRANCHES]
    ledges += [dict(p=[list(p) for p in line], kind='deck') for line in DECKS]
    ledges += [dict(p=[list(p) for p in line], kind='stone') for line in STONES]
    ledges.append(dict(BRIDGE, kind='restored'))
    for x0, x1, y, per, share, phase in PHANTOMS[d]:
        l = dict(p=[[x0, y], [x1, y]], kind='phantom')
        if per: l['cycle'] = [per, share, phase]
        ledges.append(l)
    for line in EXTRA.get(d, []):
        ledges.append(dict(p=[list(p) for p in line], kind='safety'))
    hazards = [[x + 12, y + 18, w - 24, 200] for x, y, w in WATER] + [[x, y, w, 24] for x, y, w in THORNS.get(d, []) if w]
    return dict(world=0, grove=1, name='The Forgotten Grove', subtitle='Page one of the Forgotten Inkwood.', abilities={},
                width=W, height=H, spawn=[140, 1180], solids=CEILINGS, hazards=hazards, ledges=ledges, movers=MOVERS, bouncers=BOUNCERS,
                enemies=ENEMIES[d], inks=inks(), pages=PAGES, checkpoints=[list(c) for c in CHECKS[d]], seal=SEAL.get(d, []),
                switches=[SWITCH], hints=[list(h) for h in HINTS], door=[6140, 640], thorns=[t for t in THORNS.get(d, []) if t[2]],
                water=WATER, erased=ERASED,
                # waypoints the test solver visits, in order
                route=[[900, 1180 - 28], PAGES[0], [2100, 452], [2500, 1152], [3232, 1000], PAGES[1], SWITCH[:2], [4040, 1152], PAGES[2], [4990, 1152], [5450, 1017]])

def gate(d):
    """The Sanctuary gate: where the Acorn King waits until page three is painted."""
    ledges = [dict(p=[[0, 600], [1540, 600]], kind='earth')]
    return dict(world=0, grove=2, name='The Sanctuary Gate', subtitle='The Acorn King bars the way.', abilities={},
                width=1280, height=720, spawn=[70, 600], solids=[], hazards=[], ledges=ledges, movers=[], bouncers=[], enemies=[], inks=[], pages=[],
                checkpoints=[], hints=[], door=[1150, 600], boss=dict(type=0, arena=0, floor=600, hp=3), route=[], switches=[], seal=[], thorns=[], water=[], erased=[])

def write():
    for d in ALL:
        json.dump(level(d), open(f'{ROOT}/levels/grove_{d}.json', 'w'), separators=(',', ':'))
    json.dump(gate(0), open(f'{ROOT}/levels/gate.json', 'w'), separators=(',', ':'))

if __name__ == '__main__':
    write()
    if '--levels' not in sys.argv:
        import grove_art
        grove_art.build()
