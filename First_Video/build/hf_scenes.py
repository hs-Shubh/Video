# The 12 Edits-only scenes. V4 "7 worlds" approach.
# Every on-screen overlay string uses generic recreations. No official logos.
import json, math, random
from hf_common import *

F = 1 / 30

import re as _re


def fix_sets(js):
    """Initial states go through gsap.set (immediate), not a zero-time set inside the paused timeline."""
    return _re.sub(r'tl\.set\(("[^"]*"),(\{[^{}]*\}),0\)', r'gsap.set(\1,\2)', js)


class Sc:
    HOT = [(250, 170), (680, 330), (466, 300), (300, 420)]

    def add_screen(self, html):
        self.screen_extra.append(html)

    def auto_camera(self):
        """Hard reframe cuts about every 2.2 s wherever the scene has no zoom move of its own."""
        busy = []
        for m in _re.finditer(r'(zoomTo|zoomOut)\("[^"]+",([0-9.]+)', "\n".join(self.j)):
            t0 = float(m.group(2))
            busy.append((t0 - 0.2, t0 + (1.7 if m.group(1) == "zoomTo" else 0.5)))
        step = getattr(self, "cam_step", 2.0)
        t, k, out = self.s0 + getattr(self, "cam_start", 1.9), 0, []
        end = self.s0 + self.dur - 0.7
        while t < end:
            if not any(a - 0.3 <= t <= b for a, b in busy):
                hot = getattr(self, "hot", self.HOT)
                hx, hy = hot[k % len(hot)]
                sc = (1.65, 1.2, 1.55, 1.2)[k % 4]
                out.append(f'camCut("{self.p}-zoom",{t:.3f},{hx},{hy},{sc});')
                k += 1
                t += step
            else:
                t += 0.25
        return out

    def __init__(self, sid, s0, dur, ctx):
        self.screen_extra = []
        self.screen_html = None
        self.auto_cam = True
        self.id, self.s0, self.dur, self.ctx = sid, s0, dur, ctx
        self.m, self.j = [], []
        self.p = sid

    def w(self, beat, word, occ=1):
        return self.ctx.word(beat, word, occ)

    def we(self, beat, word, occ=1):
        return self.ctx.word_end(beat, word, occ)

    def trig(self, beat, word, occ=1):
        return max(self.s0, self.w(beat, word, occ) - 1.5 * F)

    def js(self, s):
        self.j.append(s)

    def add(self, s):
        self.m.append(s)

    def glass_style(self, x, y):
        return f"background-position:0 0,0 0,-{int(x)}px -{int(y)}px;"

    def chip(self, cid, text, ic, x, y, t, out=None, center_row=False, wrap_w=None, cls="glass"):
        icon_html = icon(ic, 32, "#FF9F1C" if ic else "#fff", 2.4) if ic else ""
        style = self.glass_style(x, y)
        if wrap_w:
            inner = f'<div class="chip chip2 {cls}" id="{cid}" style="position:relative;{style};max-width:{wrap_w}px">{icon_html}<span>{text}</span></div>'
        else:
            inner = f'<div class="chip {cls}" id="{cid}" style="position:relative;{style}">{icon_html}<span>{text}</span></div>'
        if center_row:
            self.add(f'<div class="abs" style="left:60px;width:960px;top:{y}px;display:flex;justify-content:center">{inner}</div>')
        else:
            self.add(f'<div class="abs" style="left:{x}px;top:{y}px">{inner}</div>')
        self.js(f'tl.set("#{cid}",{{opacity:0}},0);')
        self.js(f'enter("#{cid}",{t:.3f});')
        if out:
            self.js(f'leave("#{cid}",{out:.3f});')

    def pill(self, cid, text, x, y, t, kind="ok", out=None, center_row=False):
        ic = icon("check", 34, "#07210f", 3) if kind == "ok" else icon("alert", 32, "#2a0606", 2.6)
        inner = f'<div class="pill {kind}" id="{cid}" style="position:relative">{ic}<span>{text}</span></div>'
        if center_row:
            self.add(f'<div class="abs" style="left:60px;width:960px;top:{y}px;display:flex;justify-content:center">{inner}</div>')
        else:
            self.add(f'<div class="abs" style="left:{x}px;top:{y}px">{inner}</div>')
        self.js(f'tl.set("#{cid}",{{opacity:0}},0);')
        self.js(f'popIn("#{cid}",{t:.3f},0.6);')
        if out:
            self.js(f'leave("#{cid}",{out:.3f});')

    def badge(self, cid, text, t, x=40, y=124):
        self.add(f'<div class="badge" id="{cid}" style="left:{x}px;top:{y}px">{text}</div>')
        self.js(f'tl.set("#{cid}",{{opacity:0}},0);')
        self.js(f'popIn("#{cid}",{t:.3f},0.4);')

    def laptop(self, screen_html, push=True):
        p = self.p
        self.screen_html = screen_html
        self.add("%%SCREEN%%")
        self.js(f'gsap.set("#{p}-zoom",Object.assign({{transformOrigin:"0 0"}},camState(SW/2,SH/2,WIDE)));')
        if push:
            self.js(f'tl.fromTo("#{p}-push",{{scale:1}},{{scale:1.03,duration:{max(0.5, self.dur - 0.05):.3f},ease:"none",transformOrigin:"50% 50%"}},0);')

    def cursor(self, x, y, hidden=False):
        self.js(f'tl.set("#{self.p}-cur",{{x:{x},y:{y},opacity:{0 if hidden else 1}}},0);')

    def html(self):
        p = self.p
        if self.screen_html is not None:
            scr = (f'<div class="screen" id="{p}-screen" data-layout-ignore><div class="push" id="{p}-push"><div class="zoom" id="{p}-zoom">{self.screen_html}'
                   + "".join(self.screen_extra) + f'<div class="ripple" id="{p}-rip"></div>{cursor_svg(p + "-cur")}</div></div></div>')
            self.m = [scr if x == "%%SCREEN%%" else x for x in self.m]
            if self.auto_cam:
                self.j = self.auto_camera() + self.j
        self.m = [_re.sub(r'(<div[^>]*class="[^"]*\bglass\b[^"]*"[^>]*>)', r'\1<i class="sheen"></i>', x) for x in self.m]
        return ("<template>\n<style>" + CSS + "</style>\n"
                f'<div id="root" data-composition-id="{self.id}" data-width="1080" data-height="1920">\n'
                + "\n".join(self.m) + "\n</div>\n<script>\n(function(){\n"
                f"const S0 = {self.s0:.4f};\n" + JS_HELPERS + "\n" + fix_sets("\n".join(self.j))
                + f'\nwindow.__timelines["{self.id}"] = tl;\n}})();\n</script>\n</template>\n')


# ---------------------------------------------------------------- shared builders

def prompt_bar(p, y=826):
    return (f'<div class="abs" style="left:60px;width:960px;top:{y}px;display:flex;justify-content:center">'
            f'<div class="monobox glass" id="{p}-pb" style="position:relative;width:760px;height:92px;display:flex;align-items:center;gap:18px;padding:0 30px;{"background-position:0 0,0 0,-160px -" + str(y) + "px"}">'
            f'{icon("terminal", 34, "#FF9F1C", 2.2)}<span id="{p}-pbt"></span><span class="caret"></span></div></div>')


def video_bg(p, vid, src, w=1080, h=1920, fit="cover", extra_style="", data_start=0, data_duration=None):
    """Full-frame video background element (muted, timed for HyperFrames)."""
    dd = f' data-duration="{data_duration}"' if data_duration else ""
    return (f'<video id="{p}-{vid}" class="abs clip" muted playsinline preload="auto" '
            f'data-start="{data_start}"{dd} '
            f'style="left:0;top:0;width:{w}px;height:{h}px;object-fit:{fit};{extra_style}">'
            f'<source src="{src}" type="video/mp4"></video>')


def kinetic_slam(p, sid, text, accent_word=None, y=680, fs=180):
    """Full-frame kinetic text slam. Returns HTML. Use popIn for animation."""
    words = text.split()
    spans = []
    for w in words:
        if accent_word and w.lower() == accent_word.lower():
            spans.append(f'<span style="color:#FF9F1C">{esc(w)}</span>')
        else:
            spans.append(esc(w))
    return (f'<div class="abs" id="{p}-{sid}" style="left:60px;right:60px;top:{y}px;text-align:center;'
            f'font:900 {fs}px/1.0 Poppins, sans-serif;color:#fff;letter-spacing:-2px;'
            f'text-shadow:0 8px 40px rgba(0,0,0,.7)">{" ".join(spans)}</div>')


def confetti_html(p, cid, n=24):
    """CSS confetti burst container."""
    colors = ["#FF9F1C", "#2FD27A", "#FF4D4D", "#4a9eff", "#fff", "#e5870c", "#b9acee"]
    rnd = random.Random(42 + hash(cid))
    parts = []
    for i in range(n):
        c = colors[i % len(colors)]
        x = rnd.randint(100, 980)
        sz = rnd.randint(8, 18)
        rot = rnd.randint(0, 360)
        parts.append(f'<div class="abs" id="{p}-{cid}p{i}" style="left:{x}px;top:800px;width:{sz}px;height:{sz * rnd.choice([1, 2, 3]) // 2}px;'
                     f'background:{c};border-radius:{sz // 4}px;transform:rotate({rot}deg);opacity:0"></div>')
    return f'<div class="abs" id="{p}-{cid}" style="left:0;top:0;width:1080px;height:1920px;pointer-events:none">{"".join(parts)}</div>'


def confetti_js(p, cid, t, n=24):
    """JS to animate confetti burst."""
    rnd = random.Random(42 + hash(cid))
    js = []
    for i in range(n):
        rnd.randint(100, 980)  # consume same seed as html
        rnd.randint(8, 18)
        rnd.choice([1, 2, 3])
        x_off = rnd.randint(-200, 200)
        y_off = rnd.randint(-900, -300)
        rot = rnd.randint(-540, 540)
        dur = 0.6 + rnd.random() * 0.5
        js.append(f'tl.fromTo("#{p}-{cid}p{i}",{{opacity:1,y:0,x:0}},{{opacity:0,y:{y_off},x:{x_off},rotation:{rot},duration:{dur:.2f},ease:"power2.out"}},L({t:.3f}));')
    return "\n".join(js)


def achievement_card(p, cid, title, subtitle, x=140, y=740):
    """Achievement unlocked style card."""
    return (f'<div class="glass abs" id="{p}-{cid}" style="left:{x}px;top:{y}px;width:800px;height:160px;border-radius:36px;'
            f'display:flex;align-items:center;gap:28px;padding:0 40px;background-position:0 0,0 0,-{x}px -{y}px">'
            f'<i class="sheen"></i>'
            f'<div style="width:80px;height:80px;border-radius:24px;background:linear-gradient(135deg,#FF9F1C,#e5870c);'
            f'display:flex;align-items:center;justify-content:center;box-shadow:0 4px 16px rgba(255,159,28,.4)">'
            f'{icon("check", 44, "#0E1422", 3)}</div>'
            f'<div><div style="font:800 44px/1.1 Poppins, sans-serif;color:#fff">{esc(title)}</div>'
            f'<div style="font:500 28px/1.2 Poppins, sans-serif;color:rgba(255,255,255,.65);margin-top:4px">{esc(subtitle)}</div></div></div>')


def fix_card(p, num, title, fix_text, y):
    """A single troubleshooting fix card."""
    cid = f"{p}-fix{num}"
    return (f'<div class="glass abs" id="{cid}" style="left:60px;right:60px;top:{y}px;padding:28px 32px;border-radius:28px;'
            f'background-position:0 0,0 0,-60px -{y}px">'
            f'<i class="sheen"></i>'
            f'<div style="display:flex;align-items:center;gap:18px;margin-bottom:12px">'
            f'<div style="width:52px;height:52px;border-radius:16px;background:#FF9F1C;color:#0E1422;'
            f'font:800 28px/52px Poppins, sans-serif;text-align:center">{num}</div>'
            f'<div style="font:700 36px/1.1 Poppins, sans-serif;color:#fff">{esc(title)}</div></div>'
            f'<div style="font:500 28px/1.3 Poppins, sans-serif;color:rgba(255,255,255,.75)">{esc(fix_text)}</div></div>')


# ---------------------------------------------------------------- S01 Hook (W7 kinetic + W6 B-roll)
def s01(c):
    p = c.p
    c.auto_cam = False
    # Full frame B-roll video of hands typing with "Claude x Edits" on monitor
    c.add(video_bg(p, "broll", "assets/footage/phone/IMG_5900.mp4", fit="cover",
                   extra_style="opacity:0"))
    # Kinetic slam overlay
    c.add(kinetic_slam(p, "slam", "EDIT BOLKAR", accent_word="BOLKAR", y=620, fs=200))
    # Title block
    c.add(f'<div class="title" id="{p}-tt" style="left:306px;top:972px;width:640px">'
          f'<div id="{p}-l1" style="opacity:0">CLAUDE</div>'
          f'<div><span id="{p}-p1" class="saff" style="opacity:0">+ </span>'
          f'<span id="{p}-l2" style="display:inline-block;opacity:0">EDITS</span></div></div>')
    c.add(prompt_bar(p))
    # Animation
    s0 = c.s0
    # B-roll fades in first
    c.js(f'tl.fromTo("#{p}-broll",{{opacity:0}},{{opacity:0.6,duration:0.3}},L({s0:.3f}));')
    # Slam appears at "bolkar"
    t_bol = c.trig("B01", "bolkar")
    c.js(f'tl.set("#{p}-slam",{{opacity:0}},0);')
    c.js(f'tl.fromTo("#{p}-slam",{{opacity:0,scale:2.2,rotation:-8}},{{opacity:1,scale:1,rotation:0,duration:8*F,ease:"back.out(2.8)",transformOrigin:"50% 50%"}},L({t_bol:.3f}));')
    # Fade out slam and B-roll for title
    t_title = c.we("B01", "bolkar") + 0.3
    c.js(f'tl.to("#{p}-slam",{{opacity:0,duration:6*F}},L({t_title:.3f}));')
    c.js(f'tl.to("#{p}-broll",{{opacity:0,duration:0.3}},L({t_title:.3f}));')
    # Title lines
    te = c.trig("B01", "Edits")
    c.js(f'tl.fromTo("#{p}-l2",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:9*F,ease:"back.out(2.2)",transformOrigin:"0% 60%"}},L({te:.3f}));')
    tset = c.we("B01", "Edits") + 0.15
    c.js(f'enter("#{p}-l1",{tset:.3f},18); enter("#{p}-p1",{tset + 0.08:.3f},12);')
    c.js(f'typeText("#{p}-pbt","edit my reel",{s0 + 0.5:.3f},20);')


# ---------------------------------------------------------------- S02 Proof (W1 Edits timeline + W7 slam)
def s02(c):
    p = c.p
    ed = win(f"{p}-wE", 8, 30, 916, 544, "Edits", edits_editor(f"{p}e", 916, 516), "#161a23")
    c.laptop(f'<div class="wall"></div>{menubar("Edits")}{ed}')
    c.cursor(520, 300)
    t0 = c.s0
    t_fill = t0 + 0.4
    c.js(edits_fill_js(f"{p}e", t_fill, 1.2))
    cx, cy = 8 + 96 + 60, 30 + 28 + 258 + 22 + 18
    c.js(f'cursorTo("{p}-cur",{t0:.3f},{cx + 10},{cy + 30},0.45);')
    c.js(f'zoomTo("{p}-zoom",{t_fill - 0.3:.3f},{cx},{cy},2.0,0.4);')
    c.js(f'clickAt("{p}-rip",{t_fill:.3f},{cx},{cy});')
    c.js(f'zoomOut("{p}-zoom",{t_fill + 1.65:.3f},0.4);')
    c.js(f'tl.fromTo("#{p}e-ph",{{x:0}},{{x:520,duration:1.1,ease:"power3.in"}},L({t_fill + 2.2:.3f}));')
    c.js(f'tl.to("#{p}e-ph",{{x:600,duration:1.2,ease:"none"}},L({t_fill + 3.3:.3f}));')
    c.chip(f"{p}-c1", "1 prompt", "terminal", 0, 826, c.trig("B02", "ek"), center_row=True)
    x, y = ZR[0], 968
    rows = [("Clips", "film", "clips"), ("Subtitles", "text", "subtitles"), ("Music", "music", "music")]
    inner = "".join(f'<div class="chip" id="{p}-r{i}" style="position:relative;height:72px;padding:0 8px;opacity:0">{icon(ic, 34, "#FF9F1C", 2.4)}<span>{t}</span></div>'
                    for i, (t, ic, wd) in enumerate(rows))
    c.add(f'<div class="glass abs" id="{p}-card" style="left:{x}px;top:{y}px;width:420px;padding:18px 26px;{c.glass_style(x, y)}">{inner}</div>')
    c.js(f'tl.set("#{p}-card",{{opacity:0}},0);')
    c.js(f'enter("#{p}-card",{c.trig("B02", "clips"):.3f});')
    for i, (t, ic, wd) in enumerate(rows):
        c.js(f'enter("#{p}-r{i}",{c.trig("B02", wd):.3f},14);')


# ---------------------------------------------------------------- S03 Problem (W6 B-roll + W1 info cards)
def s03(c):
    p = c.p
    c.auto_cam = False
    # B-roll: frustrated person at laptop
    c.add(video_bg(p, "broll", "assets/footage/phone/IMG_5913.mp4", fit="cover",
                   extra_style="opacity:0"))
    # Dark overlay for readability
    c.add(f'<div class="abs" id="{p}-overlay" style="left:0;top:0;width:1080px;height:1920px;'
          f'background:linear-gradient(rgba(14,20,34,.3),rgba(14,20,34,.85));opacity:0"></div>')
    # Info cards
    x = 60
    y1, y2 = 958, 1200
    c.add(f'<div class="glass abs" id="{p}-k1" style="left:{x}px;top:{y1}px;width:960px;height:190px;{c.glass_style(x, y1)}">'
          f'<i class="sheen"></i>'
          f'<div class="title" style="left:30px;top:22px;font-size:56px">Edits for Mac</div>'
          f'<div class="chip" id="{p}-k1c" style="left:22px;top:108px;height:62px;font-size:33px;background:rgba(255,255,255,.08);padding:0 22px 0 16px">'
          f'{icon("chip", 30, "#FF9F1C", 2.2)}<span>Apple silicon (M1 or later)</span></div></div>')
    c.add(f'<div class="glass abs" id="{p}-k2" style="left:{x}px;top:{y2}px;width:960px;height:140px;{c.glass_style(x, y2)}">'
          f'<i class="sheen"></i>'
          f'<div class="chip" id="{p}-k2c" style="left:22px;top:36px;height:62px;font-size:33px;background:rgba(255,255,255,.08);padding:0 22px 0 16px">'
          f'{icon("alert", 30, "#FF4D4D", 2.2)}<span>Log atak jaate hain connecting time</span></div></div>')
    # Animation
    t0 = c.s0
    c.js(f'tl.fromTo("#{p}-broll",{{opacity:0}},{{opacity:0.7,duration:0.4}},L({t0:.3f}));')
    c.js(f'tl.fromTo("#{p}-overlay",{{opacity:0}},{{opacity:1,duration:0.4}},L({t0:.3f}));')
    for s in (f"{p}-k1", f"{p}-k1c", f"{p}-k2", f"{p}-k2c"):
        c.js(f'tl.set("#{s}",{{opacity:0}},0);')
    t1 = c.trig("B03", "Edits")
    c.js(f'enter("#{p}-k1",{t1:.3f}); enter("#{p}-k1c",{c.trig("B03", "Apple"):.3f},14);')
    t2 = c.trig("B03", "atak")
    c.js(f'enter("#{p}-k2",{t2:.3f}); enter("#{p}-k2c",{t2 + 0.15:.3f},14);')


# ---------------------------------------------------------------- S04 Roadmap (W4 step counter + W7 kinetic)
def s04(c):
    p = c.p
    c.auto_cam = False
    # Background gradient
    c.add(f'<div class="abs" style="left:0;top:0;width:1080px;height:1920px;'
          f'background:radial-gradient(circle at 50% 40%,#1a2744 0%,#0E1422 70%)"></div>')
    # "4 STEPS" kinetic
    c.add(kinetic_slam(p, "slam4", "4 STEPS", accent_word="4", y=300, fs=220))
    # Step list items
    steps = [("1", "Download", "download"), ("2", "Switch ON", "toggle"),
             ("3", "Copy-paste", "copy"), ("4", "Check", "check")]
    for i, (num, label, ic_name) in enumerate(steps):
        y = 620 + i * 120
        c.add(f'<div class="abs" id="{p}-st{i}" style="left:140px;top:{y}px;display:flex;align-items:center;gap:24px;opacity:0">'
              f'<div style="width:72px;height:72px;border-radius:22px;background:{"#FF9F1C" if i == 0 else "rgba(255,255,255,.1)"};'
              f'color:{"#0E1422" if i == 0 else "#fff"};font:800 36px/72px Poppins, sans-serif;text-align:center">{num}</div>'
              f'<span style="font:600 44px/1 Poppins, sans-serif;color:#fff">{esc(label)}</span>'
              f'{icon(ic_name, 36, "#FF9F1C", 2.2)}</div>')
    # Animation
    t0 = c.s0
    c.js(f'tl.set("#{p}-slam4",{{opacity:0}},0);')
    c.js(f'tl.fromTo("#{p}-slam4",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:10*F,ease:"back.out(2)"}},L({t0 + 0.3:.3f}));')
    # Steps appear on "Download", "Switch", "Copy", "Check"
    t_dl = c.trig("B04", "Download")
    c.js(f'tl.to("#{p}-slam4",{{opacity:0,y:-80,duration:6*F}},L({t_dl - 0.1:.3f}));')
    for i, word in enumerate(["Download", "Switch", "Copy-paste", "Check"]):
        try:
            tw = c.trig("B04", word.split("-")[0])
        except KeyError:
            tw = t_dl + i * 0.5
        c.js(f'tl.fromTo("#{p}-st{i}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:8*F,ease:"power3.out"}},L({tw:.3f}));')
    # "Bas" pill
    t_bas = c.trig("B04", "Bas")
    c.pill(f"{p}-bas", "Bas. Done.", 0, 1120, t_bas, "ok", center_row=True)


# ---------------------------------------------------------------- S05 Step 1 (W2 download page + W6 B-roll)
def s05(c):
    p = c.p
    # Edits download page recreation on laptop
    body = (f'<div style="padding:28px 32px">'
            f'<div class="bar" style="width:120px;height:12px;margin-bottom:22px"></div>'
            f'<div style="font:800 32px/1.1 Poppins, sans-serif;color:#fff;margin-bottom:16px">Instagram Edits</div>'
            f'<div style="font:500 16px/1.4 Inter, sans-serif;color:#aab2c4;margin-bottom:20px">Create and edit short-form videos</div>'
            f'<div id="{p}-dlbtn" style="display:inline-flex;align-items:center;gap:10px;padding:12px 28px;border-radius:12px;'
            f'background:#FF9F1C;font:700 18px Inter, sans-serif;color:#0E1422;opacity:0">'
            f'{icon("download", 20, "#0E1422", 2.4)} Download for Mac</div>'
            f'<div class="bar" style="width:200px;margin-top:28px"></div>'
            f'<div class="bar" style="width:260px;margin-top:12px"></div>'
            f'<div class="bar" style="width:180px;margin-top:12px"></div></div>')
    browser_body = (f'{menubar("Browser")}'
                    f'<div style="position:absolute;left:0;top:24px;right:0;height:36px;background:#1c2030;display:flex;align-items:center;padding:0 60px">'
                    f'<div id="{p}-url" style="flex:1;height:26px;border-radius:8px;background:#0d1018;padding:0 12px;font:500 13px/26px Inter, sans-serif;color:#8a93a6"></div></div>'
                    f'<div style="position:absolute;left:0;top:60px;right:0;bottom:0;background:#0f1320">{body}</div>')
    bw = win(f"{p}-bw", 16, 30, 900, 520, "Browser", browser_body, "#161a23")
    c.laptop(f'<div class="wall"></div>{bw}{dock(p, running=("finder", "edits", "claude", "terminal"))}')
    c.cursor(400, 300, hidden=True)
    t0 = c.s0
    c.js(f'typeText("#{p}-url","instagram.com/edits/download",{t0 + 0.2:.3f},25);')
    t_dl = c.trig("B05", "download")
    c.js(f'tl.fromTo("#{p}-dlbtn",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:8*F,ease:"back.out(2)"}},L({t_dl:.3f}));')
    # Sign in chip
    t_si = c.trig("B05", "sign")
    c.chip(f"{p}-si", "Sign in with Instagram", "user", 0, 826, t_si, center_row=True)


# ---------------------------------------------------------------- S06 Step 2 (W1 Settings toggle)
def s06(c):
    p = c.p
    # Settings window with Automation toggle
    settings_body = (f'<div style="padding:18px 24px;font:600 14px Inter, sans-serif;color:#e8ecf5">'
                     f'<div class="bar" style="width:80px;height:10px;margin-bottom:20px"></div>'
                     f'<div style="margin-bottom:14px;color:#8a93a6;font-size:12px">GENERAL</div>'
                     f'<div class="bar" style="width:160px;margin-bottom:14px"></div>'
                     f'<div class="bar" style="width:140px;margin-bottom:28px"></div>'
                     f'<div style="margin-bottom:14px;color:#8a93a6;font-size:12px">AUTOMATION</div>'
                     f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px">'
                     f'<span>Enable Automation Server</span>'
                     f'<div id="{p}-tog" style="width:46px;height:26px;border-radius:13px;background:#3a4256;position:relative;cursor:pointer">'
                     f'<div id="{p}-togk" style="position:absolute;left:3px;top:3px;width:20px;height:20px;border-radius:10px;background:#fff"></div></div></div>'
                     f'<div id="{p}-copyrow" style="display:flex;align-items:center;gap:12px;padding:12px 16px;border-radius:10px;'
                     f'background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);opacity:0">'
                     f'{icon("copy", 20, "#FF9F1C", 2)} '
                     f'<span style="font:500 13px JetBrains Mono, monospace;color:#8a93a6">token hidden</span>'
                     f'<div id="{p}-copybtn" style="margin-left:auto;padding:4px 14px;border-radius:6px;background:#FF9F1C;'
                     f'color:#0E1422;font:700 12px Inter, sans-serif">Copy</div></div></div>')
    sw = win(f"{p}-sw", 120, 60, 692, 420, "Edits Settings", settings_body, "#1a1f2b")
    c.laptop(f'<div class="wall"></div>{menubar("Edits")}{sw}{dock(p, running=("finder", "edits", "claude", "terminal"))}')
    c.cursor(600, 250)
    t0 = c.s0
    # Toggle animation
    t_on = c.trig("B06", "on")
    c.js(f'cursorTo("{p}-cur",{t_on - 0.3:.3f},680,250,0.4);')
    c.js(f'clickAt("{p}-rip",{t_on:.3f},680,250);')
    c.js(f'tl.to("#{p}-tog",{{background:"#2FD27A",duration:0.2}},L({t_on:.3f}));')
    c.js(f'tl.to("#{p}-togk",{{x:20,duration:0.2,ease:"back.out(1.4)"}},L({t_on:.3f}));')
    # Copy row appears
    t_copy = c.trig("B06", "Copy")
    c.js(f'tl.fromTo("#{p}-copyrow",{{opacity:0,y:12}},{{opacity:1,y:0,duration:8*F,ease:"power3.out"}},L({t_copy:.3f}));')
    c.chip(f"{p}-c1", "Automation ON", "toggle", 0, 826, t_on + 0.3, center_row=True)


# ---------------------------------------------------------------- S07 Step 3 (W1 Terminal + W6 B-roll)
def s07(c):
    p = c.p
    # Terminal window
    term_lines = [
        f'<div class="tline"><span class="tdim">%%</span> <span id="{p}-cmd"></span><span class="caret" id="{p}-caret"></span></div>',
        f'<div class="tline" id="{p}-out1" style="opacity:0"><span class="tok">Connecting to Edits...</span></div>',
        f'<div class="tline" id="{p}-out2" style="opacity:0"><span class="tok">MCP server registered</span></div>',
    ]
    term_body = f'<div class="term" style="padding:14px 18px">{"".join(term_lines)}</div>'
    tw = win(f"{p}-tw", 40, 60, 852, 300, "Terminal", term_body, "#0c0f16")
    c.laptop(f'<div class="wall"></div>{menubar("Terminal")}{tw}{dock(p, running=("finder", "edits", "claude", "terminal"))}')
    c.cursor(400, 200, hidden=True)
    t0 = c.s0
    # Type the paste command
    t_term = c.trig("B07", "Terminal")
    c.js(f'typeText("#{p}-cmd","npx edits-mcp@latest",{t_term:.3f},22);')
    # Output appears
    t_enter = c.trig("B07", "Enter")
    c.js(f'tl.set("#{p}-caret",{{opacity:0}},L({t_enter:.3f}));')
    c.js(f'tl.fromTo("#{p}-out1",{{opacity:0}},{{opacity:1,duration:4*F}},L({t_enter + 0.2:.3f}));')
    c.js(f'tl.fromTo("#{p}-out2",{{opacity:0}},{{opacity:1,duration:4*F}},L({t_enter + 0.6:.3f}));')
    # Warning chip
    t_dh = c.trig("B07", "Dhyan")
    c.chip(f"{p}-warn", "Terminal mein, chat mein nahi", "alert", 0, 826, t_dh, center_row=True)


# ---------------------------------------------------------------- S08 Step 4 (W1 tool list + W4 celebration)
def s08(c):
    p = c.p
    # Claude chat window showing tool list
    chat_body = claude_chat(p + "c", 880, 480)
    cw = win(f"{p}-cw", 26, 46, 880, 480, "Claude", chat_body, "#282624")
    c.laptop(f'<div class="wall"></div>{menubar("Claude")}{cw}{dock(p, running=("finder", "edits", "claude", "terminal"))}')
    c.cursor(400, 300, hidden=True)
    t0 = c.s0
    # Type question
    t_tools = c.trig("B08", "tools")
    c.js(f'typeText("#{p}c-input","Edits ke tools kya hain?",{t0 + 0.3:.3f},18);')
    # Tool list response appears
    tools = ["create_project", "add_clips", "add_subtitles", "add_music", "export_reel"]
    tool_html = "".join(f'<div id="{p}-tool{i}" style="font:500 14px JetBrains Mono, monospace;color:#2FD27A;'
                        f'margin:4px 0;opacity:0">{esc(t)}</div>' for i, t in enumerate(tools))
    c.add_screen(f'<div class="abs" style="left:84px;top:106px;width:700px">{tool_html}</div>')
    for i in range(len(tools)):
        c.js(f'tl.fromTo("#{p}-tool{i}",{{opacity:0,x:-16}},{{opacity:1,x:0,duration:6*F,ease:"power3.out"}},L({t_tools + 0.3 + i * 0.12:.3f}));')
    # "CONNECTED!" celebration
    t_conn = c.trig("B08", "connected")
    c.add(confetti_html(p, "conf"))
    c.js(confetti_js(p, "conf", t_conn))
    c.add(achievement_card(p, "ach", "CONNECTED!", "Edits tools ready"))
    c.js(f'tl.set("#{p}-ach",{{opacity:0}},0);')
    c.js(f'popIn("#{p}-ach",{t_conn:.3f},0.5);')
    c.pill(f"{p}-done", "Ho gaya!", 0, 1140, c.trig("B08", "Ho"), "ok", center_row=True)


# ---------------------------------------------------------------- S09 Prompt (W1 Claude chat + B-roll)
def s09(c):
    p = c.p
    # Claude chat
    chat_body = claude_chat(p + "c", 880, 480)
    cw = win(f"{p}-cw", 26, 46, 880, 480, "Claude", chat_body, "#282624")
    c.laptop(f'<div class="wall"></div>{menubar("Claude")}{cw}{dock(p, running=("finder", "edits", "claude", "terminal"))}')
    c.cursor(400, 300, hidden=True)
    t0 = c.s0
    # Type the prompt
    prompt_text = "Edits mein in clips se vertical video banao, subtitles ke saath, aur upbeat music ke saath"
    c.js(f'typeText("#{p}c-input",{json.dumps(prompt_text)},{t0 + 0.5:.3f},28);')
    # "Maza" chip
    t_maza = c.trig("B09", "maza")
    c.chip(f"{p}-mz", "Ab asli maza!", "spark", 0, 826, t_maza, center_row=True)
    # B-roll overlay of IMG_5908 (code on laptop) fades in mid-beat
    t_mid = t0 + c.dur * 0.6
    c.add(video_bg(p, "broll9", "assets/footage/phone/IMG_5908.mp4", fit="cover",
                   extra_style="opacity:0;z-index:35"))
    c.add(f'<div class="abs" id="{p}-broll9ov" style="left:0;top:0;width:1080px;height:1920px;'
          f'background:linear-gradient(rgba(14,20,34,.4),rgba(14,20,34,.7));opacity:0;z-index:36"></div>')
    c.js(f'tl.fromTo("#{p}-broll9",{{opacity:0}},{{opacity:0.5,duration:0.4}},L({t_mid:.3f}));')
    c.js(f'tl.fromTo("#{p}-broll9ov",{{opacity:0}},{{opacity:1,duration:0.4}},L({t_mid:.3f}));')


# ---------------------------------------------------------------- S10 Result (W1 filled timeline + W4 celebration)
def s10(c):
    p = c.p
    ed = win(f"{p}-wE", 8, 30, 916, 544, "Edits", edits_editor(f"{p}e", 916, 516), "#161a23")
    c.laptop(f'<div class="wall"></div>{menubar("Edits")}{ed}')
    c.cursor(520, 300, hidden=True)
    t0 = c.s0
    # Timeline already filled
    c.js(edits_filled_js(f"{p}e"))
    # Playhead sweep
    c.js(f'tl.fromTo("#{p}e-ph",{{x:0}},{{x:600,duration:{c.dur:.2f},ease:"none"}},0);')
    # "REEL READY" achievement
    t_aa = c.trig("B10", "aa")
    c.add(achievement_card(p, "rdy", "REEL READY", "Timeline pe sab aa gaya", y=820))
    c.js(f'tl.set("#{p}-rdy",{{opacity:0}},0);')
    c.js(f'popIn("#{p}-rdy",{t_aa:.3f},0.5);')
    c.add(confetti_html(p, "conf10"))
    c.js(confetti_js(p, "conf10", t_aa))
    # Tweak + post chips
    t_tw = c.trig("B10", "tweak")
    t_po = c.trig("B10", "post")
    c.chip(f"{p}-tw", "Tweak", "edit", 180, 1060, t_tw)
    c.chip(f"{p}-po", "Post", "send", 580, 1060, t_po)


# ---------------------------------------------------------------- S11 Three fixes (W7 slam + fix cards)
def s11(c):
    p = c.p
    c.auto_cam = False
    # Background
    c.add(f'<div class="abs" style="left:0;top:0;width:1080px;height:1920px;'
          f'background:radial-gradient(circle at 50% 30%,#1e2a4a 0%,#0E1422 70%)"></div>')
    # "ATAK GAYE?" slam
    c.add(kinetic_slam(p, "slamfix", "ATAK GAYE?", accent_word="ATAK", y=300, fs=160))
    # Fix cards
    c.add(fix_card(p, 1, "Tools nahi dikh rahe?",
                   "Claude Desktop ko poora band karo, dobara kholo", 500))
    c.add(fix_card(p, 2, "Chat mein paste kar di?",
                   "Terminal mein chalao, Claude ki chat mein nahi", 760))
    c.add(fix_card(p, 3, "Home screen pe hai?",
                   "Ek project kholo, tab editing tools aate hain", 1020))
    # Animation
    t0 = c.s0
    c.js(f'tl.set("#{p}-slamfix",{{opacity:0}},0);')
    c.js(f'tl.fromTo("#{p}-slamfix",{{opacity:0,scale:2,rotation:5}},{{opacity:1,scale:1,rotation:0,duration:10*F,ease:"back.out(2.5)"}},L({t0 + 0.2:.3f}));')
    # Fade slam, bring fix cards
    t_fix = c.trig("B11", "Teen") if c.trig("B11", "Teen") > t0 else t0 + 2.0
    c.js(f'tl.to("#{p}-slamfix",{{opacity:0,y:-60,duration:6*F}},L({t_fix - 0.1:.3f}));')
    # Fix 1
    t_ek = c.trig("B11", "Ek")
    c.js(f'tl.set("#{p}-fix1",{{opacity:0}},0);')
    c.js(f'enter("#{p}-fix1",{t_ek:.3f});')
    # Fix 2
    try:
        t_do = c.trig("B11", "Do")
    except KeyError:
        t_do = t_ek + 4.0
    c.js(f'tl.set("#{p}-fix2",{{opacity:0}},0);')
    c.js(f'enter("#{p}-fix2",{t_do:.3f});')
    # Fix 3
    try:
        t_teen = c.w("B11", "Teen", 2)
    except KeyError:
        t_teen = t_do + 4.0
    c.js(f'tl.set("#{p}-fix3",{{opacity:0}},0);')
    c.js(f'enter("#{p}-fix3",{t_teen:.3f});')


# ---------------------------------------------------------------- S12 CTA (W5 phone + W7 slam)
def s12(c, total):
    p = c.p
    c.auto_cam = False
    # Background
    c.add(f'<div class="abs" style="left:0;top:0;width:1080px;height:1920px;'
          f'background:radial-gradient(circle at 50% 50%,#1a2744 0%,#0E1422 70%)"></div>')
    # Phone mockup frame
    c.add(f'<div class="abs" id="{p}-phone" style="left:290px;top:340px;width:500px;height:890px;border-radius:52px;'
          f'background:#0a0d14;box-shadow:0 8px 40px rgba(0,0,0,.6);border:3px solid rgba(255,255,255,.12);overflow:hidden">'
          f'<div style="position:absolute;left:150px;top:0;width:200px;height:28px;border-radius:0 0 16px 16px;background:#0a0d14"></div>'
          f'<div id="{p}-phcontent" style="position:absolute;inset:4px;border-radius:48px;overflow:hidden;background:#111">'
          f'<div id="{p}-cmtarea" style="position:absolute;bottom:0;left:0;right:0;height:100px;background:rgba(20,24,36,.9);'
          f'display:flex;align-items:center;padding:0 20px;gap:12px">'
          f'<div id="{p}-cmtbox" style="flex:1;height:44px;border-radius:22px;border:1px solid rgba(255,255,255,.2);'
          f'display:flex;align-items:center;padding:0 18px;font:500 20px Inter, sans-serif;color:#fff">'
          f'<span id="{p}-cmttxt"></span><span class="caret" style="width:2px;height:22px"></span></div>'
          f'<div style="width:40px;height:40px;border-radius:20px;background:#FF9F1C;display:flex;align-items:center;justify-content:center">'
          f'{icon("send", 20, "#0E1422", 2.4)}</div></div></div></div>')
    # "EDIT" kinetic slam
    c.add(kinetic_slam(p, "slamedit", "EDIT", y=1300, fs=240))
    # Claude reveal text
    c.add(f'<div class="abs" id="{p}-reveal" style="left:60px;right:60px;top:1400px;text-align:center;opacity:0">'
          f'<div style="font:800 52px/1.2 Poppins, sans-serif;color:#fff">'
          f'Yeh reel bhi <span style="color:#FF9F1C">Claude</span> ne banayi hai</div></div>')
    # Animation
    t0 = c.s0
    # Type "EDIT" in comment box
    t_cmt = c.trig("B12", "Comment")
    c.js(f'typeText("#{p}-cmttxt","EDIT",{t_cmt:.3f},8);')
    # "EDIT" slam
    t_edit = c.trig("B12", "EDIT")
    c.js(f'tl.set("#{p}-slamedit",{{opacity:0}},0);')
    c.js(f'tl.fromTo("#{p}-slamedit",{{opacity:0,scale:3,rotation:-12}},{{opacity:1,scale:1,rotation:0,duration:8*F,ease:"back.out(3)"}},L({t_edit:.3f}));')
    c.js(f'tl.to("#{p}-slamedit",{{opacity:0,duration:8*F}},L({t_edit + 0.8:.3f}));')
    # Claude reveal
    t_rev = c.trig("B12", "Claude", 2) if len([w for w in c.ctx.words if w["word"] == "Claude" and w["beat"] == "B12"]) > 1 else c.trig("B12", "banayi") - 0.5
    c.js(f'tl.fromTo("#{p}-reveal",{{opacity:0,y:30}},{{opacity:1,y:0,duration:12*F,ease:"power3.out"}},L({t_rev:.3f}));')
    # Loop: fade everything for seamless return to frame 0
    c.js(f'tl.to("#{p}-phone",{{opacity:0,duration:0.3}},L({total - 0.65:.3f}));')
    c.js(f'tl.to("#{p}-reveal",{{opacity:0,duration:0.3}},L({total - 0.65:.3f}));')
