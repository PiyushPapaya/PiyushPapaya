"""All voxel models. x runs down-right, y runs down-left, z runs up; the y+ and x+ sides face the viewer."""
import math, random
from vox import Vox

DIGIT = {"0": ("####", "#..#", "#..#", "#..#", "#..#", "#..#", "####"), "5": ("####", "#...", "#...", "####", "...#", "...#", "####"), ":": (".", "#", ".", ".", ".", "#", ".")}

def tree(m, x, y, h, c="leaf"):
    m.box(x - 1, y - 1, 0, x + 1, y + 1, 3, "wood")
    for k in range(h):
        R = 3.7 * (1 - k / h) + .5 + (.7 if k % 3 == 0 else 0)
        m.rot([R], c, x, y, 2 + k)
def house(m, x, y, w, d, h, wall="paper", roof="hot"):
    m.box(x, y, 0, x + w, y + d, h, wall)
    for k in range(d // 2 + 1): m.box(x - 1, y - 1 + k, h + k, x + w + 1, y + d + 1 - k, h + k + 1, roof)
    m.box(x + 1, y + d - 1, 0, x + 3, y + d, 3, "dark"); m.box(x + w - 3, y + d - 1, 2, x + w - 1, y + d, 4, "gold")
def person(m, x, y, c):
    m.box(x, y, 0, x + 2, y + 1, 3, c); m.box(x, y, 3, x + 2, y + 1, 5, "skin")

# ---------- one scene per trained model, on 22x22 cells of flat ground ----------
def s_linear():      # exam scores: a blackboard with the fitted line, books and an apple
    m = Vox(); m.box(-9, -5, 0, -7, -3, 5, "wood"); m.box(7, -5, 0, 9, -3, 5, "wood"); m.box(-10, -5, 4, 10, -3, 18, "wood"); m.box(-9, -3, 5, 9, -2, 17, "board")
    for x in range(-8, 8): m.box(x, -2, 6 + round((x + 8) * .55), x + 1, -1, 7 + round((x + 8) * .55), "gold")
    for x, z in ((-7, 8), (-5, 6), (-3, 10), (0, 9), (1, 13), (4, 11), (6, 15)): m.v[x, -2, z] = "glow"
    m.box(-1, 3, 0, 8, 9, 2, "hot"); m.box(0, 3, 2, 8, 8, 4, "d0"); m.box(-1, 4, 4, 7, 9, 6, "gold"); m.rot([1.6, 2.2, 2.2, 1.6], "hot", 3, 6, 6); m.box(3, 6, 10, 4, 7, 11, "leaf")
    return m
def s_logistic():    # diabetes: a glucose meter showing the S-curve, and a drop of blood
    m = Vox(); m.box(-9, -4, 0, 3, 0, 17, "body"); m.box(-8, 0, 6, 2, 1, 16, "dark")
    for x in range(-8, 2): m.box(x, 1, 7 + round(7 / (1 + math.exp(-1.2 * (x + 3)))), x + 1, 2, 8 + round(7 / (1 + math.exp(-1.2 * (x + 3)))), "glow")
    m.box(-7, 0, 2, -5, 1, 4, "gold"); m.box(-1, 0, 2, 1, 1, 4, "gold"); m.box(-5, -3, 17, -1, -1, 20, "paper")
    m.rot([2, 3.2, 4, 4.4, 4.4, 4, 3.4, 2.7, 2, 1.5, 1, .8], "hot", 6, 6, 0); m.box(5, 9, 5, 7, 10, 7, "glow")
    return m
def s_forest():      # house prices: a small house in the woods
    m = Vox(); house(m, -4, -2, 8, 6, 5)
    for x, y, h in ((-7, -8, 13), (1, -9, 15), (8, -7, 11), (-9, 1, 10), (8, 2, 12), (-8, 9, 7)): tree(m, x, y, h)
    return m
def s_svm():         # tumour cells: two kinds of cells and the widest gap between them
    m = Vox(); m.rot([10.8], "glass", 0, 0, 0); m.rot([10.8, 10.8], "paper", 0, 0, 0); m.rot([9.8, 9.8], "dark", 0, 0, 0); m.box(-10, -10, 1, 10, 10, 2, "none"); m.v = {k: c for k, c in m.v.items() if c != "none"}
    m.box(0, -10, 1, 1, 10, 5, "glow")
    for x, y, r in ((-6, -4, 2.3), (-4, 1, 2), (-6, 5, 2.2), (-3, -7, 1.6)): m.ball(x, y, 1 + r, r, "d0")
    for x, y, r in ((5, -5, 2.6), (6, 1, 2.9), (4, 6, 2.4)):
        m.ball(x, y, 1 + r, r, "hot"); m.box(x, y, round(1 + 2 * r), x + 1, y + 1, round(2 + 2 * r), "hot"); m.box(x, y + round(r), 3, x + 1, y + round(r) + 1, 4, "hot")
    return m
def s_xgboost():     # medical costs: a hospital, and costs that grow step by step
    m = Vox(); m.box(-9, -8, 0, 8, 0, 11, "paper"); m.box(-5, -7, 11, 4, -1, 18, "paper"); m.box(-6, -8, 18, 5, 0, 19, "body")
    m.box(-1, -1, 13, 1, 0, 18, "hot"); m.box(-3, -1, 15, 3, 0, 16, "hot"); m.box(-3, -1, 14, 3, 0, 16, "hot")
    for x in range(-8, 7, 3):
        for z in (3, 7): m.box(x, -1, z, x + 2, 0, z + 2, "d0") if not (-3 <= x < 2 and z == 3) else None
    m.box(-2, -1, 0, 2, 0, 5, "dark")
    for y in (-7, -4): m.box(7, y, 5, 8, y + 2, 8, "d0")
    for i, h in enumerate((2, 4, 7, 11)): m.rot([2.1] * h, "gold", -6 + i * 5, 6, 0)
    return m
def s_kmeans():      # mall customers: a shop and three groups of visitors
    m = Vox(); m.box(-9, -9, 0, 9, -3, 9, "body"); m.box(-8, -4, 1, 8, -3, 6, "glass"); m.box(-1, -4, 0, 2, -3, 5, "dark")
    for x in range(-9, 9): m.box(x, -3, 6, x + 1, 0, 7, "hot" if x // 2 % 2 else "paper")
    m.box(-5, -4, 9, 5, -3, 12, "gold")
    for c, P in (("d0", ((-9, 3), (-6, 2), (-8, 6), (-5, 5))), ("hot", ((4, 2), (7, 3), (5, 6), (8, 6))), ("gold", ((-2, 8), (1, 9), (0, 6), (3, 10)))):
        for x, y in P: person(m, x, y, c)
    return m
def s_mlp():         # house prices: a network drawn like in the textbook, with the house it prices
    m = Vox(); m.box(-11, -6, 1, 11, -5, 21, "ring"); m.box(-10, -5, 2, 10, -4, 20, "dark"); L = [(-8, (5, 10, 15)), (-1, (3, 8, 13, 18)), (7, (7, 13))]
    for (a, A), (b, B) in zip(L, L[1:]):
        for p in A:
            for q in B:
                for t in range(33): m.v[round(a + (b - a) * t / 32), -4, round(p + (q - p) * t / 32)] = "rim"
    for k, (x, Z) in enumerate(L):
        for z in Z: m.box(x - 1, -4, z - 1, x + 2, -2, z + 2, ("d0", "gold", "hot")[k])
    house(m, -4, 4, 7, 5, 4)
    return m
def s_co2():         # CO2 on Mauna Loa: the volcano and its white observatory
    m = Vox()
    for k in range(13):
        for a in range(-11, 11):
            for b in range(-11, 11):
                w = 11 - k * .72 + .7 * math.sin(math.atan2(b, a) * 5 + k)
                if math.hypot(a + .5, b + .5) < w: m.v[a, b, k] = "rock" if k < 9 else "ember"
    m.rot([2.3], "hot", 0, 0, 12)
    for z in range(4, 12): m.box(1, 10 - round(z * .74), z, 2 + z % 2, 11 - round(z * .74), z + 1, "hot")
    for x, y, z, r in ((0, 0, 16, 1.7), (-1, 1, 19, 2.2), (1, -1, 23, 2.8)): m.ball(x, y, z, r, "smoke")
    m.rot([2.6, 2.6, 2.6, 2.4, 1.8, 1], "paper", 8, 6, 2); m.box(8, 8, 5, 9, 9, 7, "dark")
    return m
def s_sarimax():     # US macro data: a skyline with seasons; the pale towers are the forecast
    m = Vox()
    for i, h in enumerate((8, 13, 9, 11, 17, 12, 14, 21)):
        x, y = -10 + i % 4 * 5, -8 if i >= 4 else 3; c = "ghost" if i in (3, 7) else "body"; h = h if i >= 4 else h - 3
        m.box(x, y, 0, x + 4, y + 5, h, c)
        for z in range(2, h - 1, 2):
            for d in (1, 2): m.v[x + d, y + 4, z] = "gold" if (z + x + d) % 3 and c == "body" else "ring"
    m.box(7, -6, 21, 8, -5, 25, "rim")
    return m
def s_mario():       # reinforcement learning: a small robot in its jump-and-run level
    m = Vox()
    for i in range(5): m.box(2 + i * 2, -9, 0, 11, -4, 2 + i * 2, "brick")
    m.rot([2.7] * 6, "green", -6, 5, 0); m.rot([3.4, 3.4], "green", -6, 5, 6); m.rot([2.2], "dark", -6, 5, 7)
    m.box(-9, -6, 10, -6, -3, 13, "brick"); m.box(-6, -6, 10, -3, -3, 13, "gold"); m.box(-3, -6, 10, 0, -3, 13, "brick"); m.box(-5, -3, 11, -4, -2, 12, "glow")
    for x, z in ((3, 13), (6, 16)): m.rot([.8, 1.4, 1.4, .8], "gold", x, -6, z)
    m.box(1, 3, 4, 6, 6, 8, "d0"); m.box(1, 3, 9, 6, 6, 13, "paper"); m.box(2, 6, 10, 3, 7, 12, "dark"); m.box(4, 6, 10, 5, 7, 12, "dark"); m.box(3, 4, 13, 4, 5, 15, "hot")
    m.box(1, 4, 2, 2, 6, 4, "rim"); m.box(5, 4, 1, 6, 6, 4, "rim"); m.box(0, 4, 7, 1, 5, 10, "rim"); m.box(6, 4, 5, 7, 5, 8, "rim")
    return m
SCENES = [("linear", "Linear regression", "exam scores", s_linear), ("logistic", "Logistic regression", "diabetes", s_logistic), ("forest", "Random forest", "house prices", s_forest),
          ("svm", "SVM", "tumour cells", s_svm), ("xgboost", "XGBoost", "medical costs", s_xgboost), ("kmeans", "K-means", "mall customers", s_kmeans), ("mlp", "Neural network", "house prices", s_mlp),
          ("co2", "Time series", "CO2 since 1958", s_co2), ("sarimax", "SARIMAX", "US macro data", s_sarimax), ("mario", "Mario agent", "in progress", s_mario)]
STEP = 24
def landscape(scenes, row):
    """Scenes set into one rolling landscape with a road in front."""
    m = Vox(); H = {}; last = len(scenes) - 1; ease = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, t)))
    for a in range(-STEP - 2, STEP * (2 * last + 1) + 3):
        for d in range(-46, 35):
            if (a + d) % 2: continue
            x, y = (a + d) // 2, (d - a) // 2; k = max(0, min(last, round(a / (2 * STEP)))); lx, ly = x - k * STEP, y + k * STEP
            flat = ease((max(abs(lx + .5), abs(ly + .5)) - 11) / 7); p = a / 17 + row * 2.4
            hill = 5 + 4.5 * math.sin(p) + 3 * math.sin(d / 7 + p * 1.7) + 2 * math.sin(a / 6.1 - d / 5)
            H[x, y] = max(0, round(flat * max(0, hill) * (.78 if d < -8 else .8 if d < 6 else .3)))
            if abs(d - 27 - 2.5 * math.sin(a / 15 + row)) < 2.6: H[x, y] = 0; m.v[x, y, 0] = "glow" if abs(d - 27 - 2.5 * math.sin(a / 15 + row)) < 1 and a // 4 % 3 == 0 else "way"
    for (x, y), h in H.items():
        low = min(H.get((x + 1, y), -4), H.get((x, y + 1), -4))
        for z in range(min(low, h - 1), h): m.v[x, y, z] = "land"
    m.ground = H
    for k, scene in enumerate(scenes): m.put(scene[3](), k * STEP, -k * STEP)
    r = random.Random(row + 3)                               # a few loose trees on the hills
    for _ in range(5 * last + 6):
        a, d = r.randrange(-10, STEP * 2 * last + 10), r.randrange(-32, -14); x, y = (a + d) // 2, (d - a) // 2; k = max(0, min(last, round(a / (2 * STEP))))
        if (x, y) in H and max(abs(x - k * STEP), abs(y + k * STEP)) > 13:
            t = Vox(); tree(t, 0, 0, r.randrange(5, 8)); m.put(t, x, y, H[x, y])
    return m

# ---------- projects ----------
def hand():
    m = Vox(); n = 58; m.box(-2, -3, 0, n - 3, n + 3, 1, "plate"); s = n / 100
    caps = [((36, 50), (23, 16), 4.1), ((46, 47), (42, 3), 4.3), ((56, 48), (63, 6), 4.1), ((65, 53), (82, 22), 3.7), ((37, 76), (7, 52), 4.6), ((43, 57), (44, 76), 9.5), ((58, 58), (56, 76), 9.5), ((50, 78), (50, 100), 8)]
    top = {}
    for x in range(n):
        for y in range(-2, n + 2):
            h = 0
            for (ax, ay), (bx, by), R in caps:
                ax, ay, bx, by, r = ax * s, ay * s, bx * s, by * s, R * s
                t = max(0, min(1, ((x + .5 - ax) * (bx - ax) + (y + .5 - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2))); d = math.hypot(x + .5 - ax - t * (bx - ax), y + .5 - ay - t * (by - ay))
                if d < r: h = max(h, 1.6 + min(4.6, math.sqrt(r * r - d * d) * 1.5))
            if h: top[x, y] = 1 + round(h); m.box(x, y, 1, x + 1, y + 1, 1 + round(h), "body")
    P = [(29, 32), (44, 24), (60, 26), (74, 36), (21, 63)]; px = lambda p: (round(p[0] * s), round(p[1] * s))
    hub = px((50, 84))
    for i, p in enumerate(P + [(50, 62)]):                   # wires, then one sensor per finger and one on the back of the hand
        a = px(p)
        for t in range(41):
            x, y = round(a[0] + (hub[0] - a[0]) * t / 40), round(a[1] + (hub[1] - a[1]) * t / 40)
            if (x, y) in top: m.v[x, y, top[x, y]] = ("hot", "gold", "d0", "leaf", "paper", "d2")[i]
        z = max(top.get((a[0] + i_, a[1] + j_), 1) for i_ in (-2, 0, 1) for j_ in (-2, 0, 1)); m.box(a[0] - 1, a[1] - 2, z, a[0] + 2, a[1] + 2, z + 1, "dark"); m.box(a[0], a[1] - 1, z + 1, a[0] + 1, a[1] + 1, z + 2, "glow")
    z = top[hub]; m.box(hub[0] - 4, hub[1] - 3, z, hub[0] + 4, hub[1] + 4, z + 1, "dark"); m.box(hub[0] - 2, hub[1] - 2, z + 1, hub[0] + 2, hub[1] + 2, z + 2, "rim"); m.box(hub[0] + 2, hub[1] + 2, z + 1, hub[0] + 3, hub[1] + 3, z + 2, "hot")
    return m
def iris():          # the guard: a screen that watches whether the person in front of it stays on task
    m = Vox(); m.box(-3, -5, 0, 49, 34, 1, "plate"); m.box(18, 1, 1, 28, 8, 2, "rim"); m.box(21, 3, 2, 25, 5, 8, "rim")
    m.box(0, 3, 8, 46, 5, 37, "ring"); m.box(1, 4, 9, 45, 5, 36, "dark"); m.box(20, 3, 37, 26, 5, 40, "rim"); m.v[22, 4, 38] = m.v[23, 4, 38] = "hot"
    for x in range(2, 44):
        for z in range(10, 35):
            a, b = x - 22.5, z - 22; e = abs(b) - 11 * (1 - min(1, abs(a) / 20) ** 1.9); d = math.hypot(a + 2, b + 2)
            if e < 1.1 and abs(a) < 20: m.v[x, 5, z] = "glow" if e > -1 else "dark" if d < 3.6 else "body" if d < 8.4 else "panel"
    m.box(18, 5, 22, 20, 6, 24, "glow")
    m.box(2, 17, 9, 34, 26, 11, "wood")                      # desk, notebook, and the phone that got noticed
    for x in (3, 31):
        for y in (18, 24): m.box(x, y, 1, x + 2, y + 1, 9, "rim")
    m.box(5, 19, 11, 14, 25, 12, "paper"); m.box(7, 21, 12, 12, 22, 13, "d0"); m.box(7, 23, 12, 11, 24, 13, "d0")
    m.box(25, 19, 11, 30, 25, 12, "hot"); m.box(26, 20, 12, 29, 24, 13, "dark")
    m.box(12, 28, 1, 20, 34, 7, "rim"); m.box(12, 28, 7, 20, 32, 17, "d2"); m.box(10, 26, 11, 12, 31, 16, "d2"); m.box(20, 26, 11, 22, 31, 16, "d2")
    m.box(13, 28, 17, 19, 32, 23, "skin"); m.box(12, 29, 20, 20, 33, 25, "night"); m.box(13, 28, 23, 19, 33, 25, "night")
    for t in range(1, 15, 2): m.v[round(21 + t * .45), round(6 + t * .95), round(20 - t * .55)] = "hot"
    return m
def car():
    m = Vox(); L, D = 56, 23; m.box(-4, -17, 0, L + 5, D + 5, 1, "plate")
    def roof(x): return 9 if x < 8 else 9 + min(6, (x - 7) * .7) if x < 17 else 15 if x < 31 else max(9, 15 - (x - 30) * .62)
    for x in range(L):
        ins = (3, 2, 1, 1)[x] if x < 4 else (3, 2, 1, 1, 0)[L - 1 - x] if x > L - 6 else 0; top = 8 if x > L - 8 or x < 3 else 9
        m.box(x, ins, 3, x + 1, D - ins, top, "body"); m.box(x, 1 + ins, top, x + 1, D - 1 - ins, top + 1, "body"); r = round(roof(x))
        if r > 10:
            m.box(x, 2, 10, x + 1, D - 2, r, "glass"); m.box(x, 3, r, x + 1, D - 3, r + 1, "body" if 15 <= x <= 32 else "glass")
            if x in (14, 24, 25, 34): m.box(x, D - 3, 10, x + 1, D - 2, r, "body")
    m.box(25, D - 1, 5, 26, D, 9, "dark"); m.box(27, D - 1, 7, 30, D, 8, "rim"); m.box(35, D - 2, 10, 38, D + 1, 12, "body")
    for wx in (11, 44):
        for a in range(-6, 7):
            for b in range(-6, 7):
                d = math.hypot(a, b)
                if d < 5.6 and 5 + b > 2: m.v.pop((wx + a, D - 1, 5 + b), None); m.v[wx + a, D - 2, 5 + b] = "dark"
                if d <= 4.5: m.v[wx + a, D - 1, 5 + b] = "dark" if d > 3.1 else "rim" if d < 1 or abs(a) < .6 or abs(b) < .6 or abs(abs(a) - abs(b)) < .6 else "panel"
    m.box(L - 2, 3, 6, L - 1, 7, 8, "glow"); m.box(L - 2, D - 7, 6, L - 1, D - 3, 8, "glow"); m.box(L - 1, 8, 4, L, 11, 8, "dark"); m.box(L - 1, 12, 4, L, 15, 8, "dark"); m.box(L - 1, 9, 5, L, 10, 7, "rim"); m.box(L - 1, 13, 5, L, 14, 7, "rim"); m.box(1, D - 3, 6, 4, D - 1, 8, "hot")
    y = -15; m.box(0, y, 10, L, y + 1, 45, "ring"); m.box(1, y + 1, 11, L - 1, y + 2, 44, "dark"); y += 2
    for i, w in enumerate((24, 19, 14, 9)): m.box(4, y - 1, 37 - i * 6, 4 + w, y, 40 - i * 6, ("d2", "hot", "gold", "d0")[i])
    for i in range(3): m.box(32 + i * 7, y - 1, 36, 37 + i * 7, y, 41, "panel"); m.box(33 + i * 7, y - 1, 38, 35 + i * 7 + i % 2, y, 39, "glow")
    pz = None
    for x in range(32, 52):
        z = round(17 + 11 * ((x - 32) / 19) ** 1.4 + 1.6 * math.sin(x * .9)); m.box(x, y - 1, min(z, pz or z), x + 1, y, max(z, (pz or z) - 1) + 1, "glow"); pz = z
    return m
def display():
    m = Vox(); m.box(-5, -4, 0, 45, 24, 1, "plate"); m.box(0, 0, 1, 40, 12, 25, "body"); m.box(2, 12, 3, 38, 13, 23, "dark")
    m.cut(0, 0, 24, 1, 12, 25); m.cut(39, 0, 24, 40, 12, 25); m.box(30, 4, 25, 34, 8, 26, "gold"); x = 5
    for ch in "5:00":
        for j, row in enumerate(DIGIT[ch]):
            for i, c in enumerate(row):
                if c == "#": m.box(x + i * 2, 12, 20 - j * 2, x + i * 2 + 2, 13, 22 - j * 2, "glow")
        x += len(DIGIT[ch][0]) * 2 + 1
    m.box(5, 12, 5, 35, 13, 6, "panel"); m.box(5, 12, 5, 23, 13, 6, "d0"); m.box(16, 13, 1, 22, 17, 3, "rim")
    for k in range(12): m.box(18 + k // 2, 17 + k // 2, 1, 20 + k // 2, 18 + k // 2, 2, "hot")
    return m
def bloch():
    m = Vox(); R = 19; m.box(-20, -20, -25, 21, 21, -24, "plate"); m.rot([7, 7, 5, 3, 2], "rim", .5, .5, -24)
    for x in range(-R - 1, R + 2):
        for y in range(-R - 1, R + 2):
            for z in range(-R - 1, R + 2):
                if abs(math.sqrt(x * x + y * y + z * z) - R) < .62 and 0 in (x, y, z): m.v[x, y, z] = "body" if z == 0 else "ring"
    for t in range(-R, R + 1, 3): m.v[t, 0, 0] = m.v[0, t, 0] = m.v[0, 0, t] = "panel"
    d = (.66, .1, .74); n = math.hypot(*d); d = [k / n for k in d]
    for t in range(R * 3): p = [round(k * t / 3) for k in d]; m.box(p[0], p[1], p[2], p[0] + 2, p[1] + 2, p[2] + 1, "glow")
    m.ball(*[k * R + .5 for k in d], 3, "hot"); m.ball(.5, .5, .5, 1.8, "gold")
    return m
def chip():
    m = Vox(); m.box(-4, -16, 0, 46, 34, 1, "plate"); r = random.Random(5); m.box(6, -13, 1, 36, -12, 40, "paper"); m.box(32, -13, 36, 36, -12, 40, "rim")
    for i in range(10): m.box(9, -12, 33 - i * 3, 9 + r.randint(10, 23), -11, 34 - i * 3, "d0" if i in (2, 5, 6) else "panel")
    m.box(8, 2, 3, 36, 30, 7, "dark"); m.rot([1.2], "rim", 11, 5, 7)
    for k in range(6): a = 10 + k * 4; m.box(a, 30, 3, a + 2, 32, 5, "rim"); m.box(a, 32, 1, a + 2, 33, 4, "rim"); b = 4 + k * 4; m.box(36, b, 3, 38, b + 2, 5, "rim"); m.box(38, b, 1, 39, b + 2, 4, "rim")
    for i in range(6):
        for j in range(6):
            if i + j: on = r.random() < .55; m.box(11 + i * 4, 5 + j * 4, 7, 14 + i * 4, 8 + j * 4, 8 + on, "body" if on else "panel")
    return m
def desk():
    m = Vox(); m.box(-1, -1, 0, 51, 29, 1, "plate"); m.box(1, 1, 13, 49, 27, 15, "body")
    for x in (2, 46):
        for y in (2, 24): m.box(x, y, 1, x + 2, y + 2, 13, "rim")
    m.box(34, 3, 5, 46, 25, 13, "panel"); m.box(36, 25, 8, 44, 26, 10, "gold")
    m.box(13, 5, 15, 33, 17, 17, "rim"); m.box(11, 3, 17, 35, 17, 36, "paper"); m.box(13, 17, 20, 33, 18, 34, "dark"); m.box(12, 2, 19, 34, 3, 34, "paper"); m.box(30, 17, 18, 32, 18, 19, "hot")
    for i, (w, k) in enumerate(((11, "d0"), (7, "leaf"), (14, "d2"), (9, "gold"), (4, "glow"))): m.box(15, 17, 31 - i * 2, 15 + w, 18, 32 - i * 2, k)
    m.box(13, 20, 15, 31, 25, 16, "rim")
    for x in range(14, 30, 2):
        for y in (21, 23): m.v[x, y, 16] = "paper"
    m.box(40, 6, 15, 45, 11, 16, "hot"); m.box(42, 8, 16, 43, 9, 31, "hot"); m.box(39, 8, 31, 43, 9, 32, "hot"); m.box(36, 6, 28, 41, 11, 31, "hot"); m.box(37, 7, 27, 40, 10, 28, "glow")
    m.box(4, 18, 15, 8, 22, 20, "d2"); m.box(5, 19, 19, 7, 21, 20, "dark"); m.box(8, 19, 16, 10, 21, 18, "d2")
    m.box(3, 5, 15, 10, 13, 17, "leaf"); m.box(5, 7, 17, 8, 10, 18, "dark"); m.box(4, 11, 17, 5, 12, 18, "gold"); m.box(8, 11, 17, 9, 12, 18, "gold")
    return m
def notebook():      # OneNote: an open notebook page, half typed, half written in ink, with the pen still on it
    m = Vox(); m.box(-3, -5, 0, 47, 22, 1, "plate"); m.box(0, 0, 1, 40, 3, 42, "d2"); m.box(3, 3, 2, 39, 4, 41, "paper")
    for i, c in enumerate(("hot", "gold", "d0", "leaf")): m.box(40, 0, 33 - i * 8, 43, 3, 39 - i * 8, c)
    for z in range(4, 40, 4): m.box(0, 3, z, 3, 4, z + 2, "rim")
    m.box(6, 4, 36, 22, 5, 38, "night")
    for i, w in enumerate((29, 25)): m.box(6, 4, 32 - i * 3, 6 + w, 5, 33 - i * 3, "rim")
    m.box(7, 4, 6, 8, 5, 25, "night"); m.box(6, 4, 14, 36, 5, 15, "night"); pz = None    # axes, then a damped wave in ink
    for x in range(8, 33):
        z = round(14 + 9.5 * math.exp(-(x - 8) / 22) * math.sin((x - 8) / 3.1)); m.box(x, 4, min(z, pz or z), x + 1, 5, max(z, pz or z) + 1, "d2"); pz = z
    for t in range(20): m.box(32 + t // 4, 5 + t // 2, pz + t, 34 + t // 4, 7 + t // 2, pz + t + 1, "dark" if t < 2 else "gold" if t < 16 else "hot")
    return m
def oled():          # the display on a breadboard, with one of the example animations: two robot eyes
    m = Vox(); m.box(-4, -5, 0, 46, 27, 1, "plate"); m.box(0, 0, 1, 42, 23, 4, "paper"); m.box(0, 11, 4, 42, 12, 5, "rim")
    for x in range(2, 41, 2):
        for y in (14, 16, 18, 20): m.v[x, y, 3] = "dark"
    m.box(5, 4, 4, 37, 6, 34, "d0"); m.box(6, 6, 9, 36, 7, 29, "dark")
    for x in (6, 34): m.box(x, 6, 31, x + 2, 7, 33, "gold")
    for k in range(4): m.box(16 + k * 3, 6, 5, 17 + k * 3, 7, 8, "gold")
    for x in (10, 24):
        m.box(x, 6, 13, x + 8, 7, 25, "glow"); m.cut(x, 6, 13, x + 1, 7, 14); m.box(x + 4, 6, 17, x + 7, 7, 21, "dark")
        for a, b in ((x, 13), (x + 7, 13), (x, 24), (x + 7, 24)): m.v[a, 6, b] = "dark"
    m.box(8, 14, 4, 30, 21, 6, "board"); m.box(12, 16, 6, 18, 20, 7, "rim"); m.box(21, 16, 6, 25, 19, 7, "dark"); m.box(28, 16, 5, 32, 19, 7, "rim")
    for k, c in enumerate(("hot", "gold", "leaf", "d2")):
        for y in range(7, 15): m.v[16 + k * 3, y, 5 + round(3 * math.sin((y - 6) * math.pi / 9))] = c
    return m
def charts():        # Vizor: a table in front, and the chart it turns into behind it
    m = Vox(); m.box(-4, -5, 0, 44, 32, 1, "plate"); m.box(0, 0, 1, 40, 2, 36, "ring"); m.box(1, 2, 2, 39, 3, 35, "dark"); pz = None
    for i, h in enumerate((8, 13, 11, 18, 16, 24)): m.box(3 + i * 6, 3, 3, 7 + i * 6, 7, 3 + h, ("d0", "d1", "d2", "body", "gold", "hot")[i])
    for x in range(4, 36): z = round(15 + (x - 4) * .5 + 1.6 * math.sin(x * .7)); m.box(x, 3, min(z, pz or z), x + 1, 4, max(z, pz or z) + 1, "glow"); pz = z
    m.box(2, 13, 1, 38, 29, 2, "paper"); m.box(2, 13, 2, 38, 16, 3, "leaf")
    for x in range(2, 39, 9): m.box(min(x, 37), 13, 2, min(x, 37) + 1, 29, 3, "rim")
    for y in (19, 22, 25, 28): m.box(2, y, 2, 38, y + 1, 3, "rim")
    for i in range(4):
        for j in range(4): m.box(4 + i * 9, 17 + j * 3, 2, 7 + i * 9 + (i * 3 + j) % 4, 18 + j * 3, 3, "night")
    return m

# ---------- awards: a sculpture on a plinth, 18x18 cells ----------
def plinth(h, n=9):
    m = Vox(); m.box(-n, -n, 0, n, n, h, "plinth"); m.box(-n, -n, h - 1, n, n, h, "edge"); return m
def a_physics():     # psi, the wave function
    h = 7; m = plinth(h); m.rot([4.5, 3.5], "rim", 0, 0, h); m.box(-1, -1, h + 2, 1, 1, h + 25, "body"); m.box(-3, -1, h + 24, 3, 1, h + 25, "body")
    for t in range(0, 181, 2):
        a = math.radians(t); x, z = 8 * math.cos(a), h + 15 - 8.5 * math.sin(a); m.box(round(x) - 1, -1, round(z) - 1, round(x) + 1, 1, round(z) + 1, "body")
    for s in (-8, 8): m.box(s - 1, -1, h + 14, s + 1, 1, h + 21, "body"); m.box(s - 2, -1, h + 21, s + 2, 1, h + 22, "body")
    return m
def a_maths():       # pi
    h = 10; m = plinth(h); m.box(-9, -2, h, 9, 2, h + 1, "rim"); z = h + 1
    m.box(-8, -1, z + 15, 9, 1, z + 18, "body"); m.box(-9, -1, z + 13, -7, 1, z + 17, "body"); m.box(8, -1, z + 16, 10, 1, z + 19, "body")
    for k in range(15): a = -4 - round((1 - k / 14) ** 2 * 2.4); m.box(a, -1, z + k, a + 3, 1, z + k + 1, "body")
    m.box(-8, -1, z, -4, 1, z + 2, "body"); m.box(3, -1, z + 2, 6, 1, z + 15, "body"); m.box(4, -1, z, 9, 1, z + 2, "body"); m.box(8, -1, z + 1, 10, 1, z + 4, "body")
    return m
def a_chemistry():   # an atom
    h = 13; m = plinth(h); c = h + 14; m.rot([4, 3], "rim", 0, 0, h); m.box(0, 0, h + 2, 1, 1, c - 3, "rim")
    for k, t in enumerate((0, 60, 120)):
        r = math.radians(t + 30)
        for i in range(240):
            a = i * math.pi / 120; p, q = 12 * math.cos(a), 4.2 * math.sin(a); m.v[round(p * math.cos(r) - q * math.sin(r)), k - 1, round(c + p * math.sin(r) + q * math.cos(r))] = ("d0", "body", "d2")[k]
        a = (.7, 2.4, 4.6)[k]; p, q = 12 * math.cos(a), 4.2 * math.sin(a); m.ball(p * math.cos(r) - q * math.sin(r) + .5, k - .5, c + p * math.sin(r) + q * math.cos(r) + .5, 1.6, "glow")
    for x, y, z, k in ((-1.2, 0, -1, "hot"), (1.3, .5, -.8, "gold"), (0, 1, 1.2, "hot"), (-1, 1.4, .8, "gold"), (1.2, 1.2, .8, "hot")): m.ball(x, y, c + z, 1.7, k)
    return m
def a_porsche():     # the crest, simplified to blocks and built on a finer grid
    n = 16; h = 24; m = plinth(h, n); m.box(-8, -3, h, 9, 3, h + 2, "rim"); m.box(-3, -2, h + 2, 4, 1, h + 6, "gold"); top = h + 36
    half = lambda k: 12.6 if k < 17 else 12.6 * math.sqrt(max(0, 1 - ((k - 17) / 16) ** 2))    # half width, k rows from the top
    for k in range(33):
        for x in range(-13, 14):
            w = half(k)
            if abs(x) > w: continue
            z = top - k; m.box(x, -2, z, x + 1, 0, z + 1, "gold"); inner = abs(x) < w - 1 and 0 < k < 31 and abs(x) < half(k + 1)
            c = "gold"
            if inner and k > 6 and x and k != 18:
                if (x < 0) == (k < 18):                       # gold quarter with three antlers
                    a, b = abs(x) - 3, (k - (8 if k < 18 else 20)) % 4; c = "coal" if b == 1 and 1 < a < 9 or b == 0 and a in (3, 5, 7) else "gold2"
                else: c = "red" if (k - (7 if k < 18 else 19)) // 2 % 2 else "coal"
            if 1 < k < 5 and abs(x) < 11 and x % 3: c = "coal"  # lettering
            m.v[x, 0, z] = c
    horse = ("..###..", ".#####.", "##.###.", "...###.", "..####.", ".#####.", "##..##.", "...##..", "..##...", "..#.#..", "..#..#.")
    for k in range(15):
        w = 5 if k < 10 else 5 - (k - 9) * .8
        for x in range(-5, 6):
            if abs(x) <= w: m.v[x, 1, top - 10 - k] = "gold2" if abs(x) <= w - 1 and 0 < k < 14 else "gold"
    for k, row in enumerate(horse):
        for x, ch in enumerate(row):
            if ch == "#": m.v[x - 3, 2, top - 11 - k] = "coal"
    return m
def a_scholar():     # cap on two books, with the diploma
    h = 12; m = plinth(h); m.box(-7, -7, h, 5, 4, h + 3, "d2"); m.box(-6, -7, h + 1, 6, 5, h + 2, "paper"); m.box(-7, -6, h + 3, 5, 4, h + 6, "hot"); m.box(-6, -6, h + 4, 6, 5, h + 5, "paper")
    m.rot([4.8, 4.8, 4.8, 4.8], "body2", -1, -1, h + 6); m.box(-10, -10, h + 10, 8, 8, h + 11, "body"); m.box(-2, -2, h + 11, 0, 0, h + 12, "gold")
    for k in range(9): m.v[-1 + k, -1 + k // 9, h + 11] = "gold"
    m.box(8, -1, h + 4, 9, 0, h + 12, "gold"); m.box(8, -2, h + 2, 10, 1, h + 5, "gold")
    for x in range(-8, 8):
        for a in (0, 1):
            for b in (0, 1): m.v[x, 6 + a, h + b] = "hot" if x in (-1, 0) else "paper"
    return m
def a_abitur():
    h = 8; m = plinth(h); m.box(-9, -2, h, 9, 2, h + 1, "rim"); z = h + 1
    for x0, x1, a, b in ((-6, -3, 0, 18), (-8, -6, 13, 16), (-1, 1, 0, 3), (3, 5, 5, 18), (3, 10, 5, 8), (7, 9, 0, 18)): m.box(x0, -1, z + a, x1, 1, z + b, "gold")
    return m
AWARDS = [("dpg", "DPG prize", "physics", a_physics, 3.4), ("dmv", "DMV prize", "mathematics", a_maths, 3.4), ("gdch", "GDCh prize", "chemistry", a_chemistry, 3.4),
          ("porsche", "Ferry-Porsche-Preis", "maths and STEM", a_porsche, 1.9125), ("efellows", "e-fellows", "scholarship", a_scholar, 3.4), ("abitur", "Abitur 1.4", "top grade is 1.0", a_abitur, 3.4)]

# ---------- outside engineering ----------
def bat(m, c, n, g, front, back):
    """Table tennis bat: a tilted disc with normal n and a handle pointing along g."""
    unit = lambda v: [k / math.hypot(*v) for k in v]; n = unit(n); d = sum(a * b for a, b in zip(g, n)); g = unit([a - d * b for a, b in zip(g, n)])
    for x in range(-16, 17):
        for y in range(-16, 17):
            for z in range(-16, 17):
                t = x * n[0] + y * n[1] + z * n[2]; s = x * g[0] + y * g[1] + z * g[2]; w = math.sqrt(max(0, x * x + y * y + z * z - t * t - s * s)); r = math.hypot(s, w); p = c[0] + x, c[1] + y, c[2] + z
                if abs(t) < 1.8 and r < 7.6: m.v[p] = front if t > .5 else "wood" if t > -.5 else back
                elif abs(t) < 1.4 and 7.6 <= s < 14.5 and w < 1.5: m.v[p] = "wood"
def tennis():        # a rally: two bats behind the table, the ball lands after crossing the net
    m = Vox(); m.box(-8, -4, 0, 52, 28, 1, "plate"); m.box(0, 0, 10, 44, 24, 12, "body")
    for y in (0, 11, 23): m.box(0, y, 12, 44, y + 1, 13, "paper")
    for x in (0, 43): m.box(x, 0, 12, x + 1, 24, 13, "paper")
    m.box(22, -2, 12, 23, 26, 16, "ring"); m.box(22, -2, 16, 23, 26, 17, "paper")
    for x in (3, 38):
        for y in (2, 20): m.box(x, y, 1, x + 2, y + 2, 10, "rim")
    bat(m, (-8, 7, 26), (.9, .3, .3), (-.1, .55, -.8), "hot", "dark"); bat(m, (60, 9, 25), (.9, .35, -.1), (.1, .5, -.8), "d0", "hot")
    for x in range(0, 31, 3): m.v[x, 7 + x // 6, round(27 - .0165 * (x - 8) ** 2 + .6)] = "gold"    # flight over the net
    for x in range(36, 54, 3): m.v[x, 7 + x // 6, round(24 - .055 * (x - 47) ** 2)] = "gold"        # and up again after the bounce
    m.ball(33, 13, 15, 2, "gold")
    return m
def chess():         # London System: pawns on c3, d4 and e3, knight on f3 and the bishop (gold) out on f4
    q = 6; m = Vox(); m.box(-2, -2, 0, 8 * q + 2, 8 * q + 2, 2, "wood")
    for i in range(8):
        for j in range(8): m.box(i * q, j * q, 2, i * q + q, j * q + q, 3, "body" if (i + j) % 2 else "rim")
    P = {"p": [1.9, 1.5, .8, .8, 1.5, 1.5], "b": [2.4, 1.9, .8, .8, .8, 1.5, 1.9, 1.5, .8], "k": [2.4, 2.4, 1.5, .8, .8, .8, 1.5, 1.9, 1.9]}
    for j, row in enumerate("......k. pp...ppp ...bpn.. ..pp.... ...P.B.. ..P.PN.. PP...PPP ......K.".split()):
        for i, ch in enumerate(row):
            if ch == ".": continue
            c = "gold" if ch == "B" else "ivory" if ch.isupper() else "night"; x, y, z = i * q + 3, j * q + 3, 3
            if ch in "nN":
                m.rot([2.4, 1.9], c, x, y, z); m.box(x - 1, y - 1, z + 2, x + 1, y + 1, z + 8, c); m.box(x + 1, y - 1, z + 5, x + 3, y + 1, z + 7, c); m.box(x - 1, y - 1, z + 8, x, y + 1, z + 9, c)
            else: m.rot(P[ch.lower()], c, x, y, z)
            if ch in "kK": m.box(x - 1, y, z + 9, x, y + 1, z + 13, c); m.box(x - 2, y, z + 11, x + 1, y + 1, z + 12, c)
    return m
def barbell():
    m = Vox(); m.box(-3, -9, 0, 39, 13, 1, "plate"); m.box(0, 1, 9, 36, 3, 11, "rim")
    for x, R in ((3, 6.6), (5, 8.4), (7, 8.4), (27, 8.4), (29, 8.4), (31, 6.6)):
        for a in range(-9, 10):
            for b in range(-9, 10):
                if 1.2 < math.hypot(a, b) <= R: m.box(x, 2 + a, 10 + b, x + 2, 3 + a, 11 + b, "body" if x in (5, 29) else "dark" if x in (7, 27) else "hot")
    return m
HOBBIES = [("tennis", "Table tennis", "licensed coach, training most weeks", tennis, 2.5), ("chess", "Chess", "", chess, 2.5), ("strength", "Strength training", "", barbell, 3.5)]
