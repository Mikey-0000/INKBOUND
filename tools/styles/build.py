"""Writes each world's art set into art/w<n>/."""
import os, sys, importlib
from common import *
import bosses

def build(world, root):
    m = importlib.import_module(f'w{world}')
    out = f'{root}/art/w{world}'; os.makedirs(out, exist_ok=True)
    m.backgrounds(out)
    for name, n in POSES.items():
        for f in range(n):
            m.hero(name, f).save(f'{out}/hero_{name}{f}.png')
    for f in range(4):
        m.walker(f).save(f'{out}/walker_{f}.png'); m.flyer(f).save(f'{out}/flyer_{f}.png'); m.drop(f).save(f'{out}/drop{f}.png')
    for i in (0, 1):
        m.bouncer(i).save(f'{out}/bounce{i}.png'); m.post(i).save(f'{out}/post{i}.png'); m.heart(i).save(f'{out}/heart{i}.png')
    m.door().save(f'{out}/door.png'); m.page().save(f'{out}/page.png')
    if hasattr(m, 'eraser'):
        m.eraser().save(f'{out}/eraser.png')

if __name__ == '__main__':
    for w in ([int(a) for a in sys.argv[1:]] or range(5)):
        build(w, '../..'); bosses.build(w, '../..'); print('world', w + 1)
