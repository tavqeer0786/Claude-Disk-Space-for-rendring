"""Tighten the pauses in a voiceover so the edit feels fast. Usage: python3 tighten_vo.py vo.wav vo_tight.wav [max_pause_seconds=0.34]
Only silence is removed; the speech itself is untouched."""
import sys, numpy as np, soundfile as sf
src, dst = sys.argv[1], sys.argv[2]; CAP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.34
s, sr = sf.read(src); mono = s.mean(1) if s.ndim > 1 else s
hop = int(sr * 0.01); n = len(mono) // hop
rms = np.array([np.sqrt(np.mean(mono[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
quiet = rms < max(rms.max() * 0.02, 1e-4); keep = np.ones(len(mono), bool); i = 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]: j += 1
        if (j - i) * 0.01 > CAP: keep[int((i * 0.01 + CAP / 2) * sr):int((j * 0.01 - CAP / 2) * sr)] = False
        i = j
    else: i += 1
out = s[keep]; sf.write(dst, out, sr); print(f"{len(s) / sr:.1f}s -> {len(out) / sr:.1f}s")
