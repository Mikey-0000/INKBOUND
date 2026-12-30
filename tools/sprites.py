"""Characters, enemies, pickups and interface pieces. Drawn at 2x."""
import math, random
from paint import *

def shoe(c, x, y, rot=0):
    blob(c, x, y, 17, 11, '#7a2b28', 5, rot)
    blob(c, x + 3, y - 4, 8, 3, rgb('#ffffff', 0.35), 0, rot)

def glove(c, x, y):
    blob(c, x, y, 11, 11, '#fdfaf0', 5)
    limb(c, [(x - 4, y - 2), (x + 5, y - 4)], 2.5)

def hero(pose, f):
    """Pip the courier, facing right. 200x200, feet at (100, 180)."""
    s, c = canvas(200, 200)
    t = f / 8 * math.tau
    bob, lean, sx, sy = 0, 0, 1, 1
    feet, hands = [(84, 172), (116, 172)], [(66, 138), (134, 138)]
    eyes_closed = False
    if pose == 'idle':
        bob = math.sin(f / 4 * math.tau) * 3; eyes_closed = f == 3
    elif pose == 'run':
        bob = -abs(math.sin(t)) * 9; lean = 0.14
        feet = [(100 + math.cos(t) * 30, 172 - max(0, math.sin(t)) * 24), (100 - math.cos(t) * 30, 172 - max(0, -math.sin(t)) * 24)]
        hands = [(100 - math.cos(t) * 40, 134 + abs(math.sin(t)) * 6), (100 + math.cos(t) * 40, 134)]
    elif pose == 'jump':
        sx, sy = 0.9, 1.1; feet = [(80, 160), (120, 150)]; hands = [(58, 112), (146, 92)]
    elif pose == 'fall':
        sx, sy = 1.04, 0.96; feet = [(78, 168), (122, 164)]; hands = [(52, 108), (150, 108)]
    elif pose == 'dash':
        sx, sy = 1.3, 0.78; lean = 0.3; feet = [(52, 160), (68, 172)]; hands = [(48, 130), (156, 126)]
    elif pose == 'wall':
        lean = -0.12; feet = [(124, 160), (128, 182)]; hands = [(140, 96), (70, 140)]
    elif pose == 'glide':
        feet = [(86, 170), (108, 176)]; hands = [(70, 70), (132, 70)]
    elif pose == 'hurt':
        lean = -0.3; feet = [(76, 160), (126, 166)]; hands = [(46, 100), (152, 104)]
    if pose == 'glide':
        poly(c, [(20, 58), (100, 18), (182, 50), (100, 44)], '#fdf3d8', 5)
        limb(c, [(100, 20), (100, 44)], 3); limb(c, [(56, 44), (70, 70)], 3); limb(c, [(144, 40), (132, 70)], 3)
    # scarf tail
    wave = math.sin(t if pose == 'run' else f) * 10
    tail = 82 if pose in ('run', 'dash') else 52
    lift = -26 if pose == 'fall' else 0
    c.move_to(92, 112 + bob); c.curve_to(70, 100 + bob, 96 - tail * 0.7, 128 + wave + lift, 92 - tail, 104 + wave + lift)
    c.line_to(96 - tail, 130 + wave + lift); c.curve_to(70, 140 + wave, 76, 128, 96, 130 + bob); c.close_path(); fill_stroke(c, '#ef4a32', 5)
    for foot, hip in zip(feet, [(90, 146), (110, 146)]):
        limb(c, [(hip[0], hip[1] + bob), ((hip[0] + foot[0]) / 2 - 4, (hip[1] + foot[1]) / 2), foot], 10); shoe(c, foot[0] + 4, foot[1])
    c.save(); c.translate(100, 150 + bob); c.rotate(lean); c.scale(sx, sy); c.translate(-100, -150)
    limb(c, [(82, 122), (64, 122), (hands[0][0], hands[0][1] - bob)], 9)
    # body: ink-blue coat
    c.move_to(80, 112); c.curve_to(68, 140, 66, 158, 72, 160); c.curve_to(92, 170, 112, 168, 130, 158); c.curve_to(132, 138, 124, 118, 118, 112); c.close_path(); fill_stroke(c, '#2b5d8c', 6)
    blob(c, 90, 128, 7, 18, rgb('#7fc0e8', 0.5), 0, 0.2)
    limb(c, [(82, 114), (122, 150)], 7, '#8a5a2e'); poly(c, [(104, 140), (132, 136), (136, 160), (108, 165)], '#c98a45', 5); blob(c, 121, 150, 3.5, 3.5, '#ffe08a', 2)
    # head: big ink-drop with a curl
    c.move_to(100, 32); c.curve_to(112, 10, 138, 18, 128, 34); c.curve_to(122, 28, 116, 34, 122, 42)
    c.curve_to(152, 52, 158, 112, 112, 120); c.curve_to(62, 130, 46, 78, 70, 50); c.curve_to(80, 38, 92, 40, 100, 32); c.close_path(); fill_stroke(c, '#221a2e', 6)
    c.move_to(96, 56); c.curve_to(126, 44, 152, 66, 146, 90); c.curve_to(140, 114, 100, 116, 84, 100); c.curve_to(70, 84, 76, 62, 96, 56); c.close_path(); fill_stroke(c, '#fff1d6', 5)
    for ex, rx in ((106, 9), (132, 7.5)):
        if pose == 'hurt':
            limb(c, [(ex - 7, 70), (ex + 7, 84)], 5); limb(c, [(ex + 7, 70), (ex - 7, 84)], 5)
        elif eyes_closed:
            limb(c, [(ex - 7, 80), (ex, 84), (ex + 7, 80)], 4)
        else:
            blob(c, ex, 78, rx, 13, '#140d14', 0); blob(c, ex + 2.5, 72, 3.5, 4.5, '#ffffff', 0)
    blob(c, 98, 97, 8, 5, rgb('#ff6a5a', 0.55), 0)
    if pose in ('jump', 'glide', 'dash'): blob(c, 122, 99, 7, 8, '#7a2030', 3)
    else: limb(c, [(113, 96), (122, 104), (132, 95)], 4)
    blob(c, 72, 64, 6, 14, rgb('#9d8ac4', 0.6), 0, 0.5)
    poly(c, [(76, 108), (100, 118), (128, 108), (126, 124), (100, 132), (78, 122)], '#ef4a32', 5, 1.5, 3)
    limb(c, [(120, 124), (140, 130), (hands[1][0], hands[1][1] - bob)], 9)
    c.restore()
    for h in hands:
        glove(c, *h)
    return to_image(s)

def eyes(c, pts, r=10, angry=True):
    for k, (x, y) in enumerate(pts):
        blob(c, x, y, r, r * 1.2, '#fff6dc', 4); blob(c, x + 3, y + 2, r * 0.45, r * 0.6, '#140d14', 0)
        if angry:
            d = 1 if k == 0 else -1
            limb(c, [(x - r - 2, y - r - 5 - d * 3), (x + r + 2, y - r - 5 + d * 3)], 5)

def walker(world, f):
    s, c = canvas(140, 120)
    q = math.sin(f / 4 * math.tau); h = 4 * q
    for k, fx in enumerate((48, 92)):
        blob(c, fx + (q * 7 if k else -q * 7), 108, 15, 9, '#140d14', 0)
    if world == 0:  # ink blot
        c.move_to(16, 100); c.curve_to(10, 40 - h, 50, 18 - h, 70, 24 - h); c.curve_to(120, 18 - h, 132, 70, 124, 100); c.curve_to(100, 112, 40, 112, 16, 100); c.close_path(); fill_stroke(c, '#3a1f52', 6)
        blob(c, 44, 46 - h, 14, 9, rgb('#c59bff', 0.5), 0, -0.5)
    elif world == 1:  # thimble beetle
        c.move_to(24, 100); c.curve_to(26, 20 - h, 50, 18 - h, 70, 18 - h); c.curve_to(94, 18 - h, 116, 30, 116, 100); c.close_path(); fill_stroke(c, '#9fb4bd', 6)
        for yy in range(28, 56, 11):
            for xx in range(46, 100, 13): blob(c, xx, yy - h, 3, 3, '#5c727e', 0)
        poly(c, [(16, 92), (124, 92), (124, 104), (16, 104)], '#c9d8de', 5)
    elif world == 2:  # alley pigeon
        blob(c, 66, 70 - h, 46, 36, '#6a7196', 6); blob(c, 90, 40 - h, 26, 26, '#8a92b8', 6)
        poly(c, [(110, 36 - h), (136, 46 - h), (110, 54 - h)], '#ffb03a', 5); blob(c, 48, 76 - h, 28, 18, '#3f466a', 5, 0.3)
        eyes(c, [(86, 36 - h), (106, 36 - h)], 8); return to_image(s)
    elif world == 3:  # drowsy puff
        for dx, dy, rr in ((-30, 8, 28), (0, -10, 38), (32, 6, 29), (0, 16, 34)):
            blob(c, 70 + dx, 66 + dy - h, rr, rr, '#d8b8f0', 6)
        for dx, dy, rr in ((-30, 8, 25), (0, -10, 35), (32, 6, 26), (0, 16, 31)):
            blob(c, 70 + dx, 66 + dy - h, rr, rr, '#d8b8f0', 0)
    else:  # wind-up mouse
        blob(c, 68, 72 - h, 50, 32, '#c8963c', 6); blob(c, 92, 42 - h, 17, 17, '#8a6a2a', 6)
        limb(c, [(40, 48 - h), (30, 22 - h)], 7); blob(c, 20, 18 - h, 14, 8, '#e8c060', 5); blob(c, 42, 18 - h, 14, 8, '#e8c060', 5)
    eyes(c, [(62, 62 - h), (94, 62 - h)])
    limb(c, [(66, 88 - h), (80, 80 - h), (94, 88 - h)], 5)
    return to_image(s)

def flyer(world, f):
    s, c = canvas(160, 110)
    flap = [-28, -10, 22, -10][f]
    cols = ['#2f6b58', '#a8603a', '#5a3a8c', '#e88ab8', '#8a6a2a']
    for d in (-1, 1):
        c.move_to(80 + d * 18, 55); c.curve_to(80 + d * 40, 20 + flap, 80 + d * 66, 26 + flap, 80 + d * 76, 40 + flap)
        c.curve_to(80 + d * 60, 46 + flap, 80 + d * 52, 66 + flap * 0.5, 80 + d * 18, 70); c.close_path(); fill_stroke(c, cols[world], 5)
    blob(c, 80, 60, 30, 32, mix(cols[world], '#140d14', 0.55), 6)
    poly(c, [(60, 34), (56, 10), (76, 30)], '#140d14', 0); poly(c, [(100, 34), (104, 10), (84, 30)], '#140d14', 0)
    eyes(c, [(68, 56), (94, 56)], 9)
    poly(c, [(72, 76), (78, 86), (82, 76), (86, 86), (90, 76)], '#fff6dc', 3)
    return to_image(s)

def pickups(out):
    for f in range(8):
        s, c = canvas(64, 64)
        w = abs(math.cos(f / 8 * math.pi)) * 0.7 + 0.3
        c.save(); c.translate(32, 34); c.scale(w, 1); c.translate(-32, -34)
        c.move_to(32, 6); c.curve_to(40, 22, 52, 30, 52, 42); c.curve_to(52, 66, 12, 66, 12, 42); c.curve_to(12, 30, 24, 22, 32, 6); c.close_path(); fill_stroke(c, '#ffc93a', 5)
        blob(c, 24, 40, 5, 9, rgb('#ffffff', 0.8), 0, 0.3); c.restore()
        to_image(s).save(f'{out}/drop{f}.png')
    s, c = canvas(100, 110)
    poly(c, [(20, 14), (66, 14), (82, 30), (82, 96), (20, 96)], '#fff6dc', 5, 1, 2)
    poly(c, [(66, 14), (66, 30), (82, 30)], '#d8c9a0', 4)
    pts = [(51 + math.cos(k * math.pi / 5 - math.pi / 2) * (24 if k % 2 == 0 else 11), 60 + math.sin(k * math.pi / 5 - math.pi / 2) * (24 if k % 2 == 0 else 11)) for k in range(10)]
    poly(c, pts, '#ef4a32', 4)
    to_image(s).save(f'{out}/page.png')
    for lit in (0, 1):  # checkpoint: courier's postbox
        s, c = canvas(100, 150)
        poly(c, [(44, 70), (58, 70), (60, 146), (42, 146)], '#6a4326', 5)
        c.move_to(18, 82); c.line_to(18, 46); c.curve_to(18, 8, 82, 8, 82, 46); c.line_to(82, 82); c.close_path(); fill_stroke(c, '#ef4a32' if lit else '#6b7280', 6)
        poly(c, [(32, 48), (68, 48), (68, 58), (32, 58)], '#140d14', 0)
        limb(c, [(82, 62), (82, 20 if lit else 78)], 5); poly(c, [(82, 18), (98, 26), (82, 36)] if lit else [(82, 70), (96, 78), (82, 86)], '#ffd23a', 4)
        to_image(s).save(f'{out}/post{lit}.png')
    s, c = canvas(130, 170)  # goal: a doorway torn into the page
    poly(c, [(20, 166), (24, 50), (46, 16), (88, 14), (108, 46), (112, 166)], '#fff6dc', 7, 4, 5)
    g = cairo.RadialGradient(66, 100, 6, 66, 100, 76); g.add_color_stop_rgb(0, 1, 1, 0.85); g.add_color_stop_rgb(0.5, 1, 0.75, 0.3); g.add_color_stop_rgb(1, 0.9, 0.3, 0.25)
    wobble_path(c, [(34, 162), (38, 56), (54, 32), (82, 32), (96, 54), (98, 162)], 3, 8); c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    to_image(s).save(f'{out}/door.png')
    for f in range(2):  # bouncer: springy inkcap
        s, c = canvas(130, 80)
        sq = f * 14
        poly(c, [(50, 44 + sq), (80, 44 + sq), (88, 78), (42, 78)], '#f3e3c0', 5)
        c.move_to(8, 46 + sq); c.curve_to(14, -6 + sq * 1.6, 116, -6 + sq * 1.6, 122, 46 + sq); c.curve_to(96, 60 + sq, 34, 60 + sq, 8, 46 + sq); c.close_path(); fill_stroke(c, '#ef4a32', 6)
        for x, y, r in ((36, 26, 10), (70, 16, 13), (100, 32, 7)): blob(c, x, y + sq, r, r * 0.7, '#ffe9a8', 3)
        to_image(s).save(f'{out}/bounce{f}.png')
    for k, col in enumerate(['#d8ffd0', '#ffe6b0', '#ff7ad9', '#fff3a6', '#5affb0']):
        glow_sprite(128, col).save(f'{out}/glow{k}.png')
    for full in (0, 1):  # health: ink bottles
        s, c = canvas(64, 76)
        poly(c, [(22, 6), (42, 6), (42, 22), (56, 34), (56, 70), (8, 70), (8, 34), (22, 22)], '#d8e4ea', 5)
        if full:
            poly(c, [(13, 40), (51, 36), (51, 65), (13, 65)], '#ef4a32', 0); blob(c, 20, 50, 3, 9, rgb('#ffffff', 0.7), 0)
        poly(c, [(19, 2), (45, 2), (45, 14), (19, 14)], '#8a5a2e', 4)
        to_image(s).save(f'{out}/heart{full}.png')

def paper_panel(out, name, w, h, fill, seed):
    s, c = canvas(w, h)
    poly(c, [(20, 22), (w - 14, 18), (w - 8, h - 12), (24, h - 8)], rgb('#140d14', 0.55), 0, 3, seed)
    poly(c, [(8, 10), (w - 24, 6), (w - 20, h - 24), (12, h - 18)], fill, 6, 2.5, seed + 1)
    im = texture(to_image(s), 18, 14, seed)
    im.save(f'{out}/{name}.png')

def build(out):
    for pose, n in (('idle', 4), ('run', 8), ('jump', 1), ('fall', 1), ('dash', 1), ('wall', 1), ('glide', 1), ('hurt', 1)):
        for f in range(n):
            hero(pose, f).save(f'{out}/hero_{pose}{f}.png')
    for w in range(5):
        for f in range(4):
            walker(w, f).save(f'{out}/walker{w}_{f}.png'); flyer(w, f).save(f'{out}/flyer{w}_{f}.png')
    pickups(out)
    paper_panel(out, 'card', 760, 560, '#f6ead0', 11)
    paper_panel(out, 'strip', 760, 76, '#f6ead0', 21)
    for k, col in enumerate(['#8fd8a0', '#ffc070', '#9a8cff', '#ffb0d0', '#e8c060']):
        paper_panel(out, f'ticket{k}', 220, 190, col, 30 + k)
    paper_panel(out, 'button', 420, 74, '#fff8e4', 41)
    paper_panel(out, 'button_on', 420, 74, '#ffd23a', 41)
