"""Tiny voxel engine: build a model from unit cubes, draw it as isometric SVG."""
import math
from functools import lru_cache

@lru_cache(None)
def mix(a, b, t):
    p = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(p(a), p(b)))

def num(n):
    return f"{n:.1f}".rstrip("0").rstrip(".") if n % 1 else str(int(n))

class Vox:
    def __init__(self):
        self.v = {}        # (x, y, z) -> material
        self.ground = {}   # (x, y) -> height of solid terrain

    def box(self, x0, y0, z0, x1, y1, z1, c):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1): self.v[x, y, z] = c

    def cut(self, x0, y0, z0, x1, y1, z1):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1): self.v.pop((x, y, z), None)

    def rot(self, prof, c, x=0, y=0, z=0):
        """Solid of revolution around (x, y): one radius per level."""
        for k, R in enumerate(prof):
            for a in range(math.floor(x - R), math.ceil(x + R)):
                for b in range(math.floor(y - R), math.ceil(y + R)):
                    if math.hypot(a + .5 - x, b + .5 - y) <= R: self.v[a, b, z + k] = c

    def ball(self, x, y, z, R, c):
        for a in range(math.floor(x - R), math.ceil(x + R)):
            for b in range(math.floor(y - R), math.ceil(y + R)):
                for k in range(math.floor(z - R), math.ceil(z + R)):
                    if math.dist((a + .5, b + .5, k + .5), (x, y, z)) <= R: self.v[a, b, k] = c

    def art(self, rows, x, y, z, key):
        """Pixel art on a wall that faces the viewer; the last row sits at height z."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in key: self.v[x + i, y, z + len(rows) - 1 - j] = key[ch]

    def put(self, o, dx=0, dy=0, dz=0):
        for (x, y, z), c in o.v.items(): self.v[x + dx, y + dy, z + dz] = c

    def svg(self, cx, cy, u, skin, hz=1.0, org=None, clip=None):
        """The model centre, or org if given, lands on (cx, cy). Only visible faces are drawn, back to front."""
        v, gr = self.v, self.ground
        mx, my, mz = org or [(min(a) + max(a) + 1) / 2 for a in zip(*v)]
        q, h, o = u / 2, u * hz, []
        solid = lambda x, y, z: (x, y, z) in v or z < gr.get((x, y), -99)
        for (x, y, z), c in sorted(v.items(), key=lambda k: (sum(k[0]), k[0][2])):
            X = cx + (x - mx - y + my) * u
            if clip and (X + u < clip[0] or X - u > clip[1]): continue
            faces = not solid(x, y + 1, z), not solid(x + 1, y, z), not solid(x, y, z + 1)
            if not any(faces): continue
            Y = cy + (x - mx + y - my) * q - (z - mz) * h; k = skin(c, x, y, z)
            if faces[0]: o.append(f'<path fill="{mix(k, "#05070c", .2)}" d="M{num(X-u)} {num(Y+q)}l{num(u)} {num(q)}v{num(-h)}l{num(-u)} {num(-q)}z"/>')
            if faces[1]: o.append(f'<path fill="{mix(k, "#05070c", .44)}" d="M{num(X+u)} {num(Y+q)}l{num(-u)} {num(q)}v{num(-h)}l{num(u)} {num(-q)}z"/>')
            if faces[2]: o.append(f'<path fill="{k}" d="M{num(X)} {num(Y-h)}l{num(u)} {num(q)}l{num(-u)} {num(q)}l{num(-u)} {num(-q)}z"/>')
        return "".join(o)
