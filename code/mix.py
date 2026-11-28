import sys
import os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
D = os.environ.get("VID_PROJECT", os.path.expanduser("~/vid/project"))
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from demo import SH, END, FLASH, WHIP, CARDS
src = open(f"{HERE}/audio_mix3.py").read().replace("from timeline import CUE, LINES, END, SHOT_T, FLASH, A3\n", "")
exec(src[:src.index("voice = np.zeros((N, 2))")]); exec(src[src.index("bpm = 104"):src.index("prog = [")]); exec(src[src.index("def whoosh"):src.index("n3, n5, n6, c1 =")])
L = END; N = int(L * SR)
v, vsr = sf.read(f"{D}/vo_tight.wav"); v = v if v.ndim > 1 else np.stack([v, v], 1)
v = np.stack([resample_poly(v[:, ch], SR, vsr) for ch in (0, 1)], 1)
voice = np.zeros((N, 2)); voice[:min(N, len(v))] = v[:N]
vm = np.abs(voice.mean(1))
music = np.zeros((N + 4 * SR, 2)); sfx = np.zeros((N, 2))
prog = [(45, [57, 60, 64]), (41, [53, 57, 60]), (38, [50, 53, 57]), (40, [52, 56, 59])]
walk = [[0, 3, 7, 3], [0, 4, 7, 4], [0, 3, 7, 10], [0, 4, 7, 11]]
motifs = [[76, None, 75, 76, None, 72, None, None], [None, 69, None, 72, 71, None, 69, None], [77, None, 76, 74, None, 72, None, 74], [None, 71, 72, None, 76, None, 80, None]]
t = 0.0; bi = 0
while t < L:
    root, ch = prog[bi % 4]
    place(music, accordion([hz(n) for n in ch], bar * .98, 0.05), t, 1.0, -0.2)
    for i, off in enumerate(walk[bi % 4]): place(music, bass(hz(root + off), beat * .95, .55), t + i * beat)
    for i in (1, 3): place(music, sum(pluck(hz(n + 12), .2, .18) for n in ch), t + i * beat, 1.0, 0.25)
    for i, n in enumerate(motifs[bi % 4]):
        if n and bi % 2 == 0: place(music, vibes(hz(n), .8, .15), t + i * e8, 1.0, -0.3 + .08 * i)
    for i in range(8): place(music, brush(.07 if i % 2 == 0 else .04), t + i * e8 + (0.03 if i % 2 else 0), 1.0, 0.3)
    for i in (0, 2): place(music, kick(.32), t + i * beat)
    t += bar; bi += 1
music = music[:N]; tt = np.arange(N) / SR; g = np.ones(N)
for S in SH:
    if S["kind"] in CARDS: g[(tt > S["s0"] - .03) & (tt < S["s1"])] = 0.0; place(sfx, boom(), S["s0"], .55)
g[(tt > 74.4) & (tt < 74.85)] = 0.0  # drop before the AI boom
g[(tt > FLASH) & (tt < FLASH + 1.5)] *= .25
for n, pan in ((45, 0), (57, -.3), (64, .3), (68, .1), (72, -.1)): place(music, vibes(hz(n), 1.6, .22) + pluck(hz(n), 1.6, .2, 4), FLASH, 1.0, pan)
g = lp(g, 14, 1); music *= g[:, None]; music *= np.minimum(1, tt / .2)[:, None]; music *= np.clip((L - tt) / 1.2, 0, 1)[:, None]
for i, S in enumerate(SH):
    if i == 0 or S["kind"] in CARDS: continue
    place(sfx, whoosh(.38 if i in WHIP or (i - 1) in WHIP else .25), S["s0"] - .2, .45 if (i - 1) in WHIP else .22, (i % 3 - 1) * .3)
for tpop in (2.2, 10.7, 20.1, 22.0, 23.1, 27.8, 30.8, 32.0, 36.8, 37.0, 39.4, 42.7, 44.5, 46.2, 46.3, 48.6, 50.8, 54.3, 60.6, 64.3, 66.2, 70.8, 72.2, 73.5, 77.8, 81.2, 84.4, 87.3, 93.1):
    place(sfx, popfx(320 + 60 * (int(tpop * 10) % 4)), tpop, .5, (int(tpop) % 5 - 2) * .15)
for ts in (13.15, 25.9): place(sfx, thud(True), ts, 1.1)
place(sfx, thud(True) * 1.3, 74.8, 1.0); place(sfx, boom(), 74.8, .9)
for i in range(40): place(sfx, tick(), 27.6 + i * .045, .35, .2)
for i in range(14): place(sfx, paper(), 31.9 + i * .17, .3, (i % 3 - 1) * .4)
for i in range(30): place(sfx, tick() * 1.5, 66.6 + i * .09, .25, .3)
place(sfx, ding(), 56.3, .6, .2); place(sfx, ding(), 81.6, .6, -.2)
place(sfx, scribble(.3), 15.4, .8); place(sfx, scribble(.3), 17.2, .8); place(sfx, scribble(.25), 61.3, .8)
for i in range(int((FLASH - 85.9) / .3)): place(sfx, step(), 86.0 + i * .3, .35, -.3)
place(sfx, shutter(), FLASH, 1.0); place(sfx, scribble(.4), FLASH + .3, .8, -.2); place(sfx, popfx(360), FLASH + .68, .6, -.3)
sfx += (lp(rng.standard_normal(N), 400) * 0.004)[:, None]
env = lp(vm, 5, 1); env /= env.max() + 1e-9; duck = (1 - 0.55 * np.clip(env * 3.2, 0, 1))[:, None]
mix = np.tanh((voice * 1.0 + music * 0.30 * duck + sfx * 0.5) * 1.1) / np.tanh(1.1)
sf.write(f"{D}/mix_raw.wav", mix.astype(np.float32), SR); print("audio ok", round(L, 2))
