import json, re, sys

SB = "/tmp/claude-0/-home-user-Video/715d3f00-c5ce-56c6-92d2-658ba45b7738/scratchpad/"
segs = json.load(open(SB + "asr_v3.json"))

# ---- merge ASR tokens into words (leading space = new word) ----
asr = []
for s in segs:
    cur = None
    for tk in s["tokens"]:
        t = tk["t"]
        if t.startswith(" ") or cur is None:
            if cur and cur["w"].strip():
                asr.append(cur)
            cur = {"w": t.strip(), "s": tk["s"]}
        else:
            cur["w"] += t
    if cur and cur["w"].strip():
        asr.append(cur)
def nrm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
for w in asr: w["n"] = nrm(w["w"])
DUR = 68.284

# ---- canonical script, per beat (the words as they should be spoken / captioned) ----
SCRIPT = {
 "B01": "Maine Claude ko Instagram Edits se jod diya . Ab edit , bolkar hota hai .",
 "B02": "Dekho . Ek prompt , aur clips , subtitles , music , sab set .",
 "B03": "Par Apple silicon Mac chahiye . Aur connect karte waqt log atak jaate hain .",
 "B04": "Bas chaar step . Download . Switch on . Copy paste . Check .",
 "B05": "Step ek . Edits download karo , aur Instagram se sign in .",
 "B06": "Step do . Settings mein Automation on karo , aur Claude Code ka Copy dabao .",
 "B07": "Step teen . Terminal mein paste karo , Enter . Chat mein nahi . Phir Claude restart karo .",
 "B08": "Step chaar . Claude se Edits ke tools poochho . List aayi ? Connected !",
 "B09": "Ab asli maza . Bolo , in clips se reel banao , subtitles aur music ke saath .",
 "B10": "Sab timeline pe aa gaya . Thoda tweak , aur post .",
 "B11": "Atak gaye ? Teen fix . Tools nahi dikhe ? Claude restart karo . Command chat mein gayi ? Terminal mein chalao . Edits home pe hai ? Project kholo .",
 "B12": "Guide chahiye ? Comment karo EDIT , DM kar dunga . Aur haan , yeh reel bhi Claude ne banayi .",
}
ORDER = list(SCRIPT.keys())

# anchor words that survive English-biased ASR reasonably well (normalized)
ANCHORS = {"claude","cloud","instagram","edits","edit","prompt","clips","subtitles","music",
 "apple","silicon","mac","download","switch","copy","paste","check","step","settings",
 "automation","terminal","restart","tools","connected","timeline","tweak","post","fix",
 "command","project","comment","dm","sign","list","reel","real","banao","bolo","guide","chat"}
# map a few script spellings to the form ASR tends to produce
ASRMAP = {"claude":"claude","reel":"real"}

# build ordered list of (beat, word, is_anchor, punct)
words = []
for bid in ORDER:
    toks = SCRIPT[bid].split()
    i = 0
    buf = []
    for tk in toks:
        if tk in ".,?!":
            if buf: buf[-1]["punct"] = tk
            continue
        n = nrm(tk)
        buf.append({"beat": bid, "text": tk, "n": n, "punct": "",
                    "anchor": n in ANCHORS})
    words.extend(buf)

# ---- pin anchors: walk script anchors, find next matching asr word forward ----
ai = 0
for w in words:
    if not w["anchor"]:
        continue
    target = ASRMAP.get(w["n"], w["n"])
    # search a window forward in asr
    found = None
    for j in range(ai, min(len(asr), ai + 12)):
        an = asr[j]["n"]
        if an == target or an == w["n"] or (len(target) >= 4 and (target in an or an in target)):
            found = j; break
    if found is not None:
        w["t"] = asr[found]["s"]
        ai = found + 1

# ---- interpolate non-pinned words between pinned anchors ----
pinned = [i for i, w in enumerate(words) if "t" in w]
if not pinned:
    raise SystemExit("no anchors matched")
# extrapolate ends
if pinned[0] != 0:
    t0 = words[pinned[0]]["t"]
    for i in range(pinned[0]): words[i]["t"] = max(0.0, t0 - 0.28 * (pinned[0] - i))
if pinned[-1] != len(words) - 1:
    tl = words[pinned[-1]]["t"]
    for i in range(pinned[-1] + 1, len(words)):
        words[i]["t"] = min(DUR, tl + 0.28 * (i - pinned[-1]))
for a, b in zip(pinned, pinned[1:]):
    ta, tb = words[a]["t"], words[b]["t"]
    gap = b - a
    for k in range(a + 1, b):
        words[k]["t"] = ta + (tb - ta) * (k - a) / gap
# enforce monotonic
for i in range(1, len(words)):
    if words[i]["t"] <= words[i-1]["t"]:
        words[i]["t"] = round(words[i-1]["t"] + 0.08, 3)
# word end = next word start (cap 0.6), last extends a bit
for i, w in enumerate(words):
    nt = words[i+1]["t"] if i+1 < len(words) else min(DUR, w["t"]+0.5)
    w["end"] = round(min(nt, w["t"] + 0.62), 3)
    w["start"] = round(w["t"], 3)

# ---- beat boundaries ----
beats = []
for bid in ORDER:
    bw = [w for w in words if w["beat"] == bid]
    beats.append({"id": bid, "start": round(bw[0]["start"], 3), "end": round(bw[-1]["end"], 3),
                  "text": " ".join(w["text"] + (w["punct"] if w["punct"] else "") for w in bw)})
# make beats contiguous-ish: next.start = max(next.start, this.end) small clamp handled in gen via cuts

TOTAL = round(DUR + 0.6, 3)
out = {"version": "v3_elevenlabs", "voice_file": "voice/voice_v3.wav",
       "voice_duration": round(DUR, 3), "total_duration": TOTAL, "sample_rate": 48000,
       "beats": beats,
       "words": [{"word": w["text"], "start": w["start"], "end": w["end"], "beat": w["beat"],
                  "punct": w["punct"]} for w in words]}
json.dump(out, open(SB + "timeline_v3.json", "w"), ensure_ascii=False, indent=1)
print("beats:")
for b in beats:
    print(f"  {b['id']}  {b['start']:6.2f} - {b['end']:6.2f}  ({b['end']-b['start']:4.1f}s)  {b['text'][:60]}")
print("total_duration", TOTAL, "words", len(words))
