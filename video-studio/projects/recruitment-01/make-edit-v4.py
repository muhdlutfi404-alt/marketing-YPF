#!/usr/bin/env python3
"""recruitment-01 — EDIT v4: the owner's Kelantan script (SKRIP-v3-KELANTAN.md), new hook, P3 now included.
   Cuts land on spoken words. Until the owner's new Kelantan VO exists, timing comes from a reading-pace GUIDE
   (silent voice track, captions on screen) — run again with --vo <wav> --words <words.json> to sync to the real voice.

   python3 projects/recruitment-01/make-edit-v4.py                      → guide timing (preview without voice)
   python3 projects/recruitment-01/make-edit-v4.py --vo footage/ready/recruitment-01/vo-kelantan.wav --words projects/recruitment-01/vo-kelantan-words.json
"""
import json, re, sys, wave
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "projects/recruitment-01"
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None

SCRIPT = [l.split(". ", 1)[1] for l in (P / "SKRIP-v3-KELANTAN.md").read_text().splitlines() if re.match(r"^\d+\. ", l)]
assert len(SCRIPT) == 10, SCRIPT

if arg("--words"):   # real VO: [{text,start,end}] in script order, from forced alignment
    words = json.load(open(ROOT / arg("--words")))
    VO_SRC, GUIDE = arg("--vo"), False
else:                # reading-pace guide (Kelantan, lively): ~0.09 s + 0.041 s per letter, 0.25 s between lines
    words, t = [], 0.35
    for li, line in enumerate(SCRIPT):
        for tok in line.replace("—", " ").split():
            d = 0.09 + 0.041 * len(re.sub(r"[^\w]", "", tok))
            words.append({"text": tok, "start": round(t, 3), "end": round(t + d * 0.9, 3), "line": li}); t += d
            if tok.endswith(("…", ",", ".", "?", ":")): t += 0.1
        t += 0.25
    VO_SRC, GUIDE = "footage/ready/recruitment-01/vo-guide-silent.wav", True
    out = ROOT / "public" / VO_SRC; out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\0\0" * int(16000 * (t + 0.5)))

norm = lambda x: re.sub(r"[^\w-]", "", x.lower())
def kw(text, after=0.0):
    for w in words:
        if w["start"] >= after - 0.01 and norm(w["text"]).startswith(text.lower()): return w["start"]
    raise SystemExit(f"keyword {text} not found after {after}")
line_starts = []
for li in range(10):
    first = SCRIPT[li].replace("—", " ").split()[0]
    line_starts.append(kw(norm(first), line_starts[-1] + 0.01 if line_starts else 0))
L = lambda i: line_starts[i - 1]
VO_END = words[-1]["end"]

CUT = "characters/ayoh-mad/02-review/"
ART = {1: ("set-2026-11-26/cutout/pose-01-buka-gerai-cut.png", 1199 / 971, (0.37, 0.25), (0.80, 0.40)),
       2: ("set-2026-11-26/cutout/pose-02-angkat-kotak-cut.png", 1199 / 971, (0.43, 0.20), (0.55, 0.70)),
       3: ("set-2026-11-28/cutout/pose-03-bungkus-pesanan-cut.png", 1232 / 1816, (0.56, 0.22), (0.52, 0.84)),
       4: ("set-2026-11-26/cutout/pose-04-malam-telefon-cut.png", 1199 / 971, (0.44, 0.30), (0.58, 0.64)),
       5: ("set-2026-11-26/cutout/pose-05-termenung-cut.png", 1254 / 928, (0.34, 0.25), (0.29, 0.43)),
       6: ("set-2026-11-26/cutout/pose-06-senyum-yakin-cut.png", 1254 / 928, (0.49, 0.20), (0.60, 0.82)),
       7: ("set-2026-11-26/cutout/pose-07-tunjuk-cut.png", 1254 / 928, (0.52, 0.23), (0.36, 0.64)),
       8: ("set-2026-11-26/cutout/pose-08-hulur-tangan-cut.png", 1254 / 928, (0.53, 0.20), (0.31, 0.77))}
PLATE = {"dawn": "generated/recruitment-01/dawn-market.png", "morning": "generated/recruitment-01/day-market.png", "day": "generated/recruitment-01/day-market.png",
         "night": "generated/recruitment-01/night-stall.png", "dusk": "generated/recruitment-01/dawn-market.png"}
scenes, layers, cues = [], [], []
GRADE_NOW = ["night"]
def mk(a, b, pose, frame, bg, trans="cut", punch=None, grade=None):
    d = {"id": f"v{len(scenes)+1}", "from": round(a, 3), "to": round(b, 3), "pose": pose, "bg": bg, "frame": frame, "cut": True, "trans": trans,
         "push": 0.02, "character": pose is not None, "grade": grade or GRADE_NOW[0]}
    if bg in PLATE and pose: d["plate"] = PLATE[bg]
    if punch is not None: d["punch"] = punch
    if pose:
        img, asp, face, hands = ART[pose]
        d.update(image=CUT + img, aspect=round(asp, 4), focus={"face": list(face), "hands": list(hands)})
    return d
def shot(*a, **k): scenes.append(mk(*a, **k))
def graphic(a, b, trans="cut"): shot(a, b, None, "wide", "brand", trans)
def icon(a, b, ic, label, sub=None, trans="cut", top=False):
    graphic(a, b, trans); layers.append({"id": f"i{len(layers)}", "from": round(a, 3), "dur": round(b - a, 3), "kind": "icon", "props": {"icon": ic, "label": label, **({"sub": sub} if sub else {}), **({"labelTop": True} if top else {})}})
def text(a, b, ws, rv, y=150, h=420, hide=False):
    layers.append({"id": f"t{len(layers)}", "from": round(a, 3), "dur": round(b - a, 3), "kind": "hook", "rv": [round(max(0, x - a), 3) for x in rv], "props": {"y": y, "h": h, "words": ws, **({"hideCaptions": True} if hide else {})}})

# 1 · HOOK — "Pernah dok kito mikir, setaro mano bisnes ni bulih gi kalu pakat buat sapa sorang?"
#   night, phone buzzing, tired face: the cost of doing it alone, shown before it is said
l2 = L(2)
shot(0, kw("setaro") - 0.05, 4, "face", "night", punch=0.07)
shot(kw("setaro") - 0.05, kw("kalu") - 0.05, 4, "medium", "night")
shot(kw("kalu") - 0.05, l2, 4, "hands", "night", "zoom")
# the whole question is on screen within 1 s (read before it is heard), "SORANG?" lands last
text(0.0, l2 - 0.05, [{"text": "jawatan kosong", "size": "s", "style": "gold"}, {"text": "bisnes ni bulih gi", "size": "m"}, {"text": "setaro mano", "size": "m"},
                      {"text": "kalu buat", "size": "s"}, {"text": "sorang?", "size": "xl", "style": "gold"}],
     [0.0, 0.12, 0.3, 0.75, 0.95], y=60, h=700, hide=True)
layers[-1]["props"].update(scale=1.25, backdrop=True)
cues += [{"sfx": "buzz", "at": 0.05, "volume": 0.55}, {"sfx": "buzz", "at": 1.6, "volume": 0.4}]
# 2 · "Adolah satu bendo hok Ayoh Mad belaja sepanjang dok bina Ya Pakcik Frozen… kito dok leh buat sapa abih sorang diri."
GRADE_NOW[0] = "flashback"
shot(l2, kw("ayoh", l2) - 0.05, 5, "wide", "dusk", "flash")
shot(kw("ayoh", l2) - 0.05, kw("kito", l2) - 0.05, 5, "face", "dusk")
k2 = kw("kito", l2)
shot(k2 - 0.05, kw("sorang", k2) - 0.1, 2, "medium", "morning", "whip")
shot(kw("sorang", k2) - 0.1, L(3), 2, "face", "morning", punch=0.05)
text(kw("leh", k2) - 0.05, L(3) - 0.05, [{"text": "dok leh buat", "size": "m"}, {"text": "sorang diri", "size": "xl", "style": "gold"}], [kw("leh", k2), kw("sorang", k2)])
# 3 · "Dari bab jago stok, laye ore beli, atur hanta bare sapa ko cari pelangge baru, semo tu nok ko maso, tenago nge komitmen."
l3 = L(3)
b1, b2, b3, b4 = kw("laye", l3) - 0.06, kw("atur", l3) - 0.06, kw("cari", l3) - 0.06, kw("semo", l3) - 0.06
icon(l3, b1, "box", "Jago stok", trans="whip")
icon(b1, b2, "chat", "Laye ore beli", top=True)
shot(b2, b3, 3, "hands", "morning", "zoom")
text(b2, b3 - 0.03, [{"text": "atur hanta", "size": "m"}, {"text": "bare", "size": "l", "style": "gold"}], [b2, kw("bare", l3)])
icon(b3, b4, "search", "Cari pelangge baru", top=True)
shot(b4, kw("maso", l3) - 0.08, 1, "wide", "dawn", "flash")
shot(kw("maso", l3) - 0.08, L(4), 1, "face", "dawn", punch=0.04)
text(kw("maso", l3) - 0.08, L(4) - 0.05, [{"text": "maso", "size": "l", "style": "gold"}, {"text": "tenago", "size": "l", "style": "gold"}, {"text": "komitmen", "size": "l", "style": "gold"}],
     [kw("maso", l3), kw("tenago", l3), kw("komitmen", l3)], y=130, h=560)
# 4 · "Ayoh Mad yakin, kalu nok bawak bisnes ni gi jauh lagi, kito keno ado satu tim hok kuat."   (back to today)
GRADE_NOW[0] = "present"
l4 = L(4)
shot(l4, kw("kalu", l4) - 0.05, 6, "medium", "day", "fade")
shot(kw("kalu", l4) - 0.05, kw("kito", l4) - 0.05, 6, "face", "day", punch=0.04)
icon(kw("kito", l4) - 0.05, L(5), "team", "Tim hok kuat")
# 5 · "Pasal tu la, la ni Ya Pakcik Frozen bukok duo jawate kosong:"
l5 = L(5)
shot(l5, kw("duo", l5) - 0.1, 7, "medium", "day", "whip")
shot(kw("duo", l5) - 0.1, L(6), 7, "face", "day", "iris", punch=0.06)
text(kw("duo", l5) - 0.1, L(6) - 0.05, [{"text": "duo", "size": "m"}, {"text": "jawate kosong", "size": "xl", "style": "gold"}], [kw("duo", l5), kw("jawate", l5)], y=100, h=380)
# 6 · "Pembantu Bahagian Operasi nge Team Sales."
l6 = L(6)
graphic(l6, L(7), "flash")
text(l6, L(7) - 0.03, [{"text": "pembantu bahagian operasi", "size": "m", "style": "gold"}, {"text": "&", "size": "s"}, {"text": "team sales", "size": "l", "style": "gold"}],
     [l6, kw("nge", l6), kw("team", l6)], y=560, h=640, hide=True)
# 7 · "Kito cari ore hok rajin, reti tanggungjawab, ado semangat nok belaja nge sedio nok membesar sekali nge kompeni."
l7 = L(7)
shot(l7, kw("rajin", l7) - 0.08, 6, "wide", "day", "whip")
shot(kw("rajin", l7) - 0.08, kw("semangat", l7) - 0.08, 6, "medium", "day")
shot(kw("semangat", l7) - 0.08, L(8), 6, "face", "day", punch=0.04)
text(kw("rajin", l7) - 0.08, L(8) - 0.05, [{"text": "rajin", "size": "m", "style": "gold"}, {"text": "reti tanggungjawab", "size": "m"}, {"text": "semangat nok belaja", "size": "m", "style": "gold"}, {"text": "membesar sekali", "size": "m"}],
     [kw("rajin", l7), kw("reti", l7), kw("semangat", l7), kw("membesar", l7)], y=110, h=600)
# 8 · "Bagi Ayoh Mad, ni buke setakat cari make jah. Tapi pelue nok pakat bina bendo hok lebih besa."
l8 = L(8)
graphic(l8, kw("tapi", l8) - 0.05, "whip")
text(l8, kw("tapi", l8) - 0.08, [{"text": "buke setakat", "size": "m"}, {"text": "cari make jah", "size": "l", "style": "strike"}], [kw("buke", l8), kw("make", l8)], y=560, h=640, hide=True)
shot(kw("tapi", l8) - 0.05, L(9), 8, "medium", "day", "zoom")
text(kw("pakat", l8) - 0.05, L(9) - 0.05, [{"text": "pakat bina bendo", "size": "s"}, {"text": "lebih besa", "size": "xl", "style": "gold"}], [kw("pakat", l8), kw("lebih", l8)])
# 9 · "Kalu demo berminat nok tumpe sekaki dale perjalane ni, roger kito kat WhatsApp nombor 016-723 7170."
l9 = L(9)
shot(l9, kw("roger", l9) - 0.08, 8, "face", "day", punch=0.04)
graphic(kw("roger", l9) - 0.08, L(10), "flash")
text(kw("roger", l9) - 0.08, L(10) - 0.03, [{"text": "whatsapp", "size": "m"}, {"text": "016-723 7170", "size": "l", "style": "gold"}], [kw("whatsapp", l9), kw("016", l9)], y=560, h=640, hide=True)
# 10 · "Ya Pakcik Frozen — kito maju samo-samo."
l10 = L(10)
shot(l10, VO_END + 0.3, 8, "wide", "day", "whip")
text(l10, VO_END + 0.25, [{"text": "Ya Pakcik Frozen", "size": "s"}, {"text": "kito maju samo-samo", "size": "l", "style": "gold"}], [l10, kw("kito", l10)])
# KAD JAWATAN (poster facts only — Team Sales salary is not stated, so not shown) + WHATSAPP
JOBS, END = VO_END + 0.3, VO_END + 5.6
graphic(JOBS, END, "flash"); graphic(END, END + 2.8)
layers.append({"id": "jobs", "from": round(JOBS, 3), "dur": round(END - JOBS, 3), "kind": "jobs", "props": {"confirmed": True, "big": True, "at": [0.15, 0.9], "jobs": [
  {"title": "PEMBANTU OPERASI", "points": ["Gaji RM50 – RM60 sehari", "7:30 pagi – 2:30 petang", "Lelaki · umur 20–35", "Lesen kereta atau motosikal", "Sediakan barang & penghantaran sekitar Tumpat"]},
  {"title": "TEAM SALES", "points": ["Gaji basic + komisen setiap bulan", "Utamakan calon berpengalaman", "Cari pelanggan baharu & tingkatkan jualan"]}]}})
layers.append({"id": "end", "from": round(END, 3), "dur": 2.8, "kind": "endcard-placeholder", "props": {"wordmark": True, "headline": "KITO MAJU SAMO-SAMO", "apply": "WhatsApp 016-723 7170"}})
cues += [{"sfx": "riser", "at": round(JOBS - 1.6, 2), "volume": 0.25}, {"sfx": "ding", "at": round(END + 0.4, 2), "volume": 0.35}]
DUR = round(END + 2.8, 2)
props = {"title": "recruitment-01 v4", "duration": DUR, "master": "characters/ayoh-mad/00-master/master-cutout.png", "labels": False,
         "tag": "PREVIEW v4 · TANPA SUARA (tunggu VO Kelantan)" if GUIDE else "PREVIEW v4 · BUKAN FINAL",
         "vo": {"src": VO_SRC, "at": 0.0}, "music": {"src": "music/recruitment-01-perjalanan.mp3", "volume": 0.55 if GUIDE else 0.5, "duckTo": 0.55 if GUIDE else 0.32},
         "words": [{k: w[k] for k in ("text", "start", "end")} for w in words], "scenes": scenes, "layers": layers, "cues": cues,
         "emphasis": {"sorang": "big", "komitmen": "big", "kuat": "big", "kosong": "big", "samo-samo": "script"}}
out = ROOT / "out/.recruitment-01-v4.props.json"
json.dump(props, open(out, "w"), ensure_ascii=False, indent=1)
d = [s["to"] - s["from"] for s in scenes if s["from"] < VO_END]
bad = [s["id"] for s in scenes if s["to"] - s["from"] < 0.35]
print(f"✓ {out.name}: {DUR}s, VO {VO_END:.1f}s ({'GUIDE timing' if GUIDE else 'real VO'}), {len(scenes)} shots (avg {sum(d)/len(d):.2f}s, max {max(d):.2f}s), {len(layers)} layers, {len(words)} words"
      + (f"  ⚠ very short shots: {bad}" if bad else ""))
