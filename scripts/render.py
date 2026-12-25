"""Renders every image of the profile README into assets/. No dependencies.

python scripts/render.py          everything
python scripts/render.py daily    only what depends on contributions (needs GITHUB_TOKEN)
"""
import base64, datetime as dt, json, math, os, sys, urllib.request
from html import escape
from pathlib import Path
import models as M
from vox import Vox, mix, num

ROOT = Path(__file__).resolve().parent; OUT = ROOT.parent / "assets"; USER = "PiyushPapaya"; W, MW = 846, 400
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
        A = ["A glove with six motion sensors that", "streams a live 3D hand over Bluetooth."]; B = ["Working: sensing and the 3D view.", "Next: recognising fingerspelling on", "the glove's own chip."]; alt = "Cheirograph: " + " ".join(A + B)
        h = M.hand(); sk = s.skin(.06, .009, .009, .016)
        s.save("cheirograph", W, 390, h.svg(562, 205, 4.9, sk, 1.1) + text(1, 42, "Cheirograph", 44, ink, True) + para(2, 80, A, 16.5, ink) + para(2, 322, B, 15, mut), alt)
        s.save("cheirograph-m", MW, 420, h.svg(200, 226, 3.4, sk, 1.1) + text(1, 36, "Cheirograph", 38, ink, True) + para(2, 68, A, 17, ink) + para(2, 364, B, 16, mut), alt)
        for k, name, m, u, d, ph in (("iris", "Iris", M.iris(), 3.05, ["Watches whether you stay on task, and lets you", "control Windows with hands, eyes and lips."], .42),
                                  ("respec", "ReSpec", M.car(), 2.9, ["3,610 customer comments become a ranked list", "for the next BMW 5 Series. 24 h hackathon, team."], .02),
                                  ("usage", "Claude Usage Display", M.display(), 4.1, ["A desk gadget that shows my token usage", "and the time until the limit resets."], .3),
                                  ("quantum", "Quantum Gates", M.bloch(), 3.4, ["Grover's search algorithm, made visible", "on a Bloch sphere in the browser."], .55),
                                  ("chipr", "Chipr", M.chip(), 3.25, ["Reads a sensor datasheet and writes the", "register map and C driver, page by page."], .12),
                                  ("workbench", "The Workbench", M.desk(), 3.5, ["My portfolio: an electronics desk in 3D", "that you can walk up to and use."], .7)):
            s.save(k, 415, 392, m.svg(207, 146, u, s.skin(ph, .011, .01, .011)) + text(1, 311, name, 25, ink, True) + para(1, 335, d, 14.5, mut), name + ": " + " ".join(d))
        s.save("projects", 400, 56, text(1, 36, "Projects", 38, ink, True), "Projects"); s.save("outside", 400, 56, text(1, 36, "Outside engineering", 38, ink, True), "Outside engineering")
        s.save("models", 460, 96, text(1, 36, "Models I trained", 38, ink, True) + text(2, 68, "Each scene shows what the model learned from. Oldest first.", 15.5, mut), "Models I trained")
        for row in (0, 1):
            m = M.landscape(row); sk = s.skin(.02 + row * .42, .0036, -.0036, .008)
            for k in range(5):
                key, a, b, _ = M.SCENES[row * 5 + k]; x0 = k * 168
                s.save("ml-" + key, 168, 312, f'<g transform="translate({-x0} 0)">{m.svg(84, 158, 3.5, sk, 1, (0, 0, 0), (x0, x0 + 168))}</g>' + text(84, 260, a, 16, ink, anchor="middle") + text(84, 280, b, 13.5, mut, anchor="middle"), f"{a}, {b}")
        self_ = ["A multiply-accumulate unit, the basic cell of AI chips,", "for Tiny Tapeout. Still on the drawing board."]
        def mac(cx, cy, u):
            o = ""
            for d in range(7):
                for i in range(max(0, d - 3), min(4, d + 1)):
                    j = d - i; X = cx + (i - j) * u * 1.62; Y = cy + (i + j) * u * .81
                    o += f'<path class="b{d}" d="M{num(X)} {num(Y-u/2)}l{u} {u/2}v9l-{u} {u/2}l-{u}-{u/2}v-9zM{num(X-u)} {num(Y)}l{u} {u/2}l{u}-{u/2}M{num(X)} {num(Y+u/2)}v9" fill="{s.bg}" stroke="{ir(.1+d*.1)}" stroke-width="1.1" stroke-linejoin="round" stroke-dasharray="4 2.5"/>'
            return o
        css = "@keyframes b{0%,70%,100%{stroke-width:1.1}35%{stroke-width:2.6}}" + "".join(f".b{d}{{animation:b 5s {d*.22:.2f}s infinite}}" for d in range(7)); alt = "Next: my own silicon. " + " ".join(self_)
        s.save("silicon", W, 170, mac(156, 28, 19) + text(312, 80, "Next: my own silicon", 30, ink, True) + para(313, 108, self_, 15.5, mut), alt, css)
        s.save("silicon-m", MW, 240, mac(200, 18, 18) + text(1, 172, "Next: my own silicon", 30, ink, True) + para(2, 200, ["A multiply-accumulate unit, the basic cell of", "AI chips. Still on the drawing board."], 16, mut), alt, css)
        for mob in (0, 1): s.stack(mob)
        s.save("background", 400, 104, text(1, 36, "Background", 38, ink, True) + para(2, 66, ["Prizes in physics, maths and chemistry,", "and olympiads in all three. CS50x."], 15.5, mut), "Background. Prizes in physics, maths and chemistry, and olympiads in all three. CS50x.")
        for i, (k, a, b, f, u) in enumerate(M.AWARDS):
            s.save("award-" + k, 141, 258, f().svg(70.5, 174, u, s.skin(.03 + i * .16, .00265 * u, -.00118 * u, .00206 * u), 1, (0, 0, 0)) + text(70.5, 228, a, 15 if len(a) < 16 else 14.5, ink, anchor="middle") + text(70.5, 248, b, 13.5, mut, anchor="middle"), f"{a}, {b}")
        for i, (k, a, b, f, u) in enumerate(M.HOBBIES):
            s.save("hobby-" + k, 280, 258, f().svg(140, 100, u, s.skin(.1 + i * .3, .011, .01, .012)) + text(140, 226, a, 22, ink, True, "middle") + text(140, 248, b, 14, mut, anchor="middle"), a + (", " + b if b else ""))

    def stack(s, mob):
        S = [("Machine learning", "Python, TensorFlow, scikit-learn", ""), ("Software", "TypeScript, React, Three.js", ""), ("Firmware", "C, C++, Arduino, ESP32, nRF52840", "C, C++, ESP32, nRF52840"), ("Digital logic", "Verilog, first design for Tiny Tapeout", "Verilog, first design"), ("Quantum", "gates and circuits, still learning", "gates, still learning")]
        rel = [lambda x, y: 5 + 4 * math.sin(x / 2.6) * math.cos(y / 3.1), lambda x, y: 2 + 5 * ((x // 4 + y // 5) % 2), lambda x, y: 2 + 6 * (x % 5 == 2), lambda x, y: 2 + 7 * (x % 4 < 2 and y % 4 < 2), lambda x, y: 6 + 5 * math.sin(math.hypot(x - 9.5, y - 9.5) * 1.1)]
        n = 20; u, cx, top, gap, tx = (4.6, 94, 62, 74, 196) if mob else (9.4, 198, 112, 84, 462); k = u / 9.4; o = ""
        for i in range(4, -1, -1):
            cy = top + i * gap
            for d in range(2 * n - 1):
                for x in range(max(0, d - n + 1), min(n, d + 1)):
                    y = d - x; H = max(1, rel[i](x, y)); h = H * k; X = cx + (x - y) * u; Y = cy + (d - n + 1) * u / 2 - h; q = u / 2; e = h + 5
                    col = mix(s.ir(i * .19 + .02 + (x + y) * .003), s.slate, round(.34 - .034 * min(10, H), 2))
                    if y == n - 1 or rel[i](x, y + 1) < H: o += f'<path fill="{mix(col, "#05070c", .28)}" d="M{num(X-u)} {num(Y)}l{num(u)} {num(q)}v{num(e)}l{num(-u)} {num(-q)}z"/>'
                    if x == n - 1 or rel[i](x + 1, y) < H: o += f'<path fill="{mix(col, "#05070c", .5)}" d="M{num(X+u)} {num(Y)}l{num(-u)} {num(q)}v{num(e)}l{num(u)} {num(-q)}z"/>'
                    o += f'<path fill="{col}" d="M{num(X)} {num(Y-q)}l{num(u)} {num(q)}l{num(-u)} {num(q)}l{num(-u)} {num(-q)}z"/>'
        for i, (a, b, short) in enumerate(S):
            y = top + i * gap; o += ("" if mob else f'<path d="M398 {y}H448" stroke="{s.ir(i*.19+.02)}" stroke-width="1.5"/>') + text(tx, y + 2, a, 23, s.ink, True) + text(tx, y + 25, short if mob and short else b, 13.5 if mob else 15.5, s.mut)
        s.save("stack-m" if mob else "stack", MW if mob else W, 426 if mob else 552, o, "Skills. " + ". ".join(f"{a}: {b}" for a, b, _ in S))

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
                f'<g transform="{"translate(206 392) rotate(-13) scale(.72 .65)" if mob else "translate(585 262) rotate(-13) scale(1 .9)"}"><circle r="{R}" fill="{"#141a24" if s.dark else "#eef1f5"}" stroke="url(#rim)" stroke-width="1.6"/><g clip-path="url(#c)">{g}'
                f'<g>{shine}<animateTransform attributeName="transform" type="rotate" values="8;52;8" dur="18s" repeatCount="indefinite"/></g><g class="mo"><rect x="-70" y="-{R}" width="70" height="{2*R}" fill="url(#sc)"/><animateTransform attributeName="transform" type="translate" values="-{R} 0;{R+70} 0;{R+70} 0" keyTimes="0;.55;1" dur="9s" repeatCount="indefinite"/></g></g>'
                f'<g class="run" fill="none" stroke="{s.ink}" stroke-width="1.5">{run}</g>{td}</g>')
        tag = ["Chip design and machine learning,", "with a soft spot for quantum."]; note = ["One die per day of the past year.", f"Outlined: my longest streak, {best} days.", "Flickering: today, not measured yet."]
        if mob: body += text(1, 66, "Piyush", 74, s.ink, True) + text(1, 134, "Nagpal", 74, s.ink, True) + para(3, 172, tag, 18.5, s.ink) + para(3, 606, note, 15, s.mut)
        else: body += text(40, 92, "Piyush", 74, s.ink, True) + text(40, 162, "Nagpal", 74, s.ink, True) + para(43, 206, tag, 17, s.ink) + para(43, 394, note, 13.5, s.mut)
        css = ("@keyframes s{50%{opacity:.72}}" + "".join(f".s{i}{{animation:s {5+i}s ease-in-out {i*.7:.1f}s infinite}}" for i in range(5))
               + "@keyframes q{0%,40%{opacity:1}50%,90%{opacity:.12}}.q0{animation:q 1.6s infinite}.q1{animation:q 1.6s -.8s infinite}@keyframes r{0%,30%{opacity:.15}50%,85%{opacity:1}}.run{animation:r 9s infinite}")
        s.save("header-m" if mob else "header", MW if mob else W, 664 if mob else 450, body, "Piyush Nagpal. " + " ".join(tag) + " A silicon wafer with one die per day, coloured by contributions.", css)

    def commits(s, cal, mob):
        wk = [w["contributionDays"] for w in cal["weeks"]]; n = len(wk); u, ox, oy, hk = (6.35, 50, 156, .62) if mob else (13.6, 102, 128, 1); q = u / 2; o = ""; act = []; last = None
        for i, w in enumerate(wk):
            for day in w:
                d = dt.date.fromisoformat(day["date"]); j = (d.weekday() + 1) % 7; k = day["contributionCount"]; h = (10 + 15 * math.log2(1 + k) if k else 3) * hk
                X = ox + (i - j) * u; Y = oy + (i + j) * q - h; col = mix(s.slate, s.ir(.02 + i / n * .95), round(min(1, .62 + .1 * math.log2(1 + k)), 2) if k else .16); g = u * .934; p = g / 2
                top = f'd="M{num(X)} {num(Y-p)}l{num(g)} {num(p)}l{num(-g)} {num(p)}l{num(-g)} {num(-p)}z"/>'
                o += f'<path fill="{mix(col, "#05070c", .26)}" d="M{num(X-g)} {num(Y)}l{num(g)} {num(p)}v{num(h)}l{num(-g)} {num(-p)}z"/><path fill="{mix(col, "#05070c", .5)}" d="M{num(X+g)} {num(Y)}l{num(-g)} {num(p)}v{num(h)}l{num(g)} {num(-p)}z"/><path fill="{col}" {top}'
                if k: o += f'<path class="w" style="animation-delay:{i*.09:.2f}s" fill="#fff" {top}'; act.append((k, d))
            d0 = dt.date.fromisoformat(w[0]["date"])
            if d0.day <= 7 and 0 < i < n - 1 and not (mob and d0.month % 2): o += text(ox + (i - 7) * u - (3 if mob else 6), oy + (i + 7) * q + 14, d0.strftime("%b"), 13.5, s.mut, anchor="end")
        best, _ = streak([(d["date"], d["contributionCount"]) for w in wk for d in w][-365:]); top = max(act); stats = (cal["totalContributions"], "contributions"), (best, "days, longest streak"), (top[0], f"on {top[1]:%B} {top[1].day}, my best day")
        T = "A year of commits"; sub = "Every column is one day. Taller means more contributions."
        if mob: o += text(1, 36, T, 38, s.ink, True) + para(2, 66, ["Every column is one day. Taller means", "more contributions."], 16, s.mut)
        else: o += text(845, 36, T, 38, s.ink, True, "end") + text(845, 66, sub, 15.5, s.mut, anchor="end")
        for i, (a, b) in enumerate(stats): y = (396 if mob else 424) + i * 42; o += text(1, y, str(a), 34, s.ink, True) + text(76, y - 1, b, 16 if mob else 15, s.mut)
        s.save("commits-m" if mob else "commits", MW if mob else W, 496 if mob else 556, o, f"{T}: {stats[0][0]} contributions, longest streak {best} days", "@keyframes w{0%,8%,100%{opacity:0}3%{opacity:.75}}.w{opacity:0;animation:w 9s infinite}")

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
