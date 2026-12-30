"""The Inkwood prologue: one continuous showcase stretch. Writes levels/show.json and its ground art."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'styles'))
import inkwood_set

solids = [
    [0, 600, 2410, 180],      # the meadow
    [1270, 440, 200, 30],     # ledge above the springy mushroom
    [2410, 320, 1190, 460],   # the high bank, reached by the old tree's arms
    [4496, 320, 554, 460],    # beyond the erased bridge
    [6300, 500, 1100, 280],   # across the ravine
]
inks = [[x, 540] for x in range(520, 700, 45)] + [[1150, y] for y in (420, 370)] + [[x, 390] for x in (1310, 1370, 1430)]
inks += [[2190, 440], [2325, 350]] + [[x, 270] for x in range(2560, 2720, 45)] + [[x, 270] for x in range(3700, 4400, 112)]
inks += [[5300, 308], [5500, 322], [5700, 343], [5900, 371], [6100, 405]] + [[x, 440] for x in range(6500, 6800, 50)]
level = dict(world=0, name='Prologue', subtitle='A letter for the old oak.', abilities={}, spawn=[300, 600], solids=solids, hazards=[], movers=[],
             bouncers=[[1150, 600]], enemies=[], inks=inks, pages=[[1420, 385]], checkpoints=[], hints=[[3440, 'Jump on the paint pot!']],
             door=[-2000, 600], width=7400, artdir='show', nobirds=True,
             clear=[[1650, 2750], [3400, 3620], [6800, 7300]],
             marks=[['mark_house', 560.0, 650.0, 0.8], ['mark_mill', 3150.0, 640.0, 1.0], ['mark_village', 4900.0, 660.0, 0.95], ['mark_arch', 6700.0, 670.0, 1.0]])

def build():
    out = os.path.join(ROOT, 'art', 'show'); os.makedirs(out, exist_ok=True)
    for i, (x, y, w, h) in enumerate(solids):
        inkwood_set.ground(w, h, False, i * 13 + 5).save(f'{out}/s{i}.webp', quality=92)
    json.dump(level, open(os.path.join(ROOT, 'levels', 'show.json'), 'w'), separators=(',', ':'))

if __name__ == '__main__':
    build()
