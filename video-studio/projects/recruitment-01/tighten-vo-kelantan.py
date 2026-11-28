#!/usr/bin/env python3
"""Kelantan VO (owner's recording 2026-11-28): shorten every pause to a natural gap — no speed or pitch change.
   .venv/bin/python projects/recruitment-01/tighten-vo-kelantan.py
   → public/footage/ready/recruitment-01/vo-kelantan-tight.wav + projects/recruitment-01/vo-kelantan-map.json"""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "public/footage/raw/recruitment-01/vo-kelantan.wav"
SRC = ROOT / "public/footage/ready/recruitment-01/vo-kelantan.wav"
DST = ROOT / "public/footage/ready/recruitment-01/vo-kelantan-tight.wav"
SRC.parent.mkdir(parents=True, exist_ok=True)
# clean copy: mono, 48 kHz 16-bit, rumble removed, gentle de-ess shelf, -16 LUFS
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(RAW), "-ac", "1", "-ar", "48000",
                "-af", "highpass=f=75,equalizer=f=7000:t=q:w=1.5:g=-2,loudnorm=I=-16:TP=-1.5:LRA=9", "-c:a", "pcm_s16le", str(SRC)], check=True)
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(SRC), "-af", "silencedetect=n=-40dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
w = wave.open(str(SRC)); sr = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
dur = len(a) / sr
sil = list(zip(st, en))
START = 3.0   # skip the tap/click before the first word (speech starts ≈3.36 s)
sil = [(0.0, START)] + [(s, e) for s, e in sil if e > START]
PAD = 0.04
regions, cur = [], 0.0
for s, e in sil:
    if s - cur > 0.05: regions.append((max(0, cur - PAD), min(dur, s + PAD)))
    cur = max(cur, e)
if dur - cur > 0.05: regions.append((max(0, cur - PAD), dur))
regions = [(round(s, 3), round(e, 3)) for s, e in regions if e - s > 0.06]
out, mp, t_new = [], [], 0.0
fade = int(0.008 * sr)
for i, (s, e) in enumerate(regions):
    seg = a[int(s * sr):int(e * sr)].copy()
    if len(seg) > 2 * fade:
        ramp = np.linspace(0, 1, fade); seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
    if i > 0:
        prev_gap = regions[i][0] - regions[i - 1][1] + 2 * PAD   # original pause length
        gap = 0.24 if prev_gap > 0.7 else 0.14 if prev_gap > 0.35 else 0.06   # line end · phrase · breath
        out.append(np.zeros(int(gap * sr), np.float32)); t_new += gap
    mp.append({"old": [s, e], "new": [round(t_new, 3), round(t_new + (e - s), 3)]})
    out.append(seg); t_new += e - s
out.append(np.zeros(int(0.3 * sr), np.float32)); t_new += 0.3
y = np.clip(np.concatenate(out), -32768, 32767).astype(np.int16)
wo = wave.open(str(DST), "wb"); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr); wo.writeframes(y.tobytes()); wo.close()
json.dump({"source": "vo-kelantan.wav", "regions": mp, "old_dur": round(dur, 3), "new_dur": round(t_new, 3)}, open(ROOT / "projects/recruitment-01/vo-kelantan-map.json", "w"), indent=1)
print(f"✓ {DST.name}: {dur:.2f}s → {t_new:.2f}s ({len(regions)} speech regions)")
