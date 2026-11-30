# Footage-first scene builder for the Edits reel.
# Every beat is a real clip framed on a blurred backdrop, with light motion graphics on top.
# No fake app mockups. No logos. Captions live in a separate overlay composition.
import re as _re

F = 1 / 30


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fix_sets(js):
    """Zero-time sets become immediate gsap.set (so first frame is correct even while paused)."""
    return _re.sub(r'tl\.set\((\"[^\"]*\"),(\{[^{}]*\}),0\)', r'gsap.set(\1,\2)', js)


FONTS = r"""
@font-face{font-family:Poppins;font-weight:400;src:url(assets/fonts/Poppins-400.ttf)}
@font-face{font-family:Poppins;font-weight:500;src:url(assets/fonts/Poppins-500.ttf)}
@font-face{font-family:Poppins;font-weight:600;src:url(assets/fonts/Poppins-600.ttf)}
@font-face{font-family:Poppins;font-weight:700;src:url(assets/fonts/Poppins-700.ttf)}
@font-face{font-family:Poppins;font-weight:800;src:url(assets/fonts/Poppins-800.ttf)}
"""

# Palette: Claude-style warm orange blended into Edits-style pink
ORANGE = "#FF8A3D"
PINK = "#F2489E"
GRAD = "linear-gradient(90deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%)"
GRAD_D = "linear-gradient(135deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%)"
ACCENT = ORANGE
GROUND = "#0B0F18"
GREEN = "#2FD27A"
RED = "#FF4D6D"

SCENE_CSS = FONTS + r"""
#root{position:absolute;inset:0;overflow:hidden;font-family:Poppins,sans-serif;color:#fff;background:#0B0F18}
.abs{position:absolute}
.bg{position:absolute;left:-40px;top:-40px;width:1160px;height:2000px;background-size:cover;background-position:center;transform-origin:50% 50%}
.scrim{position:absolute;inset:0;background:radial-gradient(130% 90% at 50% 38%,rgba(10,14,24,.12) 0%,rgba(10,14,24,.55) 62%,rgba(8,11,18,.86) 100%)}
.vign{position:absolute;inset:0;box-shadow:inset 0 0 300px rgba(0,0,0,.6)}
.card{position:absolute;overflow:hidden;border-radius:30px;background:#05070c;
  box-shadow:0 30px 80px rgba(0,0,0,.6),0 6px 20px rgba(0,0,0,.5),inset 0 0 0 2px rgba(255,255,255,.10)}
#root video.clip{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.gloss{position:absolute;inset:0;border-radius:30px;pointer-events:none;
  background:linear-gradient(145deg,rgba(255,255,255,.14),rgba(255,255,255,0) 32%)}
/* top kicker chip */
.kick{position:absolute;left:60px;top:150px;display:inline-flex;align-items:center;gap:16px;height:74px;padding:0 32px 0 14px;
  border-radius:40px;border:2.5px solid transparent;
  background:linear-gradient(rgba(12,16,28,.84),rgba(12,16,28,.84)) padding-box,
             linear-gradient(90deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%) border-box;
  box-shadow:0 10px 34px rgba(242,72,158,.28),0 4px 14px rgba(0,0,0,.45);
  font:700 36px/1 Poppins,sans-serif;color:#fff;white-space:nowrap}
.kick:not(:has(.n)){padding-left:32px}
.kick .n{display:flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:24px;
  background:linear-gradient(135deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%);color:#fff;font:800 28px/1 Poppins,sans-serif;
  box-shadow:0 4px 14px rgba(255,94,126,.45)}
.ac{background:linear-gradient(90deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
/* big title / cta */
.big{position:absolute;left:60px;width:960px;text-align:center;font:800 96px/1.02 Poppins,sans-serif;letter-spacing:-1.5px;
  filter:drop-shadow(0 10px 28px rgba(0,0,0,.62))}
.sub{position:absolute;left:60px;width:960px;text-align:center;font:600 40px/1.2 Poppins,sans-serif;color:#cfd6e4}
/* status pill */
.spill{position:absolute;display:inline-flex;align-items:center;gap:14px;height:66px;padding:0 30px;border-radius:36px;
  font:700 37px/1 Poppins,sans-serif;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.4)}
.spill.ok{background:#2FD27A;color:#06260f}
.spill.warn{background:linear-gradient(90deg,#FF5E7E,#F2489E);color:#fff}
.spill.warn svg path{stroke:#fff}
.spill.acc{background:linear-gradient(90deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%);color:#fff;box-shadow:0 10px 30px rgba(242,72,158,.35)}
.spill.acc svg path{stroke:#fff}
.spill svg{width:34px;height:34px}
/* step dots row */
.dots{position:absolute;left:60px;width:960px;display:flex;justify-content:center;gap:22px}
.dot{width:26px;height:26px;border-radius:14px;background:rgba(255,255,255,.28)}
.dot.on{background:linear-gradient(135deg,#FF8A3D,#F2489E);box-shadow:0 0 14px rgba(255,94,126,.55)}
/* label under card */
.cardlab{position:absolute;left:60px;width:960px;text-align:center;font:600 34px/1.25 Poppins,sans-serif;color:#eaf0fb;
  text-shadow:0 4px 16px rgba(0,0,0,.7)}
.ring{position:absolute;border:4px solid #FF9F1C;border-radius:22px;box-shadow:0 0 0 6px rgba(255,159,28,.18)}
/* fix console window */
.fxwin{position:absolute;left:70px;width:940px;border-radius:30px;overflow:hidden;
  background:rgba(10,13,22,.80);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  border:2px solid transparent;background-clip:padding-box;
  box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 0 2px rgba(255,255,255,.06),0 8px 30px rgba(242,72,158,.18)}
.fxwin .bar{display:flex;align-items:center;gap:14px;height:72px;padding:0 26px;
  background:linear-gradient(90deg,rgba(255,138,61,.22),rgba(242,72,158,.22));
  border-bottom:1px solid rgba(255,255,255,.12)}
.fxwin .bar .dot{width:15px;height:15px;border-radius:8px}
.fxwin .bar .warn{width:40px;height:40px;display:flex;align-items:center;justify-content:center}
.fxwin .bar .ttl{font:700 38px/1 Poppins,sans-serif;color:#fff;letter-spacing:-.3px}
.fxbody{padding:14px 26px 24px}
.fxrow{display:flex;align-items:flex-start;gap:20px;padding:16px 4px;border-bottom:1px solid rgba(255,255,255,.08)}
.fxrow:last-child{border-bottom:none}
.fxnum{flex:none;width:52px;height:52px;border-radius:26px;display:flex;align-items:center;justify-content:center;
  background:linear-gradient(135deg,#FF8A3D,#F2489E);color:#fff;font:800 30px/1 Poppins,sans-serif;
  box-shadow:0 6px 16px rgba(242,72,158,.4)}
.fxtext{flex:1}
.fxproblem{font:600 40px/1.15 Poppins,sans-serif;color:#eef2fb}
.fxfix{display:flex;align-items:center;gap:10px;margin-top:6px;font:800 44px/1.12 Poppins,sans-serif;
  background:linear-gradient(90deg,#FF8A3D 0%,#FF5E7E 52%,#F2489E 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.fxarrow{color:#FF8A3D;-webkit-text-fill-color:#FF8A3D}
"""


def _check_icon():
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="#06260f" stroke-width="3.2" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7"/></svg>')


def _spark_icon(color="#0B0F18"):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.6 2.6M15.4 15.4L18 18M6 18l2.6-2.6M15.4 8.6L18 6"/></svg>')


def card_box(native_w, native_h, frame):
    """Return (x, y, w, h) for the clip card given its native pixels and frame type."""
    if frame == "full":
        return 0, 0, 1080, 1920
    w = 1004  # landscape screen recordings as a centred card
    h = round(w * native_h / native_w)
    maxh = 1120
    if h > maxh:
        h = maxh
        w = round(h * native_w / native_h)
    cy = 806
    x = round((1080 - w) / 2)
    y = max(150, round(cy - h / 2))
    return x, y, w, h


class Scene:
    def __init__(self, sid, s0, dur, ctx):
        self.id = sid
        self.s0 = round(s0, 4)
        self.dur = round(dur, 4)
        self.ctx = ctx
        self.m = []          # markup
        self.j = []          # timeline js (uses L(t) local)
        self.n = 0

    # ---- helpers to resolve voice word times (global) to local ----
    def L(self, t):
        return max(0.0, round(t - self.s0, 4))

    def add(self, s):
        self.m.append(s)

    def js(self, s):
        self.j.append(s)

    def uid(self, base):
        self.n += 1
        return f"{self.id}-{base}{self.n}"

    # ---- backdrop ----
    def backdrop(self, poster):
        self.add(f'<div class="bg" id="{self.id}-bg" style="background-image:url(assets/img/posters/{poster}.jpg)"></div>')
        self.add('<div class="scrim"></div>')
        # slow drift on the backdrop
        self.js(f'tl.fromTo("#{self.id}-bg",{{scale:1.06,x:0}},{{scale:1.12,x:-18,duration:{self.dur:.3f},ease:"sine.inOut"}},0);')

    # ---- clip card(s) ----
    def clip(self, src, native_w, native_h, frame="full", start=0.0, length=None, push="in", label=None):
        if length is None:
            length = round(self.dur - start, 4)
        x, y, w, h = card_box(native_w, native_h, frame)
        cid = self.uid("v")
        wrap = self.uid("card")
        dd = f' data-duration="{length:.3f}"'
        vid = (f'<video id="{cid}" class="clip" muted playsinline preload="auto" data-start="{start:.3f}"{dd}>'
               f'<source src="{src}" type="video/mp4"></video>')
        if frame == "full":
            self.add(f'<div class="abs" id="{wrap}" style="left:0;top:0;width:1080px;height:1920px;overflow:hidden">{vid}</div>')
        else:
            self.add(f'<div class="card" id="{wrap}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{vid}<div class="gloss"></div></div>')
        # fade in / out of this card
        self.js(f'tl.set("#{wrap}",{{opacity:0}},0);')
        sc_in = 1.0 if frame == "full" else 0.965
        self.js(f'tl.fromTo("#{wrap}",{{opacity:0,scale:{sc_in}}},{{opacity:1,scale:1,duration:0.28,ease:"power2.out"}},{start:.3f});')
        if round(start + length, 3) < round(self.dur - 0.03, 3):
            self.js(f'tl.to("#{wrap}",{{opacity:0,duration:0.22,ease:"power2.in"}},{start + length - 0.1:.3f});')
        # camera push
        s0, s1 = (1.0, 1.06) if push == "in" else (1.06, 1.0)
        self.js(f'tl.fromTo("#{cid}",{{scale:{s0}}},{{scale:{s1},duration:{length:.3f},ease:"none",transformOrigin:"50% 50%"}},{start:.3f});')
        if label:
            ly = y + h + 26
            if ly > 1540:
                ly = y - 70
            lid = self.uid("lab")
            self.add(f'<div class="cardlab" id="{lid}" style="top:{ly}px">{esc(label)}</div>')
            self.js(f'tl.set("#{lid}",{{opacity:0}},0);')
            self.js(f'tl.fromTo("#{lid}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.3,ease:"power2.out"}},{start + 0.25:.3f});')
            if round(start + length, 3) < round(self.dur - 0.03, 3):
                self.js(f'tl.to("#{lid}",{{opacity:0,duration:0.2}},{start + length - 0.1:.3f});')
        return wrap, (x, y, w, h)

    # ---- overlays ----
    def kicker(self, text, num=None, t=0.3, out=None):
        kid = self.uid("kick")
        n_html = f'<span class="n">{num}</span>' if num else ""
        self.add(f'<div class="kick" id="{kid}">{n_html}<span>{text}</span></div>')
        self.js(f'tl.set("#{kid}",{{opacity:0}},0);')
        self.js(f'tl.fromTo("#{kid}",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:0.34,ease:"back.out(1.5)"}},{self.L(t):.3f});')
        if out is not None:
            self.js(f'tl.to("#{kid}",{{opacity:0,x:-30,duration:0.2,ease:"power2.in"}},{self.L(out):.3f});')

    def big(self, html, y=660, t=0.3, size=96, out=None, pop=True, scrim=False):
        bid = self.uid("big")
        if scrim:
            sy = max(0, y - 70)
            self.add(f'<div class="abs" id="{bid}bg" style="left:0;top:{sy}px;width:1080px;height:{size + 180}px;'
                     f'background:radial-gradient(60% 100% at 50% 50%,rgba(6,9,16,.82),rgba(6,9,16,0))"></div>')
            self.js(f'tl.set("#{bid}bg",{{opacity:0}},0);')
            self.js(f'tl.fromTo("#{bid}bg",{{opacity:0}},{{opacity:1,duration:0.3}},{self.L(t) - 0.05 if self.L(t) > 0.05 else 0:.3f});')
        self.add(f'<div class="big" id="{bid}" style="top:{y}px;font-size:{size}px">{html}</div>')
        self.js(f'tl.set("#{bid}",{{opacity:0}},0);')
        if pop:
            self.js(f'tl.fromTo("#{bid}",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.42,ease:"back.out(2.2)"}},{self.L(t):.3f});')
        else:
            self.js(f'tl.fromTo("#{bid}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{self.L(t):.3f});')
        if out is not None:
            self.js(f'tl.to("#{bid}",{{opacity:0,duration:0.22,ease:"power2.in"}},{self.L(out):.3f});')
        return bid

    def sub(self, html, y=790, t=0.5, out=None):
        sid = self.uid("sub")
        self.add(f'<div class="sub" id="{sid}" style="top:{y}px">{html}</div>')
        self.js(f'tl.set("#{sid}",{{opacity:0}},0);')
        self.js(f'tl.fromTo("#{sid}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.34,ease:"power2.out"}},{self.L(t):.3f});')
        if out is not None:
            self.js(f'tl.to("#{sid}",{{opacity:0,duration:0.2}},{self.L(out):.3f});')
        return sid

    def pill(self, text, x, y, t, kind="ok", icon="check", out=None):
        pid = self.uid("pill")
        ic = _check_icon() if icon == "check" else _spark_icon()
        self.add(f'<div class="spill {kind}" id="{pid}" style="left:{x}px;top:{y}px">{ic}<span>{esc(text)}</span></div>')
        self.js(f'tl.set("#{pid}",{{opacity:0}},0);')
        self.js(f'tl.fromTo("#{pid}",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2.6)"}},{self.L(t):.3f});')
        if out is not None:
            self.js(f'tl.to("#{pid}",{{opacity:0,scale:0.8,duration:0.2}},{self.L(out):.3f});')
        return pid

    def dots(self, n, lit, y, t):
        did = self.uid("dots")
        cells = "".join(f'<div class="dot{" on" if i < lit else ""}"></div>' for i in range(n))
        self.add(f'<div class="dots" id="{did}" style="top:{y}px">{cells}</div>')
        self.js(f'tl.set("#{did}",{{opacity:0}},0);')
        self.js(f'tl.fromTo("#{did}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.3,ease:"power2.out"}},{self.L(t):.3f});')
        return did

    def fix_console(self, title, rows, t_head, y=250):
        """A frosted console window that writes each error -> fix in sync.
        rows = [(problem, fix, t_problem, t_fix), ...]"""
        wid = self.uid("fxwin")
        warn = ('<svg viewBox="0 0 24 24" fill="none" stroke="#FF8A3D" stroke-width="2.4" stroke-linecap="round" '
                'stroke-linejoin="round"><path d="M12 3.3l9.3 16.1H2.7z"/><path d="M12 9.5v4.4"/><circle cx="12" cy="17" r=".6" fill="#FF8A3D"/></svg>')
        row_html = []
        for i, (prob, fix, tp, tf) in enumerate(rows, 1):
            rid = f"{wid}-r{i}"
            row_html.append(
                f'<div class="fxrow" id="{rid}">'
                f'<div class="fxnum">{i}</div>'
                f'<div class="fxtext">'
                f'<div class="fxproblem" id="{rid}-p">{esc(prob)}</div>'
                f'<div class="fxfix" id="{rid}-f"><span class="fxarrow">&rarr;</span> <span>{esc(fix)}</span></div>'
                f'</div></div>')
        self.add(
            f'<div class="fxwin" id="{wid}" style="top:{y}px">'
            f'<div class="bar"><span class="warn">{warn}</span><span class="ttl">{esc(title)}</span></div>'
            f'<div class="fxbody">{"".join(row_html)}</div></div>')
        # window slides in
        self.js(f'tl.set("#{wid}",{{opacity:0}},0);')
        self.js(f'tl.fromTo("#{wid}",{{opacity:0,y:28,scale:0.96}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(1.4)"}},{self.L(t_head):.3f});')
        # each row hidden until its problem time, then problem then fix write in
        for i, (prob, fix, tp, tf) in enumerate(rows, 1):
            rid = f"{wid}-r{i}"
            self.js(f'tl.set("#{rid}",{{opacity:0.18}},0);')
            self.js(f'tl.set("#{rid}-p",{{opacity:0}},0); tl.set("#{rid}-f",{{opacity:0}},0);')
            self.js(f'tl.to("#{rid}",{{opacity:1,duration:0.2}},{self.L(tp) - 0.05 if self.L(tp) > 0.05 else 0:.3f});')
            self.js(f'tl.fromTo("#{rid}-p",{{opacity:0,x:-12}},{{opacity:1,x:0,duration:0.26,ease:"power2.out"}},{self.L(tp):.3f});')
            self.js(f'tl.fromTo("#{rid}-f",{{opacity:0,x:-12}},{{opacity:1,x:0,duration:0.3,ease:"power2.out"}},{self.L(tf):.3f});')
        return wid

    # ---- assemble ----
    def html(self):
        body = "\n".join(self.m)
        timeline = fix_sets("\n".join(self.j))
        return ("<template>\n<style>" + SCENE_CSS + "</style>\n"
                f'<div id="root" data-composition-id="{self.id}" data-width="1080" data-height="1920">\n'
                f'<div class="vign"></div>\n{body}\n</div>\n'
                "<script>\n(function(){\n"
                f"const S0={self.s0:.4f};\nconst L=t=>Math.max(0,+(t-S0).toFixed(4));\n"
                "const tl=gsap.timeline({paused:true});\n"
                f"{timeline}\n"
                f'window.__timelines["{self.id}"]=tl;\n}})();\n</script>\n</template>\n')
