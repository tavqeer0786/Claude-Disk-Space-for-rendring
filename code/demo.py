"""Example: 1:38 fast-cut story video timed to a user-supplied voiceover ($VID_PROJECT/vo_tight.wav).
CUTS and every T(gt, ...) time come from the word timestamps of THAT voiceover (asr_ts.py). Re-derive them for a new voice."""
import sys, os, json, math, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, skia
import pieces
from pieces import *
from common import *
import soundfile as sf
pieces.CAL[:] = ['NOV', '2026']
D = os.environ.get("VID_PROJECT", os.path.expanduser("~/vid/project")); OUT = f"{D}/shots"; FR = f"{D}/frames"
VO_LEN = 95.38

# (kind, start, end) — cut times follow the voice (word timestamps from the transcript)
CUTS = [("rooftop", 0.0), ("card1", 4.1), ("calendar", 6.45), ("stamp", 12.0), ("farewell", 14.85), ("card2", 17.95), ("portrait", 19.95),
        ("normal", 23.95), ("orgchart", 27.35), ("podium", 30.2), ("desk", 31.75), ("empty", 34.6), ("kress", 38.0), ("money", 40.95),
        ("badges", 43.75), ("ticker", 47.05), ("inv1", 49.55), ("inv2", 53.05), ("card3", 56.85), ("counting", 58.35), ("cannon", 61.75),
        ("pour", 65.75), ("cobweb", 69.5), ("boom", 74.4), ("globe", 76.45), ("jclose", 80.5), ("board", 82.45), ("walk", 85.9), ("final", 90.6)]
FLASH = 94.95; END = FLASH + 2.8
SH = [dict(kind=k, s0=t, s1=(CUTS[i + 1][1] if i + 1 < len(CUTS) else END)) for i, (k, t) in enumerate(CUTS)]

# character dialogue clips are cut out of the tightened voiceover so their mouths can lip-sync
for _k, _a, _b in (("inv1", 49.55, 53.05), ("inv2", 53.05, 56.7)):
    if not os.path.exists(f"{D}/{_k}.wav"):
        _s, _sr = sf.read(f"{D}/vo_tight.wav"); sf.write(f"{D}/{_k}.wav", _s[int(_a * _sr):int(_b * _sr)], _sr)
MT = {k: mouth_track(f"{D}/{k}.wav") for k in ("inv1", "inv2")}
def spk(k, gt, t0):
    i = int(round((gt - t0) * FPS)); tr = MT[k]; return tr[i] if 0 <= i < len(tr) else None
def T(gt, t0): return gt - t0

_cache = {}
def cached(name, draw):
    if name not in _cache:
        s = skia.Surface(W + 600, H + 400); cc = s.getCanvas(); cc.translate(300, 200); draw(cc); _cache[name] = s.makeImageSnapshot()
    return _cache[name]


# ------------------------------------------------------------------ labels in screen space (slots) + cinematic look
LABELS = []; BEATS = {}
def tl(c, txt, slot, t, style="lime", row=0):
    if t <= 0: return
    LABELS.append((txt, slot, t, style, row))

YEL = '#F2C94C'
def draw_labels(c, gt):
    for (txt, slot, t, style, row) in LABELS:
        if style == 'world': continue
        f = skia.Font(FONT_HAND, 84); w = f.measureText(txt); bw, bh = w + 64, 112
        x0 = 60 if slot == "TL" else W - 60 - bw; y0 = 50 + row * 110
        u = min(t / .18, 1.0); sc = .7 + .3 * back(u, 2.0); a = min(t / .06, 1.0)
        c.save(); c.translate(x0 + bw / 2, y0 + bh / 2); c.scale(sc, sc); c.translate(-bw / 2, -bh / 2)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(4, 6, bw + 4, bh + 6), 16, 16), fp((0, 0, 0), 90 * a, blur=8))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(0, 0, bw, bh), 16, 16), fp('#1B1B22', 240 * a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(0, 0, bw, bh), 16, 16), ink(4, '#000000', 255 * a))
        c.drawString(txt, 32, bh / 2 + 30, f, fp(YEL, 255 * a)); c.restore()

def tape(c, txt, x, y, rot, t, size=46, col_=None):
    """yellow masking-tape sticker in the scene"""
    if t <= 0: return
    LABELS.append((txt, "", t, "world", 0))
    f = skia.Font(FONT_HAND, size); w = f.measureText(txt); bw, bh = w + 44, size * 1.45
    u = min(t / .18, 1.0); sc = .6 + .4 * back(u, 2.2)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    p = skia.Path(); p.moveTo(-bw / 2, -bh / 2)
    for k in range(9): p.lineTo(-bw / 2 + bw * k / 8, -bh / 2 + (4 if k % 2 else 0))
    for k in range(9): p.lineTo(bw / 2 - (4 if k % 2 else 0), -bh / 2 + bh * k / 8)
    for k in range(9): p.lineTo(bw / 2 - bw * k / 8, bh / 2 - (4 if k % 2 else 0))
    for k in range(9): p.lineTo(-bw / 2 + (4 if k % 2 else 0), bh / 2 - bh * k / 8)
    p.close()
    c.drawPath(p, fp((0, 0, 0), 70, blur=6)); c.drawPath(p, fp(col_ or '#F4D03F')); c.drawPath(p, ink(3, '#000000', 160))
    c.drawString(txt, -w / 2, size * .34, f, fp(INK)); c.restore()

def plaque(c, txt, x, y, t):
    if t <= 0: return
    u = back(min(t / .2, 1), 2.0); f = skia.Font(FONT_HAND, 50); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.scale(u, u); rect(c, -w / 2 - 30, -40, w / 2 + 30, 36, '#C9A24A', LW * .7, r=6); rect(c, -w / 2 - 18, -30, w / 2 + 18, 26, '#E0BE6A', 2, r=4)
    c.drawString(txt, -w / 2, 16, f, fp('#3A2A10')); c.restore()

def puff(c, x, y, t, s=1.0, col_='#E8E4DA'):
    if t <= 0 or t > .7: return
    u = t / .7; rr = random.Random(int(x + y))
    for k in range(9):
        a = k / 9 * 2 * math.pi + rr.uniform(-.3, .3); d = 90 * s * ease_out(u)
        c.drawCircle(x + d * math.cos(a), y + d * .6 * math.sin(a), (40 + 30 * rr.random()) * s * (.4 + .8 * u), fp(col_, 255 * (1 - u)))
        c.drawCircle(x + d * math.cos(a), y + d * .6 * math.sin(a), (40 + 30 * rr.random()) * s * (.4 + .8 * u), ink(4, INK, 200 * (1 - u)))

def hang_lamp(c, x, y=210, col_='#2F5A3A'):
    line(c, x, -700, x, y - 60, 6, INK)
    p = skia.Path(); p.moveTo(x - 30, y - 60); p.lineTo(x + 30, y - 60); p.lineTo(x + 90, y); p.lineTo(x - 90, y); p.close(); shape(c, p, col_, LW * .8)
    c.drawCircle(x, y + 8, 22, fp('#FFF4C8')); c.drawCircle(x, y + 8, 22, ink(3))
def lamp_cone(x, y=210, w=520, bottom=1000):
    return ('path', skia.Path.Polygon([(x - 80, y), (x + 80, y), (x + w, bottom), (x - w, bottom)], True), .85, 40)

# ------------------------------------------------------------------ palettes / sets
def sunset_sky(c, h=860):
    c.drawRect(skia.Rect(-2000, -1500, W + 2000, H + 1500), sp(linear(0, -100, 0, h, [hx('#2A2A6E'), hx('#7A4A9A'), hx('#E07A6A'), hx('#F6C27A')], [0, .4, .75, 1])))
    for (x, y, s) in ((300, 260, 1.4), (1300, 180, 1.1), (1650, 420, .9)): cloud(c, x, y, s, '#F2A0A0', 140)
    c.drawCircle(1500, 720, 70, fp('#FFE3A0', 230))

def skyline(c, base, col_='#3A2E6A', lit='#FFD98A', seed=3):
    r = random.Random(seed); x = -300
    while x < W + 300:
        w = r.uniform(90, 200); h = r.uniform(120, 300)
        c.drawRect(skia.Rect(x, base - h, x + w, base + 400), fp(col_))
        for j in range(int(h // 46)):
            for i in range(int(w // 38)):
                if r.random() < .3: c.drawRect(skia.Rect(x + 10 + i * 38, base - h + 14 + j * 46, x + 24 + i * 38, base - h + 34 + j * 46), fp(lit, 200))
        x += w + r.uniform(-4, 8)

def chip(c, x, y, s=1.0, glow=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    if glow: c.drawCircle(0, 0, 220, fp('#B8F04A', 70 * glow, blur=40))
    for i in range(9):
        for sx in (-1, 1): line(c, sx * 120, -80 + i * 20, sx * 150, -80 + i * 20, 8, INK); line(c, -80 + i * 20, sx * 120, -80 + i * 20, sx * 150, 8, INK)
    rect(c, -125, -125, 125, 125, '#2F8A4E', LW, r=14); rect(c, -70, -70, 70, 70, '#1E2A22', LW * .8, r=8)
    c.drawRect(skia.Rect(-60, -60, 60, 60), fp('#B8F04A', 40)); c.restore()

def day_office(c):
    c.drawRect(skia.Rect(-900, -600, W + 900, 820), fp('#D7E0E6'))
    for i in range(-14, 48): c.drawLine(i * 90, -600, i * 90, 820, ink(3, '#C9D3DA'))
    c.drawRect(skia.Rect(-900, 820, W + 900, H + 600), fp('#8A97B0')); line(c, -900, 820, W + 900, 820, LW)
    rect(c, 1350, 120, 1800, 560, '#9FD0F0', LW)
    c.save(); c.clipRect(skia.Rect(1350, 120, 1800, 560)); skyline(c, 560, '#7A9AC0', '#E8F4FF', 12); c.restore()
    line(c, 1575, 120, 1575, 560, LW)

def boardroom(c):
    day_office(c)
    rect(c, 300, 140, 1100, 520, '#FBFAF2', LW, r=8)
    c.drawOval(skia.Rect(200, 1000, 1700, 1080), fp((0, 0, 0), 60, blur=14))
    rect(c, 200, 760, 1700, 820, '#6E4426', LW, r=10)
    for x in (300, 1600): rect(c, x - 14, 820, x + 14, 1040, '#5A3824', LW * .8)

def stage_spot(c, col_='#2A2440'):
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp(col_))
    for i in range(-12, 40): c.drawLine(i * 90, -700, i * 90, 820, ink(14, '#241F38'))
    c.drawRect(skia.Rect(-900, 820, W + 900, H + 700), fp('#5A3A2A')); line(c, -900, 820, W + 900, 820, LW)

def finish_bright(c):  # gentle warm dusk wash instead of full night
    pass

# ------------------------------------------------------------------ shots
def sh_rooftop(c, gt, S):
    c.drawImage(cached("sunset", lambda cc: (sunset_sky(cc), skyline(cc, 900, '#4A3A7A', '#FFD98A', 5))), -300, -200)
    for k in range(6): rect(c, 820, 830 - k * 44, 1100, 870 - k * 44, '#2F8A4E', LW * .8, r=6)
    for k in range(6):
        for i in range(10): c.drawLine(836 + i * 26, 838 - k * 44, 836 + i * 26, 862 - k * 44, ink(4, '#B8F04A'))
    rise = back(K(gt, S["s0"] + .2, .45), 1.3)
    if gt < 3.3:
        draw_char3(c, 960, 610 + 40 * (1 - rise), .8, JEN, face=.2, eyes='closed' if blink(gt, 2.5) else ('wide' if gt > 2.8 else 'dot'), mouth='o' if gt > 2.8 else 'smile',
                   arms=('hip', 'hip') if gt < 2.8 else ('hold', 'hold'), light=-1, rim='#FFE3A0', bob=2 * math.sin(gt * 2.4), squash=.06 * math.sin(K(gt, S["s0"] + .2, .26) * math.pi))
    puff(c, 960, 480, T(gt, 3.25), 1.3)
    px = lerp(-300, 2300, K(gt, S["s0"], 4.2)); c.save(); c.translate(px, 260); rect(c, -90, -16, 90, 16, '#F4EFE2', 4, r=14); poly(c, [(-20, 0), (20, 0), (-30, 50)], '#C9CDD8', 3); poly(c, [(-80, -10), (-60, -10), (-90, -50)], '#C8242C', 3); c.restore()
    add_light(c, 1500, 720, 500, '#FFD98A', 40)

def typed_card(c, gt, S, text, t0, d, accent=()):
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fp((0, 0, 0)))
    words = text.split(); tot = sum(len(w) + 1 for w in words); acc = 0; k = 0
    for w in words:
        if gt >= t0 + d * acc / tot - .04: k += 1
        acc += len(w) + 1
    f = skia.Font(FONT_HAND, 140); full = f.measureText(text); x = W / 2 - full / 2
    for i, w in enumerate(words[:k]):
        c.drawString(w, x, H / 2 + 44, f, fp(LIME if i in accent else '#FFFFFF')); x += f.measureText(w + " ")

def sh_card1(c, gt, S): typed_card(c, gt, S, "And almost nobody saw it coming.", 4.24, 2.1, (2,))
def sh_card2(c, gt, S): typed_card(c, gt, S, "Just... gone.", 18.3, .9, (1,))
def sh_card3(c, gt, S): typed_card(c, gt, S, "But here's the problem.", 57.0, 1.3, (3,))

def sh_calendar(c, gt, S):
    day_office(c)
    u = back(K(gt, S["s0"] + .05, .4), 1.4)
    c.save(); c.translate(720, 470); c.scale(u, u); c.rotate(-3)
    rect(c, -230, -260, 230, 260, '#FBFAF2', LW, r=10); rect(c, -230, -260, 230, -150, RED, LW, r=10)
    label(c, "NOVEMBER", 0, -186, 56, CREAM, align='center', skew=0, font=MARKER)
    num = min(11, 7 + int((gt - S["s0"]) / .22)); label(c, f"{num}", 0, 120, 260, INK, align='center', skew=0, font=MARKER)
    tf = ((gt - S["s0"]) % .22) / .22
    if num < 11 or (gt - S["s0"]) < .22 * 5:
        c.save(); c.translate(-230 + 0 * tf, -150); c.rotate(-70 * tf); c.translate(0, 300 * tf * tf); rect(c, 0, 0, 460, 410, '#F4EFE2', LW * .7); label(c, f"{max(num - 1, 7)}", 230, 270, 220, '#8A8AA0', align='center', skew=0, font=MARKER); c.restore()
    for x in (-150, 150): rect(c, x - 12, -290, x + 12, -235, '#55556A', LW * .6, r=6)
    c.restore()
    draw_char3(c, 1350, 1010, .95, JEN, face=-.5, eyes='closed' if blink(gt, 2.3) else 'dot', mouth='flat', arms=('pocket', 'pocket'), light=1, bob=2 * math.sin(gt * 2.4))
    tape(c, "JENSEN HUANG", 1560, 640, 5, T(gt, 7.7))
    tl(c, "1993", "TL", T(gt, 10.7), "badge", 0)

def sh_stamp(c, gt, S):
    table_base(c); k = back(K(gt, S["s0"] + .02, .4), 1.3); px = lerp(-700, 820, k)
    c.save(); c.translate(px, 545); c.rotate(-5)
    c.drawRect(skia.Rect(-312, -348, 332, 372), fp((60, 40, 10), 70, blur=12)); rect(c, -320, -360, 320, 360, '#FBFAF2', LW)
    label(c, "RESIGNATION", 0, -230, 80, INK, align='center', skew=0, font=MARKER); textlines(c, -260, -140, 270, 9, 40)
    c.restore()
    stamp(c, "EFFECTIVE IMMEDIATELY", 860, 640, T(gt, 13.15) / .9, rot=-12, size=80); puff(c, 860, 660, T(gt, 13.15), 1.6, '#F4EFE2')
    if gt > 13.15 and gt < 13.25: c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp('#FFFFFF', 120))

def sh_farewell(c, gt, S):
    stage_spot(c)
    rect(c, 360, 200, 1560, 360, '#C8242C', LW, r=10); label(c, "FAREWELL TOUR", 960, 310, 110, CREAM, align='center', skew=0, font=MARKER)
    cu = K(gt, 15.4, .3)
    if cu > 0: c.drawLine(380, 220, 380 + 1160 * ease(cu), 340, ink(26, INK))
    if gt > 16.6:
        u = back(K(gt, 16.6, .35), 1.4); c.save(); c.translate(960, 760); c.scale(u, u)
        rect(c, -240, -100, 240, 60, '#F7C8D8', LW, r=14); rect(c, -200, -170, 200, -100, '#FBFAF2', LW, r=12)
        for i in range(5): line(c, -120 + i * 60, -170, -120 + i * 60, -230, 8, INK); c.drawCircle(-120 + i * 60, -244, 10, fp('#FFD98A'))
        label(c, "GOODBYE", 0, 30, 70, RED, align='center', skew=0, font=MARKER); c.restore()
        cu2 = K(gt, 17.2, .3)
        if cu2 > 0: c.drawLine(700, 640, 700 + 520 * ease(cu2), 860, ink(26, INK))
    hang_lamp(c, 960, 140); night(c, [lamp_cone(960, 140, 700), ('pool', 960, 420, 700, .7), ('oval', 960, 900, 500, 120, .7)], '#5A4A8A')
    add_light(c, 960, 100, 400, '#FFE9A8', 50)

def sh_portrait(c, gt, S):
    day_office(c)
    rect(c, 700, 160, 1220, 760, '#C39A45', LW); rect(c, 730, 190, 1190, 730, '#A8C8B8', LW * .6)
    c.save(); c.clipRect(skia.Rect(730, 190, 1190, 730)); draw_char3(c, 960, 1020, 1.25, JEN, face=0, eyes='dot', mouth='smile', arms=('down', 'down'), light=-1); c.restore()
    v = int(33 * ease_out(K(gt, 20.1, .8)))
    tl(c, f"{v} YEARS", "TR", T(gt, 20.1), "counter", 0)
    tape(c, "1 COMPANY", 1200, 200, 9, T(gt, 22.0))
    plaque(c, "1 BOSS", 960, 805, T(gt, 23.1))

def orgbox(c, x, y, s=1.0, col_='#FBFAF2'):
    rect(c, x - 34 * s, y - 24 * s, x + 34 * s, y + 24 * s, col_, 3, r=6); c.drawCircle(x, y - 4 * s, 9 * s, fp('#E2B58C')); c.drawRect(skia.Rect(x - 12 * s, y + 6 * s, x + 12 * s, y + 18 * s), fp('#3B4660'))

def sh_normal(c, gt, S):
    day_office(c)
    rect(c, 260, 120, 1660, 900, '#FBFAF2', LW, r=12)
    label(c, "NORMAL COMPANY", 960, 210, 80, INK, align='center', skew=0, font=MARKER)
    lv = [(960, 330)], [(660, 500), (1260, 500)], [(480, 680), (840, 680), (1080, 680), (1440, 680)]
    for li, row in enumerate(lv):
        for (x, y) in row:
            u = back(K(gt, S["s0"] + .2 + li * .25, .3), 1.4)
            if li:
                px, py = min(lv[li - 1], key=lambda p: abs(p[0] - x)); c.drawLine(px, py + 30, x, y - 30, ink(4, '#8A8AA0', 255 * min(u, 1)))
            c.save(); c.translate(x, y); c.scale(u * 1.6, u * 1.6); orgbox(c, 0, 0); c.restore()
    label(c, "CEO", 960, 400, 40, INK, align='center', skew=0); label(c, "NO. 2", 660, 570, 34, INK, align='center', skew=0)
    stamp(c, "NOT NVIDIA", 1180, 820, T(gt, 25.9) / .9, rot=-10, size=100)

def sh_orgchart(c, gt, S):
    day_office(c); rect(c, 140, 80, 1780, 1000, '#FBFAF2', LW, r=12)
    top = (960, 200); orgbox(c, *top, 2.0)
    n = min(60, int(60 * ease_out(K(gt, 27.6, 1.8))))
    for i in range(n):
        x = 240 + (i % 15) * 103; y = 520 + (i // 15) * 120
        c.drawLine(top[0], top[1] + 48, x, y - 26, ink(2.5, '#8A8AA0')); orgbox(c, x, y, 1.0)
    tl(c, f"{max(n, 1)}", "TR", T(gt, 27.8), "counter", 0)

def sh_podium(c, gt, S):
    stage_spot(c, '#2A3060')
    rect(c, 760, 560, 1160, 860, '#F2C14E', LW); label(c, "1", 960, 760, 160, INK, align='center', skew=0, font=MARKER)
    rect(c, 360, 680, 760, 860, '#C9CDD8', LW); label(c, "2", 560, 820, 120, INK, align='center', skew=0, font=MARKER)
    draw_char3(c, 960, 560, .7, JEN, face=0, eyes='dot', mouth='smile', arms=('hip', 'hip'), light=-1, bob=2 * math.sin(gt * 3))
    u = back(K(gt, 30.7, .35), 1.4)
    if u > 0: c.save(); c.translate(560, 560); c.scale(u, u); c.rotate(-8); rect(c, -150, -60, 150, 50, '#FBFAF2', LW, r=8); label(c, "VACANT", 0, 18, 70, RED, align='center', skew=0, font=MARKER); c.restore()
    hang_lamp(c, 960, 160); night(c, [lamp_cone(960, 160, 520), ('pool', 960, 520, 520, .8), ('pool', 560, 680, 360, .5)], '#4A4A8A')

def sh_desk(c, gt, S):
    table_base(c)
    rect(c, 660, 340, 1260, 760, '#7C4E2C', LW, r=12); label(c, "JENSEN", 960, 560, 70, CREAM, align='center', skew=0, font=MARKER)
    r = random.Random(3)
    for i in range(14):
        a = r.uniform(0, 2 * math.pi); t0 = 31.9 + i * .17; u = K(gt, t0, .4)
        if u <= 0: continue
        sx, sy = 960 + 1300 * math.cos(a), 545 + 900 * math.sin(a); ex, ey = 960 + r.uniform(-200, 200), 545 + r.uniform(-130, 130)
        x, y = lerp(sx, ex, ease_out(u)), lerp(sy, ey, ease_out(u))
        c.save(); c.translate(x, y); c.rotate(r.uniform(-30, 30)); rect(c, -80, -56, 80, 56, '#F2C14E', LW * .7, r=6); rect(c, -80, -56, -10, -40, '#F2C14E', LW * .7, r=4); c.restore()

def sh_empty(c, gt, S):
    c.drawImage(cached("office_day", day_office), -300, -200)
    rect(c, 1060, 560, 1240, 800, '#7A2228', LW, r=26)
    rect(c, 560, 780, 1460, 812, '#8E5C36', LW); rect(c, 600, 812, 1420, 1050, '#6E4426', LW)
    r = random.Random(1)
    for i in range(30):
        x = 900 + r.uniform(-500, 500); y = (r.uniform(0, 900) + gt * 30) % 900 + 100; c.drawCircle(x, y, r.uniform(2, 4), fp('#FFFFFF', 120))
    poplabel(c, "?", 1150, 400, T(gt, 36.8), 260, RED, 8, MARKER, 0)
    night(c, [('pool', 1150, 620, 520, .9)], '#8A8AC0')

def sh_kress(c, gt, S):
    c.drawImage(cached("office_day", day_office), -300, -200)
    u = K(gt, S["s0"], .3)
    draw_char3(c, 960, 1020, 1.1, KRESS, face=-.2, eyes='closed' if blink(gt, 2.3) else 'dot', mouth='smile', arms=('down', 'hold'), light=1,
               squash=.06 * math.sin(K(gt, S["s0"] + .1, .26) * math.pi), bob=2 * math.sin(gt * 2.4))
    calculator(c, 1180, 780) if False else None
    tape(c, "COLETTE KRESS", 1240, 640, -5, T(gt, 38.4)); tape(c, "CFO", 1240, 730, 4, T(gt, 39.4), 40)

def sh_money(c, gt, S):
    table_base(c)
    for i in range(5):
        u = back(K(gt, S["s0"] + .05 + i * .1, .35), 1.3)
        if u > 0: c.save(); c.translate(560 + i * 90, 600 - i * 30); c.scale(u, u); bills(c, 0, 0, -10 + i * 6); c.restore()
    calculator(c, 1350, 700); c.save(); c.translate(1350, 640); c.scale(2.2, 2.2); calculator(c, 0, 0); c.restore()
    sleeve(c, 1950, 300, 1500, 480, 150, '#2E4A7A', skin='#F0CDAA')
    tl(c, "SINCE 2013", "TL", T(gt, 42.7), "badge", 0)

def badge(c, x, y, txt, col_, u, rot):
    if u <= 0: return
    c.save(); c.translate(x, y); c.scale(u, u); c.rotate(rot); rect(c, -90, -50, 90, 50, col_, LW, r=12); label(c, txt, 0, 22, 66, CREAM, align='center', skew=0, font=MARKER); c.restore()

def sh_badges(c, gt, S):
    c.drawImage(cached("office_day", day_office), -300, -200)
    draw_char3(c, 960, 1020, 1.1, KRESS, face=0, eyes='closed' if blink(gt, 2.3) else ('wide' if gt > 45.9 else 'dot'), mouth='o' if gt > 45.9 else 'smile', brow=1 if gt > 45.9 else 0,
               arms=('hip', 'hip'), light=1, squash=.06 * math.sin(K(gt, 44.5, .26) * math.pi) + .06 * math.sin(K(gt, 46.2, .26) * math.pi), bob=2 * math.sin(gt * 2.4))
    badge(c, 870, 700, "CEO", '#2F8A4E', back(K(gt, 44.5, .3), 1.5), -8)
    badge(c, 1060, 640, "CFO", '#2A44A8', back(K(gt, 46.2, .3), 1.5), 7)

def sh_ticker(c, gt, S):
    sunset_sky(c); skyline(c, 760, '#4A3A7A', '#FFD98A', 8)
    rect(c, 240, 140, 1680, 380, '#14141C', LW, r=10)
    msg = "NVDA  ?  CEO OUT  ?  NVDA  ?  WHO IS IN CHARGE?  ?  "
    f = skia.Font(MARKER, 90); off = (gt * 380) % f.measureText(msg)
    c.save(); c.clipRect(skia.Rect(250, 150, 1670, 370)); c.drawString(msg * 3, 250 - off, 300, f, fp(LIME)); c.restore()
    c.drawRect(skia.Rect(-900, 820, W + 900, H + 700), fp('#4A4E70')); line(c, -900, 820, W + 900, 820, LW)
    for i, spec in enumerate(CROWD[:7]):
        x = 260 + i * 230; draw_char3(c, x, 1040, .62, spec, face=0, eyes='dot', mouth='o', brow=.6, arms=('down', 'down'), light=-1, pupil=0, bob=2 * math.sin(gt * 3 + i), hat=(i % 3 == 0))

def sh_inv1(c, gt, S):
    c.drawImage(cached("cu_b", lambda cc: closeup_office(cc, -900)), -300, -200)
    m = spk("inv1", gt, 49.55); mouth = {'open': 'open', 'mid': 'mid', 'closed': 'o', None: 'o'}[m]
    draw_char3(c, 1080, 1390, 2.15, INV1, face=-.72, eyes='wide', mouth=mouth, brow=1, brow_tilt=-.6, arms=('down', ('down', 'gesture', K(gt, 50.3, .3))),
               tilt=2 + 2 * math.sin(gt * 8), bob=4 if m == 'open' else 0, squash=.07 * math.sin(K(gt, S["s0"], .26) * math.pi), light=1, rim='#FFE6B0', pupil=-1,
               sweat=(gt - S["s0"]) * 1.1)

def sh_inv2(c, gt, S):
    c.drawImage(cached("cu_p", lambda cc: closeup_office(cc, -1750)), -300, -200)
    m = spk("inv2", gt, 53.05); mouth = {'open': 'open', 'mid': 'mid', 'closed': 'smirk', None: 'smirk'}[m]
    draw_char3(c, 840, 1390, 2.15, INV2, face=.72, eyes='closed' if blink(gt, 2.1, 1.0) else 'half', mouth=mouth, brow=.6,
               arms=('pocket', ('down', 'gesture', K(gt, 54.3, .3))), tilt=-3 + 2.5 * math.sin(gt * 2.4), bob=4 if m == 'open' else 0,
               squash=.06 * math.sin(K(gt, S["s0"], .26) * math.pi), light=-1, rim='#FFE6B0', sparkle=(gt - 56.3) / .3 if gt > 56.3 else 0)

def sh_counting(c, gt, S):
    c.drawImage(cached("office_day", day_office), -300, -200)
    draw_char3(c, 900, 1000, .9, dict(INVESTOR, suit='#6A6A7A', suit_d='#55556A'), face=.4, eyes='half', mouth='flat', arms=('down', ('hold', 'push', (math.sin(gt * 10) + 1) / 2)), light=-1)
    rect(c, 560, 780, 1460, 812, '#8E5C36', LW); rect(c, 600, 812, 1420, 1050, '#6E4426', LW)
    for i in range(int((gt - S["s0"]) * 5) % 8 + 1): oval(c, 1200 - 6, 760 - i * 12, 1260 + 6, 778 - i * 12, '#D0A548', LW * .5)

def sh_cannon(c, gt, S):
    sunset_sky(c); skyline(c, 900, '#4A3A7A', '#FFD98A', 9)
    c.drawRect(skia.Rect(-900, 900, W + 900, H + 700), fp('#3A5A3A')); line(c, -900, 900, W + 900, 900, LW)
    c.save(); c.translate(420, 820); c.rotate(-24); rect(c, -40, -70, 300, 70, '#3A3A46', LW, r=30); c.restore(); circ(c, 400, 860, 70, '#5A3824', LW)
    for i in range(10):
        u = ((gt - S["s0"]) * 1.1 + i / 10) % 1
        x = lerp(680, 1500, u); y = 700 - 520 * math.sin(math.pi * u * .9)
        bills(c, x, y, u * 360, 1) if (gt - S["s0"]) * 1.1 + i / 10 > 1 else None
    rect(c, 1380, 620, 1700, 900, '#C9A06A', LW); label(c, "???", 1540, 800, 110, INK, align='center', skew=0, font=MARKER)

def sh_pour(c, gt, S):
    stage_spot(c, '#2E3A2E')
    rect(c, 1060, 560, 1520, 880, '#C9A06A', LW); label(c, "CUDA", 1290, 760, 120, INK, align='center', skew=0, font=MARKER)
    draw_char3(c, 640, 880, .95, JEN, face=.6, eyes='closed' if blink(gt, 2.4) else 'half', mouth='smirk', arms=('present', 'present'), light=-1, bob=2 * math.sin(gt * 3))
    c.save(); c.translate(900, 520); c.rotate(40 * K(gt, 66.4, .4)); rect(c, -90, -70, 90, 80, '#8A8AA0', LW, r=10); c.restore()
    if gt > 66.6:
        for i in range(16):
            u = ((gt - 66.6) * 1.6 + i / 16) % 1; x = lerp(980, 1290, u); y = lerp(560, 640, u) - 80 * math.sin(math.pi * u)
            c.drawCircle(x + 12 * math.sin(i), y, 16, fp('#F2C14E')); c.drawCircle(x + 12 * math.sin(i), y, 16, ink(3))
    tl(c, "2006", "TL", T(gt, 66.2), "badge", 0); hang_lamp(c, 1000)
    night(c, [lamp_cone(1000, 210, 640), ('pool', 1000, 640, 700, .7)], '#3A4A5A')

def sh_cobweb(c, gt, S):
    stage_spot(c, '#3A3A40')
    rect(c, 760, 520, 1160, 860, '#A88A5A', LW); label(c, "CUDA", 960, 730, 110, INK, align='center', skew=0, font=MARKER)
    u = K(gt, 70.3, 1.6)
    if u > 0:
        cx, cy = 1160, 520
        for i in range(7): a = math.radians(90 + i * 15); c.drawLine(cx, cy, cx - 260 * u * math.cos(math.radians(i * 15)), cy + 260 * u * math.sin(math.radians(i * 15)), ink(2.5, '#E8E8F0'))
        for r in (60, 120, 180, 240):
            if r < 260 * u: c.drawArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), 90, 90, False, ink(2, '#E8E8F0'))
    yrs = 1 + int(5 * K(gt, 70.0, 3.6)); cx, cy = 960, 300
    circ(c, cx, cy, 120, '#F4EFE2', LW); circ(c, cx, cy, 100, '#FBFAF2', 3)
    for k in range(12): a = k / 12 * 2 * math.pi; c.drawLine(cx + 86 * math.cos(a), cy + 86 * math.sin(a), cx + 98 * math.cos(a), cy + 98 * math.sin(a), ink(4))
    a1 = (gt - 69.5) * 9; a2 = a1 / 12
    line(c, cx, cy, cx + 80 * math.sin(a1), cy - 80 * math.cos(a1), 6, INK); line(c, cx, cy, cx + 55 * math.sin(a2), cy - 55 * math.cos(a2), 9, INK)
    rect(c, cx - 62, cy + 30, cx + 62, cy + 66, '#1B1B22', 2, r=6); label(c, f"{yrs} YEARS", cx, cy + 60, 30, YEL, align='center', skew=0)
    tape(c, "$0.01 PROFIT", 1140, 860, -6, T(gt, 73.3))
    night(c, [lamp_cone(960, 440, 420), ('pool', 960, 600, 560, .7), ('pool', 960, 300, 200, .8)], '#3A3A50')

def sh_boom(c, gt, S):
    k = K(gt, 74.8, .4)
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp('#14201A'))
    if k > 0:
        rr = random.Random(5)
        for i in range(36):
            a = i / 36 * 2 * math.pi; L = 1400 * ease_out(k)
            c.drawLine(960, 545, 960 + L * math.cos(a), 545 + L * math.sin(a), ink(rr.uniform(10, 40), '#B8F04A', 140))
        c.drawCircle(960, 545, 500 * ease_out(k), fp('#E8FFB0', 200, blur=30))
    chip(c, 960, 545, 1.6 * (.6 + .4 * back(k, 1.3)), glow=k)
    if gt > 74.9: label(c, "AI", 960, 330, 260 * (.6 + .4 * back(K(gt, 74.9, .25), 2)), '#E8FFB0', font=FONT_HAND, align='center', skew=0)

def sh_globe(c, gt, S):
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp('#0E1840'))
    rr = random.Random(2)
    for i in range(80): c.drawCircle(rr.uniform(-200, W + 200), rr.uniform(-100, H + 100), rr.uniform(1.5, 3), fp('#E8ECFF', 160))
    circ(c, 700, 545, 330, '#2A6ABF', LW)
    c.save(); p = skia.Path(); p.addCircle(700, 545, 330); c.clipPath(p)
    for (x, y, w, h) in ((520, 380, 220, 160), (760, 520, 260, 200), (560, 640, 160, 120), (860, 300, 140, 100)): oval(c, x, y, x + w, y + h, '#3E9A56', LW * .7)
    c.restore()
    chip(c, 1450, 545, .9, glow=.8)
    for i in range(12):
        a = i / 12 * 2 * math.pi; sx, sy = 700 + 330 * math.cos(a), 545 + 330 * math.sin(a)
        u = K(gt, 77.3 + i * .12, .6)
        if u > 0:
            c.drawLine(sx, sy, lerp(sx, 1450, u), lerp(sy, 545, u), ink(4, '#B8F04A', 200))
            c.save(); c.translate(sx, sy); rect(c, -24, -30, 24, 0, '#FBFAF2', 3); c.restore()

def sh_jclose(c, gt, S):
    c.drawImage(cached("cu_j", lambda cc: (sunset_sky(cc), skyline(cc, 900, '#4A3A7A', '#FFD98A', 5))), -300, -200)
    draw_char3(c, 840, 1390, 2.15, JEN, face=.6, eyes='half', mouth='smirk', brow=.8, arms=('pocket', ('down', 'gesture', K(gt, 81.0, .3))), light=-1, rim='#FFE3A0',
               tilt=-4, squash=.07 * math.sin(K(gt, S["s0"], .26) * math.pi), sparkle=(gt - 81.6) / .3 if gt > 81.6 else 0)

def sh_board(c, gt, S):
    c.drawImage(cached("board", boardroom), -300, -200)
    label(c, "WANTED", 700, 260, 90, RED, align='center', skew=0, font=MARKER); label(c, "NEXT CEO", 700, 360, 70, INK, align='center', skew=0, font=MARKER)
    label(c, "must be brave", 700, 450, 44, '#3A3A46', align='center', skew=0)
    for i, spec in enumerate(CROWD[:6]):
        x = 360 + i * 240
        draw_char3(c, x, 900, .62, spec, face=0, eyes='closed' if blink(gt, 2.4, i * .4) else 'dot', mouth='flat', brow=.3, brow_tilt=-.4, arms=('down', ('down', 'chin', K(gt, 83 + i * .1, .3))), light=-1, bob=2 * math.sin(gt * 3 + i))
    rect(c, 200, 760, 1700, 820, '#6E4426', LW, r=10)

HERO_POS = [0, 0]
def sh_walk(c, gt, S):
    c.drawImage(cached("dusk_t", lambda cc: (sunset_sky(cc, 780), skyline(cc, 780, '#4A3A7A', '#FFD98A', 6))), -300, -200)
    rect(c, 1100, 120, 1760, 800, '#3A4A8A', LW); label(c, "NVIDIA", 1430, 200, 64, LIME, font=MARKER, align='center', skew=0)
    for j in range(10):
        for i in range(8): rect(c, 1130 + i * 78, 240 + j * 52, 1188 + i * 78, 274 + j * 52, '#FFE6A0' if (i * 7 + j * 3) % 5 < 2 else '#2E3A70', 2.5)
    c.drawRect(skia.Rect(-900, 800, W + 900, H + 700), fp('#5A5A7A')); line(c, -900, 800, W + 900, 800, LW)
    x = lerp(1250, 500, (gt - S["s0"]) / (END - S["s0"]) * 1.15); ph = gt * 10
    c.drawOval(skia.Rect(x - 110, 990, x + 110, 1030), fp((0, 0, 0), 100, blur=8))
    draw_char3(c, x, 1010, 1.0, JEN, face=-.6, eyes='half', mouth='flat', brow=-.2, arms=('hold', 'hold'), tilt=3 * math.sin(ph), bob=7 * abs(math.sin(ph)), light=-1, rim='#FFE3A0', legs=walk_legs(ph))
    box(c, x, 1010 - 215 - 7 * abs(math.sin(ph)) + 10, .95)
    HERO_POS[0], HERO_POS[1] = x, 1010 - 430
    tape(c, "WORTH: $ TRILLIONS", 1430, 470, 4, T(gt, 87.3), 52)

FN = dict(rooftop=sh_rooftop, card1=sh_card1, card2=sh_card2, card3=sh_card3, calendar=sh_calendar, stamp=sh_stamp, farewell=sh_farewell, portrait=sh_portrait,
          normal=sh_normal, orgchart=sh_orgchart, podium=sh_podium, desk=sh_desk, empty=sh_empty, kress=sh_kress, money=sh_money, badges=sh_badges, ticker=sh_ticker,
          inv1=sh_inv1, inv2=sh_inv2, counting=sh_counting, cannon=sh_cannon, pour=sh_pour, cobweb=sh_cobweb, boom=sh_boom, globe=sh_globe, jclose=sh_jclose,
          board=sh_board, walk=sh_walk, final=sh_walk)
CARDS = ('card1', 'card2', 'card3'); TABLE = ('stamp', 'desk', 'money')
WHIP = set()
FRAMES = dict(rooftop=[(2.1, 960, 470, 1.5)], calendar=[(9.4, 760, 480, 1.6)], farewell=[(16.4, 960, 700, 1.5)], portrait=[(22.0, 960, 500, 1.4)],
              normal=[(25.6, 1100, 680, 1.5)], empty=[(36.5, 1150, 600, 1.6)], kress=[(39.6, 960, 640, 1.7)], badges=[(45.8, 960, 620, 1.6)],
              counting=[(60.0, 960, 760, 1.6)], cannon=[(63.6, 1540, 760, 1.7)], pour=[(67.6, 1000, 620, 1.4)], cobweb=[(71.9, 1000, 560, 1.4)],
              globe=[(78.5, 1300, 545, 1.7)], board=[(84.1, 700, 380, 1.7)], walk=[(88.3, 1000, 700, 1.4)])

def render(i, only=None):
    S = SH[i]; kind = S["kind"]; n0, n1 = int(round(S["s0"] * FPS)), int(round(S["s1"] * FPS))
    surf = skia.Surface(W, H); c = surf.getCanvas(); proc = None
    if only is None:
        tmp = f"{OUT}/{i:02d}.tmp.mp4"
        proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                 "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    card = kind in CARDS
    for f in (range(n0, n1) if only is None else only):
        gt = f / FPS; u = (f - n0) / max(n1 - n0 - 1, 1); e = ease(u)
        bump = sum(.045 * math.exp(-(gt - b) * 5) * min((gt - b) / .05, 1) for b in BEATS.get(i, ()) if gt > b)
        fr_ = [(S["s0"], 960, 545, 1.0)] + [(t_, x_, y_, z_) for (t_, x_, y_, z_) in FRAMES.get(kind, [])]
        ft, fx, fy, fz = ([q for q in fr_ if q[0] <= gt + 1e-6] or fr_[:1])[-1]
        el = ease(min((gt - ft) / max(min(S["s1"], next((q[0] for q in fr_ if q[0] > gt + 1e-6), S["s1"])) - ft, .1), 1))
        z = fz * (1.0 + (0.03 if card else 0.07) * el) + (0 if card else bump); rot = (2.0 * (e - .5)) if kind in TABLE else .4 * math.sin(gt * 1.1 + i)
        fx += 0 if card else 30 * (el - .5) * (1 if i % 2 else -1)
        if kind == 'boom': zt = K(gt, S["s1"] - .4, .4); z *= 1 + 9 * zt ** 2.4
        if kind == 'globe': zt = 1 - K(gt, S["s0"], .35); z *= 1 + 2.5 * zt ** 2; fx, fy = lerp(fx, 1450, zt), lerp(fy, 545, zt)
        wx = sig = shx = shy = 0
        if i in WHIP and n1 - f <= 4: wx = -((5 - (n1 - f)) ** 2) * 40; sig = (5 - (n1 - f)) * 18
        if (i - 1) in WHIP and f - n0 < 3: wx = (3 - (f - n0)) ** 2 * 70; sig = (3 - (f - n0)) * 20
        for ts in {'stamp': (13.15,), 'boom': (74.8,), 'normal': (25.9,)}.get(kind, ()):
            if ts <= gt < ts + .35: d = 1 - (gt - ts) / .35; shx = 18 * d * math.sin(gt * 90); shy = 14 * d * math.cos(gt * 77)
        c.clear(C((0, 0, 0))); c.save(); c.translate(W / 2 + wx + shx, H / 2 + shy); c.scale(z, z); c.rotate(rot); c.translate(-fx, -fy)
        LABELS.clear(); FN[kind](c, gt, S); c.restore()
        for (_, _, t, _, _) in LABELS: BEATS.setdefault(i, set()).add(round(gt - t, 2)) if t < .1 else None
        if not card: finish(surf, bloom=0.30); vignette(c, .36 if kind in TABLE else .46)
        draw_labels(c, gt)
        if kind == 'final' and gt >= FLASH: polaroid(c, surf, gt, FLASH, HERO_POS, fx, fy, z, "WHAT IS NVIDIA WITHOUT HIM?")
        if sig > 0:
            img = surf.makeImageSnapshot(); c.clear(C((0, 0, 0)))
            p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(sig, 0.01, skia.TileMode.kClamp)); c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
        if proc: proc.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
        else: surf.makeImageSnapshot().save(f"{FR}/s{i:02d}_{f}.png", skia.kPNG)
    if proc:
        proc.stdin.close()
        if proc.wait() == 0: os.replace(tmp, tmp.replace(".tmp.mp4", ".mp4"))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); os.makedirs(FR, exist_ok=True)
    if sys.argv[1] == "frames":
        for spec in sys.argv[2:]:
            i, fr = spec.split(":"); i = int(i); S = SH[i]; render(i, [int(round((S["s0"] + (S["s1"] - S["s0"]) * float(fr)) * FPS))])
    else:
        for i in range(len(SH)):
            if i % int(sys.argv[3]) == int(sys.argv[2]) and not os.path.exists(f"{OUT}/{i:02d}.mp4"): render(i); print("done", i, flush=True)
