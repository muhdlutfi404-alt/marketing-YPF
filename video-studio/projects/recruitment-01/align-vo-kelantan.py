#!/usr/bin/env python3
"""Exact subtitle words for the Kelantan VO: the owner's script tokens (SKRIP-v3-KELANTAN.md) get their timing
   from Whisper's word timestamps (Whisper writes standard Malay, so it is used for timing only, never for text).
   Monotonic alignment (Needleman–Wunsch on spelling similarity); unmatched tokens are spread between neighbours.
   python3 projects/recruitment-01/align-vo-kelantan.py → projects/recruitment-01/vo-kelantan-words.json (tight-VO time)"""
import json, re
from difflib import SequenceMatcher
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "projects/recruitment-01"
MAP = json.load(open(P / "vo-kelantan-map.json"))["regions"]
def mapt(t):
    for r in MAP:
        a, b = r["old"]
        if a - 0.001 <= t <= b + 0.001: return r["new"][0] + (t - a)
    for i, r in enumerate(MAP):   # inside a removed pause → snap to the next speech region
        if r["old"][0] > t: return r["new"][0]
    return MAP[-1]["new"][1]
norm = lambda x: re.sub(r"[^\w]", "", x.lower())
SCRIPT = [l.split(". ", 1)[1] for l in (P / "SKRIP-v3-KELANTAN.md").read_text().splitlines() if re.match(r"^\d+\. ", l)]
toks = [(li, t) for li, line in enumerate(SCRIPT) for t in line.replace("—", " ").split()]
WH = [w for s in json.load(open(P / "vo-kelantan-whisper.json")) for w in s["words"] if norm(w["text"])]
sim = lambda a, b: SequenceMatcher(None, norm(a), norm(b)).ratio()
n, m = len(toks), len(WH)
G = -0.35
S = [[0.0] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
for i in range(1, n + 1): S[i][0] = i * G; B[i][0] = "u"
for j in range(1, m + 1): S[0][j] = j * G; B[0][j] = "l"
for i in range(1, n + 1):
    for j in range(1, m + 1):
        c = [(S[i - 1][j - 1] + sim(toks[i - 1][1], WH[j - 1]["text"]) - 0.45, "d"), (S[i - 1][j] + G, "u"), (S[i][j - 1] + G, "l")]
        S[i][j], B[i][j] = max(c)
pairs, i, j = {}, n, m
while i > 0 or j > 0:
    b = B[i][j]
    if b == "d":
        if sim(toks[i - 1][1], WH[j - 1]["text"]) >= 0.4: pairs[i - 1] = j - 1
        i, j = i - 1, j - 1
    elif b == "u": i -= 1
    else: j -= 1
times = [None] * n
for i, j in pairs.items(): times[i] = (mapt(WH[j]["start"]), mapt(WH[j]["end"]))
# fill gaps: spread unmatched tokens by letter count between the neighbouring matched words
i = 0
while i < n:
    if times[i] is not None: i += 1; continue
    k = i
    while k < n and times[k] is None: k += 1
    lo = times[i - 1][1] if i > 0 else mapt(WH[0]["start"])
    hi = times[k][0] if k < n else mapt(WH[-1]["end"])
    tot = sum(max(1, len(norm(toks[x][1]))) for x in range(i, k)); cur = lo
    for x in range(i, k):
        d = (hi - lo) * max(1, len(norm(toks[x][1]))) / tot; times[x] = (cur, cur + d * 0.92); cur += d
    i = k
words = [{"text": t, "start": round(s, 3), "end": round(max(e, s + 0.08), 3), "line": li} for (li, t), (s, e) in zip(toks, times)]
for a, b in zip(words, words[1:]):   # keep order strict
    if b["start"] < a["start"] + 0.04: b["start"] = round(a["start"] + 0.04, 3)
    if a["end"] > b["start"]: a["end"] = b["start"]
json.dump(words, open(P / "vo-kelantan-words.json", "w"), ensure_ascii=False, indent=1)
print(f"✓ vo-kelantan-words.json: {len(words)} words, {len(pairs)} matched to Whisper timing, {n - len(pairs)} spread")
for li in range(10):
    ws = [w for w in words if w["line"] == li]; print(f"  {li + 1:2d} {ws[0]['start']:6.2f}–{ws[-1]['end']:6.2f}  {ws[0]['text']} … {ws[-1]['text']}")
