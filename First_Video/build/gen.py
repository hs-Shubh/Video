# Builds the HyperFrames project: footage-first Edits reel.
# Real recordings carry every beat; light motion graphics + captions on top.
import json, os, re, random
import hf_scenes as S

ROOT = os.path.dirname(os.path.abspath(__file__)) + "/.."
REEL = ROOT + "/reel"
FPS = 30
Fr = 1 / FPS
T = json.load(open(ROOT + "/timeline.json"))
TOTAL = T["total_duration"]
WORDS_RAW = T["words"]
BEATS = {b["id"]: b for b in T["beats"]}
ORDER = [b["id"] for b in T["beats"]]

HL_WORDS = {
    "B01": {"jod", "bolkar"},
    "B02": {"ek", "prompt", "sab", "set"},
    "B03": {"apple", "silicon", "atak"},
    "B04": {"chaar", "download", "switch", "copy", "paste", "check"},
    "B05": {"download", "sign"},
    "B06": {"automation", "copy", "dabao"},
    "B07": {"terminal", "chat", "restart"},
    "B08": {"tools", "connected", "list"},
    "B09": {"maza", "reel", "banao"},
    "B10": {"timeline", "tweak", "post"},
    "B11": {"teen", "fix", "restart", "terminal", "project"},
    "B12": {"comment", "edit", "dm", "claude", "banayi"},
}

WORDS = []
for w in WORDS_RAW:
    nw = dict(w)
    nw["text"] = w["word"]
    nw["t0"] = w["start"]
    nw["t1"] = w["end"]
    nw["hl"] = w["word"].lower() in HL_WORDS.get(w["beat"], set())
    nw["punct"] = ""
    WORDS.append(nw)

for b in T["beats"]:
    beat_words = [w for w in WORDS if w["beat"] == b["id"]]
    tokens = re.findall(r"[A-Za-z0-9'-]+|[.,?!:;]", b["text"])
    wi = 0
    for tok in tokens:
        if re.match(r"^[.,?!:;]+$", tok):
            if 0 < wi <= len(beat_words):
                beat_words[wi - 1]["punct"] = tok
        else:
            wi += 1


def norm(s):
    return re.sub(r"[^a-z0-9/]", "", s.lower())


class Ctx:
    def __init__(self):
        self.beats = BEATS
        self.words = WORDS

    def _find(self, beat, word, occ):
        k = 0
        for w in WORDS:
            if w["beat"] == beat and norm(w["text"]) == norm(word):
                k += 1
                if k == occ:
                    return w
        raise KeyError(f"{beat} {word} {occ}")

    def word(self, beat, word, occ=1):
        return self._find(beat, word, occ)["t0"]

    def word_end(self, beat, word, occ=1):
        return self._find(beat, word, occ)["t1"]


ctx = Ctx()


def wt(beat, word, occ=1, fb=None):
    try:
        return ctx.word(beat, word, occ)
    except KeyError:
        return fb


# ---------- cuts snapped to the music beat grid ----------
bj = json.load(open(ROOT + "/build/beats.json"))
grid = sorted(set(round(x, 3) for x in bj["beats"]))
per = 60 / bj["tempo"]
g0 = grid[0]
while g0 - per > 0:
    g0 -= per
    grid.insert(0, round(g0, 3))
STEPS = {"B05", "B06", "B07", "B08", "B10"}


def snap(t, lo, hi):
    best = None
    for g in grid:
        if lo <= g <= hi and (best is None or abs(g - t) < abs(best - t)):
            best = g
    return round(best, 3) if best is not None else round(t, 3)


cuts = {}
for bid in ORDER:
    s = BEATS[bid]["start"]
    if bid == "B01":
        cuts[bid] = 0.0
    else:
        cuts[bid] = snap(s - 2 * Fr, s - 6 * Fr, s + 2 * Fr)
    cuts[bid] = round(round(cuts[bid] * FPS) / FPS, 4)
ends = {bid: (cuts[ORDER[i + 1]] if i + 1 < len(ORDER) else TOTAL) for i, bid in enumerate(ORDER)}

# ---------- full sound design: (sfx file, time, gain dB) ----------
sfx_moments = [("sting", 0.0, -14)]
# a soft whoosh on every scene transition
for bid in ORDER[1:]:
    sfx_moments.append(("whoosh", round(cuts[bid] - 0.14, 3), -22))
# riser lifting into the proof reveal and into the CTA
sfx_moments.append(("riser", round(BEATS["B02"]["start"] - 1.2, 3), -23))
sfx_moments.append(("riser", round(BEATS["B12"]["start"] - 1.3, 3), -22))
# punctuating hits on the key moments
sfx_moments.append(("impact", round((wt("B02", "Dekho") or BEATS["B02"]["start"]) + 0.08, 3), -15))
sfx_moments.append(("click", round((wt("B06", "on") or BEATS["B06"]["start"] + 2.0) + 0.02, 3), -16))
sfx_moments.append(("chime", round((wt("B08", "connected") or wt("B08", "List") or BEATS["B08"]["start"] + 3.0) + 0.03, 3), -15))
sfx_moments.append(("hit", round((wt("B10", "tweak") or BEATS["B10"]["start"] + 0.4) + 0.03, 3), -15))
sfx_moments.append(("impact", round((wt("B04", "chaar") or BEATS["B04"]["start"]) + 0.05, 3), -17))
sfx_moments.append(("sting", round((wt("B12", "EDIT") or BEATS["B12"]["start"] + 2.0), 3), -13))
sfx_moments = [(f, t, d) for f, t, d in sfx_moments if 0 <= t < TOTAL]
sfx = {"moments": sfx_moments}

# ---------- footage map ----------
PH = "assets/footage/phone/"
SCN = "assets/footage/screen/"
ED = "assets/footage/"
EDM = "assets/footage/edits/"
P169 = (1080, 1920)      # portrait phone clips
PVERT = (1180, 2556)     # vertical phone screen recording
A_SET = (1600, 1254)     # edits settings panel
A_TERM = (2128, 1754)    # masked terminal
A_TOOLS = (1600, 1026)   # claude tools terminal
A_WEB = (1600, 858)      # edits.instagram.com page
A_CTERM = (1600, 1022)   # claude code terminal driving edits (M01)
A_BUILD = (1600, 1034)   # edits building the reel in real time (M16)


def build_scene(bid, s0, dur):
    sc = S.Scene(sid_of[bid], s0, dur, ctx)
    bs, be = BEATS[bid]["start"], BEATS[bid]["end"]

    if bid == "B01":  # Hook
        sc.clip(PH + "IMG_5900.mp4", *P169, frame="full", push="in")
        sc.kicker('<span style="color:#FF8A3D">Claude</span> <span class="ac">&times;</span> <span style="color:#F2489E">Edits</span>',
                  t=s0 + 0.5, out=be - 0.2)

    elif bid == "B02":  # Proof: one prompt, whole reel
        sc.backdrop("IMG_5907")
        sc.clip(PH + "IMG_5907.mp4", *P169, frame="full", push="out")
        sc.kicker("ek prompt", t=s0 + 0.4, out=be - 0.3)

    elif bid == "B03":  # Problem: Apple silicon, stuck
        half = round(dur * 0.52, 3)
        sc.backdrop("edits_web_landing")
        sc.clip(SCN + "edits_web_landing.mp4", *A_WEB, frame="card", start=0.0, length=half, push="in",
                label="Mac with Apple silicon only")
        sc.clip(PH + "IMG_5906.mp4", *P169, frame="full", start=half, push="out")
        sc.pill("Apple silicon?", 330, 250, t=bs + 1.4, kind="warn", icon="spark", out=be - 0.2)

    elif bid == "B04":  # Roadmap: 4 steps
        sc.clip(PH + "IMG_5905.mp4", *P169, frame="full", push="in")
        sc.big('<span class="ac">4</span> steps', y=560, t=s0 + 0.35, size=140, out=be - 0.25)
        sc.sub("bas itna hi", y=760, t=s0 + 0.7, out=be - 0.25)
        sc.dots(4, 4, y=900, t=s0 + 0.9)

    elif bid == "B05":  # Step 1: download + sign in
        sc.backdrop("edits_web_search")
        sc.clip(SCN + "edits_web_search.mp4", *A_WEB, frame="card", push="in", label="Search: instagram edits for mac")
        sc.kicker("Download + Sign in", num="1", t=s0 + 0.3, out=be - 0.2)

    elif bid == "B06":  # Step 2: settings -> automation -> copy
        sc.backdrop("edits_settings")
        sc.clip(ED + "edits_settings.mp4", *A_SET, frame="card", push="in", label="Settings  ›  Automation  ›  ON")
        sc.kicker("Automation ON", num="2", t=s0 + 0.3, out=be - 0.2)
        sc.pill("copy", 760, 250, t=(wt("B06", "copy") or bs + 3.2), kind="acc", icon="spark", out=be - 0.15)

    elif bid == "B07":  # Step 3: paste in the Terminal, not the chat (real Claude Code terminal)
        sc.backdrop("claude_terminal")
        sc.clip(SCN + "claude_terminal.mp4", *A_CTERM, frame="card", push="in", label="In the Terminal, not the chat")
        sc.kicker("Paste + Enter", num="3", t=s0 + 0.3, out=be - 0.2)

    elif bid == "B08":  # Step 4: tools connected
        sc.backdrop("claude_tools")
        sc.clip(SCN + "claude_tools.mp4", *A_TOOLS, frame="card", push="in", label="Claude now controls Edits")
        sc.kicker("Connected", num="4", t=s0 + 0.3, out=be - 0.2)
        sc.pill("tools connected", 300, 250, t=(wt("B08", "connected") or bs + 3.0), kind="ok", icon="check", out=be - 0.2)

    elif bid == "B09":  # Prompt: one line, Claude edits in Edits in real time
        sc.backdrop("edits_building")
        sc.clip(SCN + "edits_building.mp4", *A_BUILD, frame="card", push="in", label="Subtitles + music, automatic")
        sc.kicker("one line. that's it.", t=s0 + 0.4, out=be - 0.3)

    elif bid == "B10":  # Result: tweak + post
        sc.clip(PH + "IMG_5909.mp4", *P169, frame="full", push="out")
        sc.pill("tweak + post", 340, 250, t=(wt("B10", "tweak") or bs + 0.6), kind="acc", icon="spark", out=be - 0.2)

    elif bid == "B11":  # Fixes: footage stays, a synced console writes each error -> fix
        seg = dur / 3.0
        sc.backdrop("IMG_5911")
        sc.clip(PH + "IMG_5910.mp4", *P169, frame="full", start=0.0, length=round(seg, 3), push="in")
        sc.clip(PH + "IMG_5911.mp4", *P169, frame="full", start=round(seg, 3), length=round(seg, 3), push="out")
        sc.clip(PH + "IMG_5909.mp4", *P169, frame="full", start=round(2 * seg, 3), push="in")
        # error -> fix window, written in time with the voiceover
        t_tools = wt("B11", "Tools") or bs + 2.1
        t_restart = wt("B11", "restart") or bs + 3.6
        t_cmd = wt("B11", "Command") or bs + 4.8
        t_term = wt("B11", "Terminal", 1) or bs + 6.0
        t_edits = wt("B11", "Edits") or bs + 7.3
        t_proj = wt("B11", "Project") or bs + 8.6
        sc.fix_console(
            "Agar atak jaye",
            [("Tools nahi dikhe?", "Claude restart karo", t_tools, t_restart),
             ("Command chat mein chali gayi?", "Terminal mein chalao", t_cmd, t_term),
             ("Edits home screen pe hai?", "Ek project kholo", t_edits, t_proj)],
            t_head=(wt("B11", "fix") or bs + 1.0), y=250)

    elif bid == "B12":  # CTA: comment Edit
        sc.backdrop("ScreenRec_175211")
        sc.clip(PH + "ScreenRec_175211_masked.mp4", *PVERT, frame="full", push="in")
        sc.big('comment <span class="ac">EDIT</span>', y=250, t=s0 + 0.5, size=104, pop=True, scrim=True)
        sc.sub("Claude banayega poori reel", y=400, t=s0 + 0.9)

    return sc


# ---------- generate scenes ----------
os.makedirs(REEL + "/compositions", exist_ok=True)
sid_of = {bid: f"s{i + 1:02d}" for i, bid in enumerate(ORDER)}
scene_ids = []
for bid in ORDER:
    sid = sid_of[bid]
    s0 = cuts[bid]
    dur = round(ends[bid] - s0, 4)
    sc = build_scene(bid, s0, dur)
    open(f"{REEL}/compositions/{sid}.html", "w").write(sc.html())
    scene_ids.append((sid, bid, s0, dur))

# remove the old host composition if present (footage-first has no avatar)
for stale in ["host.html"]:
    p = f"{REEL}/compositions/{stale}"
    if os.path.exists(p):
        os.remove(p)

# ---------- captions ----------
KEEP = [("apple", "silicon"), ("sign", "in"), ("ek", "prompt"), ("apne", "aap"),
        ("claude", "ne", "banayi"), ("teen", "fix")]
STEPNUM = {"1", "2", "3", "4"}
ws = WORDS
chunks = []
i = 0
while i < len(ws):
    w = ws[i]
    matched = None
    for ph in KEEP:
        n = len(ph)
        if i + n <= len(ws) and tuple(norm(x["text"]) for x in ws[i:i + n]) == ph and all(x["beat"] == w["beat"] for x in ws[i:i + n]):
            matched = n
            break
    if matched:
        ch = list(range(i, i + matched)); i += matched
    else:
        ch = [i]; i += 1
    # grow chunk up to 3 words within the beat, stop on punctuation
    while len(ch) < 3 and i < len(ws) and ws[i]["beat"] == w["beat"] and not ws[ch[-1]]["punct"]:
        if ws[i]["text"] in STEPNUM:
            break
        if len(ch) == 2 and ws[ch[-1]]["t1"] - ws[ch[0]]["t0"] > 0.8:
            break
        ch.append(i); i += 1
    chunks.append(ch)

cap_items = []
for k, ch in enumerate(chunks):
    t0 = ws[ch[0]]["t0"] - 2 * Fr
    nxt = (ws[chunks[k + 1][0]]["t0"] - 2 * Fr) if k + 1 < len(chunks) else (TOTAL - 0.4)
    endw = ws[ch[-1]]["t1"]
    t1 = nxt if nxt - endw < 0.7 else endw + 0.3
    t1 = max(t1, t0 + 0.5)
    if k == 0:
        t0 = 0.0
    cap_items.append([k, ch, round(t0, 3), round(t1, 3)])

# enforce strictly non-overlapping windows (no reliance on overlap flag)
for k in range(len(cap_items) - 1):
    nt0 = cap_items[k + 1][2]
    if cap_items[k][3] > nt0 - 0.02:
        cap_items[k][3] = round(nt0 - 0.02, 3)
    if cap_items[k][3] <= cap_items[k][2]:
        cap_items[k][3] = round(cap_items[k][2] + 0.2, 3)

cap_html, cj = [], []
for k, ch, t0, t1 in cap_items:
    spans = []
    for j in ch:
        w = ws[j]
        txt = w["text"] + (w["punct"] if w["punct"] and w["punct"] in "?!" else "")
        cls = ' class="hl"' if w["hl"] else ""
        spans.append(f'<span id="cw{j}"{cls}>{S.esc(txt)}</span>')
    cap_html.append(f'<div class="cap clip" id="cc{k}" data-start="{t0}" data-duration="{round(t1 - t0, 3)}" data-track-index="0"><div class="ci" id="ci{k}">{" ".join(spans)}</div></div>')
    cj.append(f'tl.fromTo("#ci{k}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:5*F,ease:"power2.out"}},{0 if k == 0 else t0:.3f});')
cj.insert(0, "const F=1/30; const tl=gsap.timeline({paused:true});")
cj.append(f'tl.set({{}},{{}},{TOTAL - 0.01:.3f});')
cj.append('window.__timelines["captions"] = tl;')
cap_css = (S.FONTS +
           "#root{position:absolute;inset:0;overflow:hidden;font-family:Poppins,sans-serif}"
           ".cap{position:absolute;left:90px;width:900px;bottom:366px;text-align:center}"
           ".ci{display:inline-block;font:800 68px/1.12 Poppins,sans-serif;color:#fff;letter-spacing:-.5px;"
           "-webkit-text-stroke:3px #0B0F18;paint-order:stroke fill;text-shadow:0 5px 16px rgba(0,0,0,.72),0 1px 2px rgba(0,0,0,.9)}"
           ".hl{display:inline-block;background:linear-gradient(90deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%);"
           "-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-stroke:0;text-shadow:none;"
           "filter:drop-shadow(0 4px 10px rgba(0,0,0,.75)) drop-shadow(0 0 2px rgba(0,0,0,.9))}")
open(REEL + "/compositions/captions.html", "w").write(
    "<template>\n<style>" + cap_css + "</style>\n"
    '<div id="root" data-composition-id="captions" data-width="1080" data-height="1920">\n'
    + "\n".join(cap_html) + "\n</div>\n<script>\n(function(){\n" + "\n".join(cj) + "\n})();\n</script>\n</template>\n")

# ---------- index ----------
scene_divs = []
for sid, bid, s0, d in scene_ids:
    scene_divs.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                      f'data-start="{s0}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" '
                      f'data-width="1080" data-height="1920" style="z-index:10"></div>')
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <script src="assets/vendor/TextPlugin.min.js"></script>
    <script>gsap.registerPlugin(TextPlugin);</script>
    <style>
      {S.FONTS}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0B0F18; }}
      #root {{ position:relative; width:100%; height:100%; background:#0B0F18; font-family:Poppins, sans-serif; }}
      #grain {{ position:absolute; inset:0; background:url(assets/img/noise.png); background-size:256px 256px; opacity:.04; mix-blend-mode:overlay; z-index:90; pointer-events:none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{chr(10).join(scene_divs)}
      <div id="capscrim" style="position:absolute;left:0;right:0;bottom:0;height:620px;z-index:35;pointer-events:none;background:linear-gradient(0deg,rgba(6,9,16,.72) 0%,rgba(6,9,16,.34) 42%,rgba(6,9,16,0) 100%)"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:40"></div>
      <div id="grain"></div>
      <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set({{}}, {{}}, {TOTAL - 0.01:.3f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(REEL + "/index.html", "w").write(index)

# ---------- plan ----------
json.dump({"cuts": cuts, "sfx": sfx, "scenes": scene_ids,
           "captions": [(k, [ws[j]["text"] for j in ch], t0, t1) for k, ch, t0, t1 in cap_items],
           "grid_tempo": bj["tempo"], "total": TOTAL},
          open(ROOT + "/build/plan.json", "w"), indent=1)
print("ok total", TOTAL, "scenes", len(scene_ids), "caption chunks", len(cap_items))
print("cuts", json.dumps(cuts))
print("sfx", json.dumps(sfx))
