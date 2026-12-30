"""Menu paper: cards, tickets and buttons."""
from paint import *

def paper_panel(out, name, w, h, fill, seed):
    s, c = canvas(w, h)
    poly(c, [(20, 22), (w - 14, 18), (w - 8, h - 12), (24, h - 8)], rgb('#140d14', 0.55), 0, 3, seed)
    poly(c, [(8, 10), (w - 24, 6), (w - 20, h - 24), (12, h - 18)], fill, 6, 2.5, seed + 1)
    im = texture(to_image(s), 18, 14, seed)
    im.save(f'{out}/{name}.png')

def build(out):
    paper_panel(out, 'card', 760, 560, '#f6ead0', 11)
    paper_panel(out, 'strip', 760, 76, '#f6ead0', 21)
    for k, col in enumerate(['#8fd8a0', '#ffc070', '#9a8cff', '#ffb0d0', '#e8c060']):
        paper_panel(out, f'ticket{k}', 220, 190, col, 30 + k)
    paper_panel(out, 'button', 420, 74, '#fff8e4', 41)
    paper_panel(out, 'button_on', 420, 74, '#ffd23a', 41)

if __name__ == '__main__':
    build('../art')
