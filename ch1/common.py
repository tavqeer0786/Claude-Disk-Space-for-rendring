"""Shared helpers for the example demo: labels, table set, polaroid ending, cast specs, props."""
import math, random
import skia
from pieces import *
from lib import mouth_track

def poplabel(c, s, x, y, t, size=120, v=LIME, rot=-5, font=None, stroke=15):
    if t <= 0: return
    pu = pop(min(t / .3, 1)); c.save(); c.translate(x, y); c.rotate(rot); c.scale(pu, pu)
    label(c, s, 0, 0, size, v, font=font, align='center', stroke=stroke, skew=-0.14 if font is None else 0); c.restore()

def table_base(c, felt='#2F6B45'):
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp(radial(960, 520, 1300, [hx('#F6EED4'), hx('#E6DBB8'), hx('#CDBF98')], [0, .6, 1])))
    for (sx, sy, r, a) in SPECK: c.drawCircle(sx, sy, r, fp('#9A8F6E', a))
    for (ya, yb) in ((-700, 64), (1016, H + 700)): c.drawRect(skia.Rect(-900, ya, W + 900, yb), fp(felt))
    for yy in (64, 1016): line(c, -900, yy, W + 900, yy, LW)

def textlines(c, x0, y0, x1, n, gap=30, v='#8E8878', w=6):
    r = random.Random(int(x0 + y0))
    for i in range(n): c.drawLine(x0, y0 + i * gap, x1 - r.uniform(0, (x1 - x0) * .3), y0 + i * gap, ink(w, v))

def bills(c, x, y, rot, n=3):
    c.save(); c.translate(x, y); c.rotate(rot)
    for a_ in (-16, -4, 9)[:n]:
        c.save(); c.rotate(a_); rect(c, -130, -70, 130, 70, '#6FA36A', LW); rect(c, -108, -50, 108, 50, '#84B67E', LW * .5); circ(c, 0, 0, 26, '#6FA36A', LW * .5)
        label(c, "$", 0, 16, 44, '#3E6B3A', align='center', skew=0); c.restore()
    c.restore()

PONZI = dict(skin='#E3B488', skin_d='#C29066', suit='#C9C0A8', suit_d='#A69D86', shirt='#F4EFE2', tie='#7A1F2B', hair='slick', hair_col='#1A1820',
             moustache=True, hanky='#C8242C', boater=True, hat_col='#E2C47A', hat_band='#23222E')

INVESTOR = dict(skin='#EDC9A2', skin_d='#CDA57B', suit='#4F6B4A', suit_d='#3B5238', shirt='#F4EFE2', tie='#C8242C', bowtie=True, hair='bald',
                hair_col='#9A8F80', glasses=True)

CREATOR = dict(skin='#D19A6A', skin_d='#AF7C50', suit='#2D7D74', suit_d='#22605A', shirt='#1E2230', notie=True, hair='slick', hair_col='#121016')

CROWD = [dict(INVESTOR, suit='#6A4A6A', suit_d='#503650', glasses=False), dict(PONZI, suit='#5B5B66', suit_d='#44444E', boater=False, moustache=False, hanky=None, tie='#D0A548'),
         dict(INVESTOR, suit='#3F5F72', suit_d='#2E4756', hair='slick', hair_col='#6B4A2A'), dict(INVESTOR, suit='#7A5A3C', suit_d='#5E432B'),
         dict(PONZI, suit='#5A6B4A', suit_d='#44523A', boater=False, moustache=False, hanky=None, hair_col='#7A3A20', tie='#2F6B4E'),
         dict(INVESTOR, suit='#8A3A3A', suit_d='#6A2A2A', glasses=False, hair='slick', hair_col='#2A2018'),
         dict(CREATOR, suit='#5A4A8A', suit_d='#44366A', notie=False, tie='#F2C14E', shirt='#F4EFE2', hair_col='#3A2A1A'),
         dict(INVESTOR, suit='#3B4660', suit_d='#2B3348', bowtie=False, tie='#B5653A', glasses=False),
         dict(PONZI, suit='#6E6A5A', suit_d='#55513F', boater=False, hanky=None, moustache=False, hair='bald', hair_col='#C0B8A8', tie='#3F5F72'),
         dict(CREATOR, suit='#9A5A2A', suit_d='#7A441E', hair_col='#1A1A1A')]

def closeup_office(c, dx):
    blur_begin(c, 13); c.save(); c.translate(dx, -200); c.scale(1.5, 1.5); office_bg(c, 0, 5, sign_u=0, plant=True); c.restore(); c.restore()
    night(c, [('pool', 960, 520, 900, .55)], '#4C5CA0')

def polaroid(c, surf, gt, flash, pos, fx, fy, z, text):
    img = surf.makeImageSnapshot(); c.clear(C((12, 12, 22)))
    k = ease_out((gt - flash) / .32)
    c.save(); c.translate(W / 2, H / 2 - 56 * k); c.rotate(-4.0 * k); sc = 1 - .33 * k; c.scale(sc, sc)
    c.drawRect(skia.Rect(-W / 2 - 30, -H / 2 - 30, W / 2 + 70, H / 2 + 200), fp((0, 0, 0), 120, blur=30))
    c.drawRect(skia.Rect(-W / 2 - 44, -H / 2 - 44, W / 2 + 44, H / 2 + 170), fp('#F7F2E6'))
    c.drawImageRect(img, skia.Rect(-W / 2, -H / 2, W / 2, H / 2), skia.SamplingOptions(skia.FilterMode.kLinear))
    c.drawRect(skia.Rect(-W / 2, -H / 2, W / 2, H / 2), ink(4, INK, 160))
    if gt > flash + .3:
        cu = min((gt - flash - .3) / .4, 1); hxs = (pos[0] - fx) * z; hys = (pos[1] - fy) * z
        ring = skia.Path(); ring.addArc(skia.Rect(hxs - 185, hys - 200, hxs + 195, hys + 175), -110, 352.0 * ease(cu)); c.drawPath(ring, ink(18, RED))
    if gt > flash + .68:
        a = min((gt - flash - .68) / .12, 1); label(c, text, -W / 2 + 40, H / 2 + 128, 104, RED, font=FONT_HAND, skew=0, alpha=a)
    c.restore()
    fl = max(0, 1 - (gt - flash) / .22)
    if fl > 0: c.drawRect(skia.Rect(0, 0, W, H), fp('#FFFFFF', 255 * fl))

JEN = dict(skin='#E2B58C', skin_d='#C3946A', suit='#1F1F27', suit_d='#15151B', shirt='#2A2A33', notie=True, hair='slick', hair_col='#2B2A30')

KRESS = dict(skin='#F0CDAA', skin_d='#D2AC86', suit='#2E4A7A', suit_d='#22385E', shirt='#F4EFE2', notie=True, hair='slick', hair_col='#D8C08C', bob=True)

INV1 = dict(INVESTOR, suit='#5A4A7A', suit_d='#44366A', bowtie=False, tie='#F2C14E', hair='slick', hair_col='#3A2A1A', glasses=True)

INV2 = dict(INVESTOR, suit='#2F5A55', suit_d='#22433F', glasses=False, tie='#C8242C', bowtie=True)

def box(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rect(c, -70, -50, 70, 50, '#C9A06A', LW * .8, r=4); c.drawLine(-70, -20, 70, -20, ink(LW * .6))
    rect(c, -40, -78, -10, -50, '#3E9A56', LW * .5); rect(c, 0, -92, 26, -50, '#F4EFE2', LW * .5)  # plant + papers
    c.restore()

def tower_light(c, x):
    lx = 560; cone = cone_path(lx, 310, 80, 760, 780, lean=110)
    night(c, [('path', cone, .92, 24), ('oval', lx + 130, 1010, 520, 120, .85), ('pool', 1350, 720, 380, .95), ('pool', 1350, 380, 520, .55),
              ('pool', x, 610, 340, .62)], '#5A69B6')
    c.drawPath(cone, sp(linear(lx, 310, lx + 110, 1080, [hx('#FFE9A8', 64), hx('#FFE9A8', 12)]), blend=skia.BlendMode.kPlus, blur=20))
    add_light(c, lx, 300, 130, '#FFF0B4', 170); add_light(c, 1350, 720, 360, '#FFD98A', 50); add_light(c, 1350, 180, 300, '#B8F04A', 40)

def calculator(c, x, y):
    rect(c, x - 60, y - 90, x + 60, y, '#2B2B34', LW * .8, r=10); rect(c, x - 46, y - 78, x + 46, y - 52, '#B8F04A', LW * .5, r=4)
    for j in range(3):
        for i in range(3): rect(c, x - 44 + i * 32, y - 44 + j * 14, x - 20 + i * 32, y - 34 + j * 14, '#55556A', 0, r=3)
