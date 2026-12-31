"""Renders every image of the profile README into assets/. No dependencies.

python scripts/render.py          everything
python scripts/render.py daily    only what depends on contributions (needs GITHUB_TOKEN)
"""
import base64, datetime as dt, json, math, os, sys, textwrap, urllib.request
from html import escape
from pathlib import Path
import models as M
from vox import Vox, mix, num

ROOT = Path(__file__).resolve().parent; OUT = ROOT.parent / "assets"; USER = "PiyushPapaya"; W, MW, PW = 846, 400, 340    # files ending in -m are the phone and small tablet versions
TH = {"dark": dict(bg="#0d1117", ink="#f0f3f6", mut="#9aa4af", slate="#1a212c", pal=["#7a6bff", "#3aa0ff", "#2fdcc6", "#ffd58a", "#ff86b8", "#7a6bff"]),
      "light": dict(bg="#ffffff", ink="#14171a", mut="#59636e", slate="#dbe1e8", pal=["#5a48e0", "#1f7fe0", "#0fa896", "#e0982a", "#d94f8c", "#5a48e0"])}
FONT = "".join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{base64.b64encode((ROOT / 'fonts' / f'host-{w}.woff2').read_bytes()).decode()})}}" for n, w in (("D", 300), ("T", 420)))

def contributions():
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % USER
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(), {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    return json.load(urllib.request.urlopen(r, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def text(x, y, s, size, fill, big=False, anchor="start"):
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'; t = f' letter-spacing="{-size * .025:.1f}"' if big else ""
    return f'<text x="{num(x)}" y="{num(y)}" font-family="{"D" if big else "T"},sans-serif" font-size="{size}" fill="{fill}"{a}{t}>{escape(s)}</text>'
def para(x, y, lines, size, fill, anchor="start"):
    return "".join(text(x, y + i * size * 1.45, l, size, fill, anchor=anchor) for i, l in enumerate(lines))

class Theme:
    def __init__(s, name):
        s.name, s.dark = name, name == "dark"; s.__dict__.update(TH[name])
    def ir(s, t):
        t = t % 1 * 5; i = min(4, int(t)); return mix(s.pal[i], s.pal[i + 1], round(t - i, 2))
    def save(s, name, w, h, body, alt, css=""):
        (OUT / f"{name}-{s.name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(alt)}"><style>{FONT if "<text" in body else ""}{css}'
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.mo{{display:none}}}}</style>{body}</svg>', encoding="utf-8", newline="\n")
    def skin(s, ph, sx=.012, sy=.011, sz=.012):
        d, ir, sl = s.dark, s.ir, s.slate
        flat = {"dark": "#11161f" if d else "#2a323d", "coal": "#15181d", "rim": "#aeb8c4", "glow": "#ffffff" if d else "#fffbe8", "hot": "#ff5f6d", "red": "#d5202c", "paper": "#e9edf2" if d else "#cbd4de",
                "gold": "#ffc95c" if d else "#f0ab2e", "gold2": "#ffe09a" if d else "#f7c766", "green": "#3ddc97" if d else "#17a86b", "wood": "#b98254", "board": "#1d4a42", "skin": "#e0a67e", "smoke": "#c3ccd8" if d else "#b4bfcc",
                "night": "#39445a" if d else "#2a323d", "ivory": "#fff6e4" if d else "#fbeed3", "ember": "#8a4a4e", "d0": ir(.24), "d1": ir(.4), "d2": ir(.93)}
        def f(k, x, y, z):
            if k == "brick": return "#c96f4a" if (x + z) % 3 else "#9c4d34"
            if k in flat: return flat[k]
            t = ph + x * sx + y * sy + z * sz
            if k == "land": return mix(sl, ir(t), min(.8, .17 + .055 * (z + 1)))
            if k == "body": return mix(ir(t), "#ffffff", .06)
            if k == "body2": return mix(ir(t + .06), "#ffffff", .14)
            if k == "leaf": return mix(ir(.36 + z * .006 + x * .0006), "#0e3b3a", .12 + .16 * (z % 3 == 0))
            if k == "rock": return mix(ir(t), "#3a3440", .52 - .02 * z)
            if k == "plate": return mix(sl, ir(t), .1 + .05 * ((x + y) % 2))
            if k == "panel": return mix("#242d3a" if d else "#aab6c4", ir(t), .16)
            if k == "glass": return mix("#0e1420", ir(t + .25), .3)
            if k == "plinth": return mix(sl, ir(t), round(.16 + .02 * min(16, max(0, z)), 2))
            return mix(sl, ir(t), {"ring": .72, "ghost": .4, "way": .8, "edge": .62}[k])
        return f

    # ---------- parts that never change ----------
    def static(s):
        ink, mut, ir = s.ink, s.mut, s.ir
        for i, (l, w) in enumerate((("Website", 88), ("LinkedIn", 88), ("Instagram", 98), ("Email", 66))):
            s.save("link-" + l.lower(), w, 34, text(0, 22, l, 16, ink) + f'<path d="M0 31H{w-14}" stroke="{ir((.1,.3,.75,.55)[i])}" stroke-width="2"/>', l)
            s.save(f"link-{l.lower()}-m", 85, 36, text(0, 22, l, 15.5, ink) + f'<path d="M0 32H76" stroke="{ir((.1,.3,.75,.55)[i])}" stroke-width="2"/>', l)
        A = ["A glove with six motion sensors that", "streams a live 3D hand over Bluetooth."]; B = ["Working: sensing and the 3D view.", "Next: recognising fingerspelling on", "the glove's own chip."]; alt = "Cheirograph: " + " ".join(A + B)
        h = M.hand(); sk = s.skin(.06, .009, .009, .016)
        s.save("cheirograph", W, 284, h.svg(600, 133, 4, sk, 1.1) + text(1, 36, "Cheirograph", 36, ink, True) + para(2, 68, A, 16, ink) + para(2, 206, B, 14.5, mut), alt)
        s.save("cheirograph-m", MW, 420, h.svg(200, 226, 3.4, sk, 1.1) + text(1, 36, "Cheirograph", 38, ink, True) + para(2, 68, A, 17, ink) + para(2, 364, B, 16, mut), alt)
        for k, name, m, u, d, ph in (("onenote", "OneNote MCP", M.notebook(), 2.2, ["Lets Claude read my handwritten notes", "and write back in real ink."], .85),
                                  ("ackbit", "Ackbit", M.chip(), 2.15, ["Turns a sensor datasheet into a", "register map and a C driver."], .12),
                                  ("respec", "ReSpec", M.car(), 1.95, ["Ranks 3,610 customer comments for", "the BMW 5 Series. 24 h team hackathon."], .02),
                                  ("quantum", "Quantum Gates", M.bloch(), 2.25, ["Grover's search, step by step, and a", "simulator for your own circuits."], .55),
                                  ("usage", "Claude Usage Display", M.display(), 2.7, ["A desk gadget for my token usage", "and the time until the limit resets."], .3),
                                  ("oled", "OLED Display Studio", M.oled(), 2.3, ["Draw animations in the browser and", "send them to an Arduino display."], .4),
                                  ("iris", "Iris", M.iris(), 2.05, ["Checks that you stay on task. Hands,", "eyes and lips control Windows."], .42),
                                  ("vizor", "Vizor", M.charts(), 2.2, ["Drop in a CSV and get a chart.", "No account needed."], .2),
                                  ("workbench", "The Workbench", M.desk(), 2.35, ["My portfolio: an electronics desk", "in 3D that you can walk up to."], .7)):
            s.save(k, 280, 282, m.svg(138, 97, u, s.skin(ph, .011, .01, .011)) + text(1, 216, name, 22, ink, True) + para(1, 239, d, 13.5, mut), name + ": " + " ".join(d))
            s.card(k, m, u * .74, s.skin(ph, .011, .01, .011), name, " ".join(d))
        s.title("projects", "Projects"); s.title("outside", "Outside engineering")
        s.title("models", "Models I trained", ["Each scene shows what the model learned from. Oldest first.", "In 2026 I went back and checked all nine results."], ["Each scene shows what the model", "learned from. Oldest first. In 2026 I", "went back and checked all nine results."])
        s.title("background", "Background", ["Prizes in physics, maths and chemistry,", "and olympiads in all three. CS50x."])
        s.scenes(5, 168, 264, 124, 15.5, "", .42); s.scenes(2, 160, 240, 118, 15, "-m", .17)
        self_ = ["A multiply-accumulate unit, the basic cell of AI chips,", "for Tiny Tapeout. Still on the drawing board."]
        def mac(cx, cy, u):
            o = ""
            for d in range(7):
                for i in range(max(0, d - 3), min(4, d + 1)):
                    j = d - i; X = cx + (i - j) * u * 1.62; Y = cy + (i + j) * u * .81
                    o += f'<path class="b{d}" d="M{num(X)} {num(Y-u/2)}l{u} {u/2}v9l-{u} {u/2}l-{u}-{u/2}v-9zM{num(X-u)} {num(Y)}l{u} {u/2}l{u}-{u/2}M{num(X)} {num(Y+u/2)}v9" fill="{s.bg}" stroke="{ir(.1+d*.1)}" stroke-width="1.1" stroke-linejoin="round" stroke-dasharray="4 2.5"/>'
            return o
        css = "@keyframes b{0%,70%,100%{stroke-width:1.1}35%{stroke-width:2.6}}" + "".join(f".b{d}{{animation:b 5s {d*.22:.2f}s infinite}}" for d in range(7)); alt = "Next: my own silicon. " + " ".join(self_)
        s.save("silicon", W, 150, mac(138, 16, 17) + text(290, 62, "Next: my own silicon", 28, ink, True) + para(291, 90, self_, 15, mut), alt, css)
        s.save("silicon-m", MW, 240, mac(200, 18, 18) + text(1, 172, "Next: my own silicon", 30, ink, True) + para(2, 200, ["A multiply-accumulate unit, the basic cell of", "AI chips. Still on the drawing board."], 16, mut), alt, css)
        s.stack(0); s.stack(1)
        for i, (k, a, b, f, u) in enumerate(M.AWARDS):
            s.save("award-" + k, 141, 206, f().svg(70.5, 120, u * .84, s.skin(.03 + i * .16, .00265 * u, -.00118 * u, .00206 * u), 1, (0, 0, 0)) + text(70.5, 164, a, 15 if len(a) < 16 else 14.5, ink, anchor="middle") + text(70.5, 182, b, 13.5, mut, anchor="middle"), f"{a}, {b}")
            a, b = ("Ferry-Porsche", "prize for STEM") if k == "porsche" else (a, b)
            s.save(f"award-{k}-m", 113, 176, f().svg(56.5, 100, u * .7, s.skin(.03 + i * .16, .00265 * u, -.00118 * u, .00206 * u), 1, (0, 0, 0)) + text(56.5, 140, a, 13.5, ink, anchor="middle") + text(56.5, 157, b, 12.5, mut, anchor="middle"), f"{a}, {b}")
        for i, (k, a, b, f, u) in enumerate(M.HOBBIES):
            s.save("hobby-" + k, 280, 226, f().svg(140, 90, u * .9, s.skin(.1 + i * .3, .011, .01, .012)) + text(140, 196, a, 20, ink, True, "middle") + text(140, 216, b, 13.5, mut, anchor="middle"), a + (", " + b if b else ""))
            s.card("hobby-" + k, f(), u * .6, s.skin(.1 + i * .3, .011, .01, .012), a, b.capitalize())

    def title(s, key, t, sub=(), phone_sub=None):
        s.save(key, 460, 52 + 24 * len(sub) + 4 * bool(sub), text(1, 34, t, 34, s.ink, True) + para(2, 61, sub, 15.5, s.mut), " ".join([t, *sub]))
        sub = phone_sub or sub; s.save(key + "-m", PW, 44 + 22 * len(sub), text(1, 30, t, 31, s.ink, True) + para(2, 55, sub, 15, s.mut), " ".join([t, *sub]))
    def card(s, key, m, u, skin, name, txt):
        """Phone version of a tile: model on the left, text on the right."""
        L = textwrap.wrap(txt, 26); y = 74 - 10 * len(L)
        s.save(key + "-m", PW, 148, m.svg(74, 72, u, skin) + text(162, y + 6, name, 19 if len(name) < 19 else 18, s.ink, True) + para(163, y + 28, L, 13.5, s.mut), f"{name}: {txt}" if txt else name)
    def scenes(s, n, w, h, cy, size, suffix, hue):
        """The landscape, n scenes per row, cut into one clickable image per scene."""
        for row in range(len(M.SCENES) // n):
            part = M.SCENES[row * n:row * n + n]; m = M.landscape(part, row); sk = s.skin(.02 + row * hue, .0036, -.0036, .008)
            for k, (key, a, b, _) in enumerate(part):
                x0 = k * w; s.save(f"ml-{key}{suffix}", w, h, f'<g transform="translate({-x0} 0)">{m.svg(w / 2, cy, w / 48, sk, 1, (0, 0, 0), (x0, x0 + w))}</g>' + text(w / 2, cy + w * .565, a, size, s.ink, anchor="middle") + text(w / 2, cy + w * .565 + 18, b, 13.5, s.mut, anchor="middle"), f"{a}, {b}")

    def stack(s, mob):
        S = [("Machine learning", "Python, TensorFlow, scikit-learn"), ("Software", "TypeScript, React, Three.js"), ("Firmware", "C, C++, ESP32, nRF52840"), ("Digital logic", "Verilog, just started"), ("Quantum", "gates, still learning")]
        rel = [lambda x, y: 5 + 4 * math.sin(x / 2.6) * math.cos(y / 3.1), lambda x, y: 2 + 5 * ((x // 4 + y // 5) % 2), lambda x, y: 2 + 6 * (x % 5 == 2), lambda x, y: 2 + 7 * (x % 4 < 2 and y % 4 < 2), lambda x, y: 6 + 5 * math.sin(math.hypot(x - 9.5, y - 9.5) * 1.1)]
        n = 20; u, cx, top, gap, tx = (3.3, 68, 86, 60, 147) if mob else (4.3, 88, 106, 72, 194); k = u / 9.4; o = text(1, 30, "Skills", 31, s.ink, True) if mob else text(1, 34, "Skills", 34, s.ink, True)
        for i in range(4, -1, -1):
            cy = top + i * gap
            for d in range(2 * n - 1):
                for x in range(max(0, d - n + 1), min(n, d + 1)):
                    y = d - x; H = max(1, rel[i](x, y)); h = H * k; X = cx + (x - y) * u; Y = cy + (d - n + 1) * u / 2 - h; q = u / 2; e = h + 5
                    col = mix(s.ir(i * .19 + .02 + (x + y) * .003), s.slate, round(.34 - .034 * min(10, H), 2))
                    if y == n - 1 or rel[i](x, y + 1) < H: o += f'<path fill="{mix(col, "#05070c", .28)}" d="M{num(X-u)} {num(Y)}l{num(u)} {num(q)}v{num(e)}l{num(-u)} {num(-q)}z"/>'
                    if x == n - 1 or rel[i](x + 1, y) < H: o += f'<path fill="{mix(col, "#05070c", .5)}" d="M{num(X+u)} {num(Y)}l{num(-u)} {num(q)}v{num(e)}l{num(u)} {num(-q)}z"/>'
                    o += f'<path fill="{col}" d="M{num(X)} {num(Y-q)}l{num(u)} {num(q)}l{num(-u)} {num(q)}l{num(-u)} {num(-q)}z"/>'
        for i, (a, b) in enumerate(S): y = top + i * gap; o += text(tx, y + 1, a, 19 if mob else 22, s.ink, True) + text(tx, y + (20 if mob else 23), b, 12.5 if mob else 13.5, s.mut)
        s.save("stack-m" if mob else "stack", PW if mob else 434, 412 if mob else 446, o, "Skills. " + ". ".join(f"{a}: {b}" for a, b in S))

    # ---------- parts redrawn every day ----------
    def wafer(s, cal, mob):
        days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]][-365:]
        R, dw, dh = 262, 23, 30
        while True:
            cells = [(i * dw, j * dh) for j in range(-14, 15) for i in range(-20, 21) if math.hypot(abs(i * dw) + dw / 2, abs(j * dh) + dh / 2) < R - 7]
            if len(cells) >= 365: break
            dw *= .985; dh *= .985
        cells = sorted(sorted(cells, key=lambda p: math.hypot(*p))[:365], key=lambda p: (round(p[1]), p[0])); best, end = streak(days); w, h, g = dw - 2.2, dh - 2.2, ""
        for i, ((x, y), (_, n)) in enumerate(zip(cells, days)):
            X, Y = x - w / 2, y - h / 2
            if i == 364: td = "".join(f'<rect class="q{k}" x="{num(X+o)}" y="{num(Y+o*.6)}" width="{num(w)}" height="{num(h)}" fill="{s.pal[p]}"/>' for k, o, p in ((0, -5, 2), (1, 5, 4))); break
            t = .5 + .45 * math.sin(math.atan2(y, x) * 2 + math.hypot(x, y) / 150) + x / 900; op = min(1, .5 + .13 * math.log2(1 + n)) if n else .2
            g += f'<rect class="s{i%5}" x="{num(X)}" y="{num(Y)}" width="{num(w)}" height="{num(h)}" fill="{s.ir(t)}" fill-opacity="{op:.2f}"/>'
            if n: g += f'<path d="M{num(X+3)} {num(Y+h*.62)}h{num(w-6)}M{num(X+w*.4)} {num(Y+3)}v{num(h*.5)}" stroke="{s.bg}" stroke-opacity=".35"/>'
        run = "".join(f'<rect x="{num(cells[i][0]-dw/2)}" y="{num(cells[i][1]-dh/2)}" width="{num(dw)}" height="{num(dh)}"/>' for i in range(end - best + 1, min(end + 1, 365)))
        shine = "".join(f'<rect x="{x}" y="-{R}" width="{k}" height="{2*R}" fill="url(#sh)"/>' for x, k in ((-190, 150), (20, 230)))
        body = (f'<defs><clipPath id="c"><circle r="{R}"/></clipPath><linearGradient id="sh"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".17"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                f'<linearGradient id="sc"><stop stop-color="{s.ink}" stop-opacity="0"/><stop offset="1" stop-color="{s.ink}" stop-opacity="{.3 if s.dark else .16}"/></linearGradient><linearGradient id="rim" x2="1" y2="1">' + "".join(f'<stop offset="{i/5}" stop-color="{p}"/>' for i, p in enumerate(s.pal)) + '</linearGradient></defs>'
                f'<g transform="{"translate(206 392) rotate(-13) scale(.72 .65)" if mob else "translate(640 172) rotate(-13) scale(.74 .64)"}"><circle r="{R}" fill="{"#141a24" if s.dark else "#eef1f5"}" stroke="url(#rim)" stroke-width="1.6"/><g clip-path="url(#c)">{g}'
                f'<g>{shine}<animateTransform attributeName="transform" type="rotate" values="8;52;8" dur="18s" repeatCount="indefinite"/></g><g class="mo"><rect x="-70" y="-{R}" width="70" height="{2*R}" fill="url(#sc)"/><animateTransform attributeName="transform" type="translate" values="-{R} 0;{R+70} 0;{R+70} 0" keyTimes="0;.55;1" dur="9s" repeatCount="indefinite"/></g></g>'
                f'<g class="run" fill="none" stroke="{s.ink}" stroke-width="1.5">{run}</g>{td}</g>')
        tag = ["Chip design and machine learning,", "with a soft spot for quantum."]; note = ["One die per day of the past year.", f"Outlined: my longest streak, {best} days.", "Flickering: today, not measured yet."]
        if mob: body += text(1, 66, "Piyush", 74, s.ink, True) + text(1, 134, "Nagpal", 74, s.ink, True) + para(3, 172, tag, 18.5, s.ink) + para(3, 606, note, 15, s.mut)
        else: body += text(0, 70, "Piyush", 72, s.ink, True) + text(0, 136, "Nagpal", 72, s.ink, True) + para(3, 176, tag, 17, s.ink) + para(3, 292, note, 13.5, s.mut)
        css = ("@keyframes s{50%{opacity:.72}}" + "".join(f".s{i}{{animation:s {5+i}s ease-in-out {i*.7:.1f}s infinite}}" for i in range(5))
               + "@keyframes q{0%,40%{opacity:1}50%,90%{opacity:.12}}.q0{animation:q 1.6s infinite}.q1{animation:q 1.6s -.8s infinite}@keyframes r{0%,30%{opacity:.15}50%,85%{opacity:1}}.run{animation:r 9s infinite}")
        s.save("header-m" if mob else "header", MW if mob else W, 664 if mob else 345, body, "Piyush Nagpal. " + " ".join(tag) + " A silicon wafer with one die per day, coloured by contributions.", css)

    def commits(s, cal, mob):
        wk = [w["contributionDays"] for w in cal["weeks"]]; n = len(wk); u, ox, oy, hk = (5.55, 42, 124, .54) if mob else (6.75, 50, 148, .64); q = u / 2; o = ""; act = []; last = None
        for i, w in enumerate(wk):
            for day in w:
                d = dt.date.fromisoformat(day["date"]); j = (d.weekday() + 1) % 7; k = day["contributionCount"]; h = (10 + 15 * math.log2(1 + k) if k else 3) * hk
                X = ox + (i - j) * u; Y = oy + (i + j) * q - h; col = mix(s.slate, s.ir(.02 + i / n * .95), round(min(1, .62 + .1 * math.log2(1 + k)), 2) if k else .16); g = u * .934; p = g / 2
                top = f'd="M{num(X)} {num(Y-p)}l{num(g)} {num(p)}l{num(-g)} {num(p)}l{num(-g)} {num(-p)}z"/>'
                o += f'<path fill="{mix(col, "#05070c", .26)}" d="M{num(X-g)} {num(Y)}l{num(g)} {num(p)}v{num(h)}l{num(-g)} {num(-p)}z"/><path fill="{mix(col, "#05070c", .5)}" d="M{num(X+g)} {num(Y)}l{num(-g)} {num(p)}v{num(h)}l{num(g)} {num(-p)}z"/><path fill="{col}" {top}'
                if k: o += f'<path class="w" style="animation-delay:{i*.09:.2f}s" fill="#fff" {top}'; act.append((k, d))
            d0 = dt.date.fromisoformat(w[0]["date"])
            if d0.day <= 7 and 0 < i < n - 1 and d0.month % 2 == 0: o += text(ox + (i - 7) * u - 3, oy + (i + 7) * q + 14, d0.strftime("%b"), 12.5 if mob else 13.5, s.mut, anchor="end")
        best, _ = streak([(d["date"], d["contributionCount"]) for w in wk for d in w][-365:]); top = max(act); stats = (cal["totalContributions"], "contributions"), (best, "days, longest streak"), (top[0], f"on {top[1]:%B} {top[1].day}, my best day")
        T = "A year of commits"
        if mob: stats = stats[0], (best, "days in a row"), (top[0], f"best day, {top[1]:%B} {top[1].day}")
        note = "One column per day. Taller means more contributions."
        o += text(1, 30, T, 31, s.ink, True) + text(2, 54, note, 13, s.mut) if mob else text(1, 34, T, 34, s.ink, True) + text(2, 61, note, 14.5, s.mut)
        for x, (a, b) in zip((1, 108, 208) if mob else (1, 118, 264), stats): y = 336 if mob else 410; o += text(x, y, str(a), 28 if mob else 32, s.ink, True) + text(x + 1, y + 20, b, 12 if mob else 13, s.mut)
        s.save("commits-m" if mob else "commits", PW if mob else 412, 364 if mob else 446, o, f"{T}: {stats[0][0]} contributions, longest streak {best} days", "@keyframes w{0%,8%,100%{opacity:0}3%{opacity:.75}}.w{opacity:0;animation:w 9s infinite}")

def streak(days):
    best = cur = end = 0
    for i, (_, n) in enumerate(days):
        cur = cur + 1 if n else 0
        if cur > best: best, end = cur, i
    return best, end

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); cal = contributions()
    for name in TH:
        t = Theme(name)
        for mob in (0, 1): t.wafer(cal, mob); t.commits(cal, mob)
        if sys.argv[1:] != ["daily"]: t.static()
