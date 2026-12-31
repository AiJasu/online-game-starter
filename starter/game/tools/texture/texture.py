# Textures for the game: made from code, or finished by code. Needs Windows, Python 3 and numpy, nothing else.
# Every command writes TARGET_color.png, TARGET_normal.png, TARGET_rough.png and one picture to look at,
# build/texture/NAME.png. Look at that picture before you use the texture.
# These first lines are all you need to use it. Do not read the code, except to change a recipe.
#
#   python tools/texture/texture.py COMMAND ... TARGET [SEED]    TARGET = folder and start of the name, e.g. assets/textures/hangar_wall
#
#   cover metal SCAN T     SCAN = folder of a flat painted or rusty metal from tools/get-art.ps1: adds plates, rivets, rust and dirt.
#                          The best way for metal
#   cover concrete SCAN T  more damage on a scanned concrete wall: broken spots, cracks, water stains. Often the scan alone looks better
#   make metal T           all by code: riveted plates with old paint and rust. Also: make concrete, make brick, make planks, make mud
#                          Metal and concrete when no scan fits. Brick, planks and mud only from some distance (over 2 m)
#   tile PICTURE T         any straight photo or picture of a flat surface becomes a tile. Its normal and rough maps are guessed
#   sign FILE.svg T        draws the SVG with Chrome or Edge and ages it as old paper, torn border see-through (use alpha).
#                          Copy sign.svg from this folder and change it. Letters under 25 of 1024 pixels get lost
#
#   SEED     another number = another variant (not for tile)
#   --dx     normal map for Unreal. Without it: OpenGL (Godot, Unity, browser)
#   --clean  sign without age
#
# Paths start at the game folder. Tiles are 1024 x 1024 pixels, those from `make` show 2 m of wall.
# Another look: copy a recipe and change its numbers. It first builds the height in pixels (1 = 2 mm), then color and roughness
# from it, so that dirt lies in the low places. noise has mean 0 and spread 1. rank(x) > 0.8 covers exactly 20 percent.
import os, re, struct, subprocess, sys, tempfile, zlib
import xml.etree.ElementTree as ET
from pathlib import Path
try: import numpy as np
except ImportError: raise SystemExit('numpy is missing. Run, with the same python: python -m pip install -q numpy')

N = 1024
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
FY = (np.fft.fftfreq(N) * N)[:, None]
FX = np.arange(N // 2 + 1)[None, :].astype(float)


# ---- pictures in and out

READ = '''$ErrorActionPreference = 'Stop'; Add-Type -AssemblyName System.Drawing; $out = [Console]::OpenStandardOutput()
foreach ($file in $env:PICTURES -split '\\|') {
    $b = New-Object Drawing.Bitmap $file
    $d = $b.LockBits((New-Object Drawing.Rectangle 0, 0, $b.Width, $b.Height), 'ReadOnly', 'Format32bppArgb')
    $a = New-Object byte[] ($d.Stride * $b.Height)
    [Runtime.InteropServices.Marshal]::Copy($d.Scan0, $a, 0, $a.Length)
    $out.Write([BitConverter]::GetBytes($b.Width), 0, 4); $out.Write([BitConverter]::GetBytes($b.Height), 0, 4); $out.Write($a, 0, $a.Length)
}'''


def read(*files):
    """Pictures (jpg, png, bmp) -> height x width x 4 (red, green, blue, alpha), 0..1. Windows itself decodes them."""
    for f in files:
        if not Path(f).is_file(): raise SystemExit(f'FAILED: there is no file {f}')
    p = subprocess.run(['powershell', '-NoProfile', '-Command', READ], env={**os.environ, 'PICTURES': '|'.join(str(Path(f).resolve()) for f in files)}, capture_output=True)
    if p.returncode: raise SystemExit(f'FAILED: cannot read {", ".join(map(str, files))}. It must be jpg, png or bmp')
    out, at = [], 0
    for _ in files:
        w, h = struct.unpack_from('<ii', p.stdout, at)
        a = np.frombuffer(p.stdout, np.uint8, w * h * 4, at + 8).reshape(h, w, 4)
        out.append(a[..., [2, 1, 0, 3]].astype(np.float32) / 255)
        at += 8 + w * h * 4
    return out


def png(path, a):
    a = np.clip(np.asarray(a) * 255 + 0.5, 0, 255).astype(np.uint8)
    a = a[..., None] if a.ndim == 2 else a
    h, w, c = a.shape
    d = np.concatenate([a[:1], a[1:] - a[:-1]]).reshape(h, -1)       # "up" filter: much smaller files
    raw = np.concatenate([np.full((h, 1), 2, np.uint8), d], 1).tobytes()
    chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    head = struct.pack('>IIBBBBB', w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', head) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def sample(a, x, y):
    """Read the picture at any places (px), soft between the pixels, wraps at the border."""
    h, w = a.shape[:2]
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    if a.ndim == 3: fx, fy = fx[..., None], fy[..., None]
    x0, y0, x1, y1 = x0 % w, y0 % h, (x0 + 1) % w, (y0 + 1) % h
    return ((a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y1, x0] * (1 - fx) + a[y1, x1] * fx) * fy).astype(np.float32)


def shrink(a, k):
    h, w = a.shape[0] // k, a.shape[1] // k
    return a[:h * k, :w * k].reshape(h, k, w, k, -1).mean((1, 3))


def fit(a, size):
    """Any size -> size x size."""
    k = min(a.shape[:2]) // size
    if k > 1: a = shrink(a, k)
    if a.shape[:2] == (size, size): return a
    at = lambda n: (np.arange(size) + 0.5) * n / size - 0.5
    return sample(a, at(a.shape[1])[None, :], at(a.shape[0])[:, None])


def look(c, n, ro, tiles=2, cam=1.0, W=840, H=600):
    """A flat wall of 2 x 2 tiles seen from slightly to the side, one low warm light from the left and a little sky."""
    w, h = W * 2, H * 2
    eye = np.array([1.05, 0.0, 2.75]) * cam
    f = np.array([0.22, 0.0, 0.0]) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    fov = np.tan(np.radians(27))
    sx, sy = ((np.arange(w) + 0.5) / w * 2 - 1) * fov * W / H, (1 - (np.arange(h) + 0.5) / h * 2) * fov
    d = f + sx[None, :, None] * r + sy[:, None, None] * np.cross(r, f)
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    p = eye - d * (eye[2] / d[..., 2:])
    u, v = p[..., 0] / 4 + 0.5, 0.5 - p[..., 1] / 4
    on = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    c, n, ro = [sample(a, u * tiles * a.shape[1] - 0.5, v * tiles * a.shape[0] - 0.5) for a in (c, n, ro)]
    c, ro = c ** 2.2, np.clip(ro, 0.08, 1)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    l = np.array([-5.6, 2.6, 2.5]) * cam - p
    far = np.linalg.norm(l, axis=2, keepdims=True)
    l /= far
    m = l - d; m /= np.linalg.norm(m, axis=2, keepdims=True)
    nl, nv, nm = [np.clip((n * q).sum(2), 1e-3, 1) for q in (l, -d, m)]
    a2, k = ro ** 4, (ro + 1) ** 2 / 8
    shine = a2 / (np.pi * (nm ** 2 * (a2 - 1) + 1) ** 2) / ((nl * (1 - k) + k) * (nv * (1 - k) + k)) / 4
    F = 0.04 + 0.96 * (1 - np.clip((-d * m).sum(2), 0, 1)) ** 5
    e = (c / np.pi * (1 - F[..., None]) + (shine * F)[..., None]) * nl[..., None] * np.array([1.0, 0.94, 0.85]) * 104 * cam ** 2 / far ** 2
    e = 0.85 * (e + c * np.array([0.50, 0.57, 0.68]) * (0.6 + 0.25 * n[..., 1:2] + 0.25 * n[..., 2:]))
    e = np.where(on[..., None], e * (2.51 * e + 0.03) / (e * (2.43 * e + 0.59) + 0.14), 0.012)
    return np.clip(shrink(e, 2), 0, 1) ** (1 / 2.2)


# ---- building blocks. All of them wrap, so every picture tiles

def noise(seed, lo=1, hi=512, beta=1.0, sx=1.0, sy=1.0):
    """lo..hi = waves per picture (lo=4: blobs of a quarter picture). beta 0.5 gritty, 1 natural, 2 soft.
    sx=30 draws it out sideways, sy=30 downwards."""
    r = np.hypot(FX * sx, FY * sy)
    r[0, 0] = 1
    a = r ** -beta / (1 + (lo / r) ** 6) / (1 + (r / hi) ** 6)
    a[0, 0] = 0
    x = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N))) * a, (N, N))
    return ((x - x.mean()) / x.std()).astype(np.float32)


def blur(x, s):
    return np.fft.irfft2(np.fft.rfft2(x) * np.exp(-2 * (np.pi * s / N) ** 2 * (FX ** 2 + FY ** 2)), (N, N)).astype(np.float32)


def rank(x):
    """Same picture, but the values spread evenly over 0..1."""
    out = np.empty(x.size, np.float32)
    out[np.argsort(x, axis=None)] = np.linspace(0, 1, x.size)
    return out.reshape(x.shape)


def step(x, a, b):
    """0 below a, 1 above b, soft in between (a > b turns it round)."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def warp(x, dx, dy): return sample(x, X + dx, Y + dy)
def light(c): return c @ np.array([0.2126, 0.7152, 0.0722], np.float32)
def rgb(s): return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def away(a, b): return (a - b + N / 2) % N - N / 2                  # distance, the short way round


def mix(a, b, t):
    t = np.asarray(t, np.float32)[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def tint(c, color, t):
    """Multiply by a color where t is 1: wet, dirty, burnt."""
    return c * mix(np.ones(3), color, t)


def ramp(t, *stops):
    """Colors 'rrggbb' at even distances, or (position, 'rrggbb') pairs."""
    if isinstance(stops[0], str): stops = list(zip(np.linspace(0, 1, len(stops)), stops))
    c = np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(t, [s[0] for s in stops], c[:, i]) for i in range(3)], -1).astype(np.float32)


def normal(h):
    v = np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2, np.ones_like(h)], 2)
    return v / np.linalg.norm(v, axis=2, keepdims=True)


def low(h, sizes=(3, 9, 28)):
    """How deep a place lies compared with its surroundings, 0..1 (where dirt collects)."""
    return np.clip(sum(np.clip(blur(h, k) - h, 0, None) / k ** 0.6 for k in sizes) / 1.6, 0, 1)


def edge(h, size=2.5):
    """Raised edges and tips, 0..1 (where paint and dirt are rubbed off)."""
    d = np.clip(h - blur(h, size), 0, None)
    return np.clip(d / (np.percentile(d, 99.5) + 1e-6), 0, 1)


def cells(seed, n, px=X, py=Y):
    """About n x n irregular cells. Returns distance to the border (px), centre x, centre y."""
    g = np.random.default_rng(seed)
    jx, jy = g.random((n, n)), g.random((n, n))
    size = N / n
    cx, cy = np.floor(px / size).astype(int), np.floor(py / size).astype(int)
    f1 = np.full(px.shape, 1e9, np.float32)
    f2, ident = f1.copy(), np.zeros(px.shape, int)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            ix, iy = (cx + ox) % n, (cy + oy) % n
            d = np.hypot((cx + ox + jx[iy, ix]) * size - px, (cy + oy + jy[iy, ix]) * size - py)
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            ident = np.where(near, iy * n + ix, ident)
            f1 = np.where(near, d, f1)
    return (f2 - f1) / 2, ((np.arange(n) + jx) * size).ravel()[ident], ((np.arange(n)[:, None] + jy) * size).ravel()[ident]


def flakes(seed, n, field, rough=3.0):
    """Broken, angular version of a smooth field (paint and plaster come off in pieces, not in blobs)."""
    _, mx, my = cells(seed, n, X + rough * noise(seed + 1, 20, 130), Y + rough * noise(seed + 2, 20, 130))
    return field[my.astype(int) % N, mx.astype(int) % N]


def pieces(seed, rows, least, most, jitter=0.25, px=X, py=Y, row_jitter=0.0):
    """Rows of bricks or boards with random lengths. Returns number, u, v, width, height, count (u, v = px from the corner)."""
    g = np.random.default_rng(seed)
    hs = 1 + row_jitter * g.uniform(-1, 1, rows)
    ry = np.concatenate([[0], np.cumsum(hs / hs.sum() * N)])
    y = np.mod(py, N)
    row = np.clip(np.searchsorted(ry, y, side='right') - 1, 0, rows - 1)
    starts, widths, shift = [], [], g.uniform(0, N, rows)
    for r in range(rows):
        w = 1 + jitter * g.uniform(-1, 1, g.integers(least, most + 1))
        w = w / w.sum() * N
        starts.append(r * N + np.concatenate([[0], np.cumsum(w)[:-1]]))
        widths.append(w)
        if r and least > 3: shift[r] = shift[r - 1] + w[0] * g.uniform(0.42, 0.58)     # half a brick against the row above
    starts, widths = np.concatenate(starts), np.concatenate(widths)
    key = np.mod(px - shift[row], N) * 0.999999 + row * N
    i = np.searchsorted(starts, key, side='right') - 1
    return i, key - starts[i], y - ry[row], widths[i], np.diff(ry)[row], len(starts)


def inside(u, v, w, h, gap, r):
    """Distance in px from the rounded border of a piece, positive inside."""
    qx, qy = np.abs(u - w / 2) - (w / 2 - gap - r), np.abs(v - h / 2) - (h / 2 - gap - r)
    return r - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)


def lines(seed, count, length, wander, width, angle=None, spread=0.3, branch=0.0):
    """Cracks and scratches: thin wandering lines, 0..1. angle in radians (0 = sideways), None = any."""
    g = np.random.default_rng(seed)
    out = np.zeros(N * N, np.float32)
    todo = [(g.uniform(0, N), g.uniform(0, N), g.uniform(0, 7) if angle is None else g.normal(angle, spread),
             length * g.uniform(0.3, 1), width * g.uniform(0.6, 1.2)) for _ in range(count)]
    while todo:
        x, y, a, l, w = todo.pop()
        k = max(int(l / 0.6), 4)
        turn = np.cumsum(g.normal(0, wander, k)) + wander * 6 * np.repeat(g.normal(0, 1, k // 12 + 1), 12)[:k]
        xs, ys = x + np.cumsum(np.cos(a + turn)) * 0.6, y + np.cumsum(np.sin(a + turn)) * 0.6
        fade = np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1]) / (k * 0.3))
        ix, iy = np.round(xs).astype(int), np.round(ys).astype(int)
        m = int(np.ceil(w * 2))
        for oy in range(-m, m + 1):
            for ox in range(-m, m + 1):
                d = (ix + ox - xs) ** 2 + (iy + oy - ys) ** 2
                np.maximum.at(out, ((iy + oy) % N) * N + (ix + ox) % N, np.exp(-d / (2 * (w * (0.4 + 0.6 * fade)) ** 2)) * fade ** 0.5)
        if branch and l > 40:
            for j in g.integers(k // 8, k, g.poisson(branch * l / 100)):
                todo.append((xs[j], ys[j], a + turn[j] + g.choice([-1, 1]) * g.uniform(0.5, 1.2), l * g.uniform(0.15, 0.5), w * 0.75))
    return out.reshape(N, N)


def runs(source, length, seed=0, wobble=2.0):
    """Stains running down from a source, `length` px long on average, different in every column."""
    keep = np.exp(-1 / (length * np.exp(0.6 * noise(seed, 30, 400, 0.6, sy=40)))).astype(np.float32)
    row, out = np.zeros(N, np.float32), np.zeros((N, N), np.float32)
    for y in range(2 * N):                           # twice round, so it wraps
        row = np.maximum(source[y % N], row * keep[y % N])
        out[y % N] = row
    return warp(out, wobble * noise(seed + 1, 4, 60, 1.2), 0)


def stones(seed, count, small, big, power=2.2, flat=0.6, sink=0.35, ground=None, mask=None):
    """Scattered broken stones. Returns their top height (-99 where none), a random number and the height above the ground."""
    g = np.random.default_rng(seed)
    top, tone, up = np.full((N, N), -99, np.float32), np.zeros((N, N), np.float32), np.zeros((N, N), np.float32)
    for r in np.sort(np.clip(small * (1 - g.random(count)) ** (-1 / power), small, big)):
        cx, cy = g.uniform(0, N, 2)
        if mask is not None and g.random() > mask[int(cy), int(cx)]: continue
        m = int(r * 1.5) + 1
        iy, ix = np.arange(int(cy) - m, int(cy) + m + 2), np.arange(int(cx) - m, int(cx) + m + 2)
        a, squash = g.uniform(0, 7), g.uniform(0.6, 0.95)
        dx, dy = (ix[None, :] - cx) / r, (iy[:, None] - cy) / r
        p, q = dx * np.cos(a) + dy * np.sin(a), (dy * np.cos(a) - dx * np.sin(a)) / squash
        th, lean = np.arange(9) * 2 * np.pi / 9 + g.uniform(-0.35, 0.35, 9), g.uniform(0.35, 1.2, 9)
        z = g.uniform(0.75, 1.0) + 0 * p
        for t, le in zip(th, lean):                  # a stone = a block cut by random planes
            z = np.minimum(z, (g.uniform(0.8, 1.05) - p * np.cos(t) - q * np.sin(t)) / le)
        z = 0.6 * z + 0.4 * np.sqrt(np.clip(1.15 - p * p - q * q, 0, 1)) - sink
        h = z * r * flat + ground[int(cy), int(cx)]
        w = np.ix_(iy % N, ix % N)
        hit = (z > 0) & (h > top[w])
        top[w] = np.where(hit, h, top[w])
        tone[w] = np.where(hit, g.random(), tone[w])
        up[w] = np.where(hit, z * r * flat, up[w])
    return top, tone, up


def dents(seed, count, small, big, power=1.8, mask=None):
    """Round holes (air bubbles in concrete, pits). Returns the depth in px."""
    g = np.random.default_rng(seed)
    out = np.zeros((N, N), np.float32)
    for r in np.clip(small * (1 - g.random(count)) ** (-1 / power), small, big):
        cx, cy = g.uniform(0, N, 2)
        if mask is not None and g.random() > mask[int(cy), int(cx)]: continue
        m = int(r * 1.6) + 2
        iy, ix = np.arange(int(cy) - m, int(cy) + m + 1), np.arange(int(cx) - m, int(cx) + m + 1)
        a, sq = g.uniform(0, 7), g.uniform(0.65, 1)
        dx, dy = ix[None, :] - cx, iy[:, None] - cy
        d = np.hypot(dx * np.cos(a) + dy * np.sin(a), (dy * np.cos(a) - dx * np.sin(a)) / sq) / r
        w = np.ix_(iy % N, ix % N)
        out[w] = np.maximum(out[w], step(d, 1.15, 0.45) * min(r, 5) * 0.8)
    return out


def rivets(points, r):
    """Round heads at the given (x, y). Returns height in px and distance to the nearest one in px."""
    d = np.full((N, N), 1e9, np.float32)
    for x, y in points: d = np.minimum(d, np.hypot(away(X, x), away(Y, y)))
    return np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * r * 0.5, d


# ---- metal

def plates():
    """Riveted plates, one long joint every metre, cross joints shifted. Returns height, distance to joint and to rivet, lower row."""
    row = Y >= N / 2
    along, across = (Y + 256) % 512 - 256, away(X, np.where(row, 768, 256))
    seam = np.minimum(np.abs(along), np.abs(across))
    points = [(x + 32, y + o) for x in range(0, N, 64) for y in (0, 512) for o in (-22, 22)]
    points += [(x + o, y + yy) for x, y in ((256, 0), (768, 512)) for yy in range(86, 448, 64) for o in (-22, 22)]
    dome, dr = rivets(points, 9)
    lap = 2.0 * (along > 0) * step(np.abs(along), 60, 0) + 2.0 * (across > 0) * step(np.abs(across), 60, 0)      # one plate lies on the other
    return lap - 3 * step(seam, 2.2, 0.6) + dome - 0.8 * step(np.abs(dr - 11), 2.5, 0), seam, dr, row


def metal(s):
    h, seam, dr, row = plates()
    h = h + 1.2 * noise(s, 1, 12, 1.6)
    # where the paint has come off: more near joints and rivets
    weak = noise(s + 1, 2, 160, 1.2) + 0.30 * noise(s + 2, 3, 120, 1.0, sy=5)
    weak = weak + 1.5 * step(seam, 40, 0) + 0.5 * step(np.abs(dr - 13), 9, 0) + 0.2 * (dr < 9)
    r = rank(0.6 * flakes(s + 3, 80, weak) + 0.4 * weak + 0.07 * noise(s + 4, 60, 300, 0.6))
    bare = step(r, 0.872, 0.880)
    old = step(rank(blur(bare, 5) + 0.10 * noise(s + 5, 10)), 0.86, 0.97) * bare           # middle of a big bare spot
    scratch = lines(s + 6, 70, 130, 0.01, 0.7, 0.2, 0.7) * step(noise(s + 7, 3, 30), -0.3, 0.8)
    rust_h = 0.9 * noise(s + 8, 40, 500, 0.7) + 0.5 * noise(s + 9, 10, 80)
    blister = step(r, 0.80, 0.868) * (1 - bare)                                             # paint lifts before it breaks
    h = h + np.where(bare > 0.5, 0.35 * rust_h * (0.5 + old), 1.3 + 0.12 * noise(s + 10, 60, 500, 0.6) + 0.9 * blister) - 0.5 * scratch
    # paint, then rust, then dirt
    fade = 0.5 + 0.20 * noise(s + 11, 1, 6, 1.4) + 0.10 * noise(s + 12, 6, 200, 1.1)
    c = ramp(np.clip(fade, 0, 1), '4c5f55', '64776a', '7d8d7c', '9ba591')
    c = c * (1 + 0.022 * noise(s + 13, 80, 512, 0.4) + 0.03 * noise(s + 29, 12, 300, 0.8, sy=12))[..., None]
    c = tint(c, [0.93, 0.97, 1.0], row)
    c = mix(c, rgb('a9ab99'), 0.75 * blister * step(noise(s + 14, 30), -0.5, 1))            # chalky, lifted paint
    t = np.clip(0.45 + 0.20 * rust_h + 0.12 * noise(s + 15, 4, 40), 0, 1)
    rust = ramp(t, '2c1710', '4d2614', '7a3c1a', 'a45a26', 'b97a3f')
    core = ramp(np.clip(t + 0.12 * noise(s + 28, 12, 90, 1.0), 0, 1), '20140f', '3d251b', '573423', '7d4c30')
    source = np.maximum(bare * step(noise(s + 16, 8, 80), -0.2, 1.2), 0.7 * step(dr, 13, 9) * step(noise(s + 17, 6, 30), 0, 1))
    source = np.maximum(source, step(seam, 3, 1) * step(noise(s + 18, 8, 60), 0.2, 1.4))
    stain = np.maximum(runs(source, 45, s + 19), 0.9 * runs(source * step(noise(s + 26, 20, 90, 0.8), 0.6, 1.6), 170, s + 27, 3))
    stain = np.clip(blur(stain, 1.2) * (0.75 + 0.35 * noise(s + 20, 30, 300, 0.7, sy=8)), 0, 1)
    halo = np.clip(blur(bare, 5) * 1.5 + 0.10 * noise(s + 21, 20), 0, 1)
    c = mix(c, c * np.array([0.98, 0.72, 0.47]) + np.array([0.10, 0.03, 0]), 0.85 * stain)
    c = mix(c, rgb('8c5a30'), 0.55 * halo * step(noise(s + 22, 15), -0.8, 1))
    c = mix(c, rgb('9aa09a'), 0.6 * scratch * (1 - bare))
    c = mix(c, mix(rust, core, old), bare)
    dirt = np.clip(low(h, (5, 14)) * 1.2 + 0.5 * step(seam, 14, 0) * step(noise(s + 23, 6, 90), -1, 1), 0, 1)
    c = mix(c, rgb('241c17'), 0.75 * dirt)
    c = mix(c, c * 1.30 + 0.05, 0.6 * edge(blur(h, 0.8)) * (1 - bare))
    c = mix(c, c * 1.15 + 0.04, step(dr, 7, 2) * 0.8)
    grime = step(noise(s + 24, 2, 60, 1.1, sy=3), 0.2, 2.2)
    c = mix(c, rgb('4a4338'), 0.35 * grime)
    ro = 0.46 + 0.05 * noise(s + 25, 5, 200) + 0.22 * stain + 0.15 * grime + 0.2 * dirt + 0.15 * blister
    return c, normal(h), np.where(bare > 0.5, 0.88 + 0.05 * rust_h, ro)


def cover_metal(s, c, n, ro):
    h, seam, dr, _ = plates()
    source = np.maximum(0.8 * step(dr, 13, 9) * step(noise(s + 17, 6, 30), -0.2, 1), step(seam, 3, 1) * step(noise(s + 18, 8, 60), 0.2, 1.4))
    stain = np.clip(blur(runs(source, 70, s + 19), 1.2) * (0.8 + 0.35 * noise(s + 20, 30, 300, 0.7, sy=8)), 0, 1)
    c = mix(c, c * np.array([0.92, 0.70, 0.50]) + np.array([0.09, 0.03, 0]), 0.75 * stain)
    near = step(seam, 34, 0) * step(noise(s + 1, 8, 90, 1.1), -0.8, 1.2)
    c = mix(c, ramp(np.clip(0.5 + 0.2 * noise(s + 8, 30, 400, 0.7), 0, 1), '2c1710', '6b3a22', '9a5a30'), 0.75 * near)
    c = mix(c, c * 1.18 + 0.05, step(dr, 7, 2) * 0.8)
    dirt = np.clip(low(h, (5, 14)) * 1.2 + 0.5 * step(seam, 14, 0), 0, 1)
    return mix(c, rgb('241c17'), 0.75 * dirt), add(n, normal(h + 0.8 * noise(s, 1, 10, 1.6))), np.clip(ro + 0.15 * stain + 0.15 * dirt, 0, 1)


# ---- concrete

def broken(s, weak, much):
    """Broken spots with gravel inside. Returns deep, shallow (only the smooth skin is gone), height inside, stones 0..1, their tone."""
    r = rank(0.45 * flakes(s + 11, 34, weak, 5) + 0.55 * weak + 0.03 * noise(s + 33, 30, 120, 1.0))
    bed = -5.5 + 1.6 * noise(s + 12, 12, 200, 0.9)
    top, tone, _ = stones(s + 13, 7000, 3.0, 15, 2.2, 0.45, 0.25, ground=bed)
    return step(r, 1 - much, 1.008 - much), step(r, 0.978 - much, 0.986 - much), np.maximum(bed, top), step(top - bed, -0.3, 0.6), tone


def cracks(s):
    crack = lines(s + 15, 4, 640, 0.045, 0.65, 1.3, 0.5, branch=0.35)
    return warp(crack, 1.1 * noise(s + 35, 30, 150, 0.8), 1.1 * noise(s + 36, 30, 150, 0.8))    # jagged, not drawn


def concrete(s):
    # five wide form boards, tiny steps, wood grain pressed in
    i, _, v, _, hh, n = pieces(s, 5, 1, 1, py=Y + 1.0 * noise(s + 1, 2, 20, 1.5), row_jitter=0.12)
    g = np.random.default_rng(s)
    joint = np.minimum(v, hh - v)
    grain = noise(s + 2, 12, 400, 0.8, sx=25)
    h = g.uniform(-0.9, 0.9, n)[i] + 0.16 * grain * step(noise(s + 3, 2, 12), -0.6, 1.4) + 0.9 * noise(s + 4, 1, 30, 1.5)
    h = h + 1.1 * step(joint, 2.2, 0) * step(noise(s + 5, 6, 80, 1, sy=.2), -0.6, 0.9)      # thin fin where cement leaked
    h = h + 0.20 * noise(s + 6, 80, 512, 0.4) * step(noise(s + 37, 3, 60, 1.1), -1.0, 1.2)
    _, dt = rivets([(256, 210), (768, 210), (256, 715), (768, 715)], 10)
    h = h - 7 * step(dt, 12, 9)
    holes = dents(s + 7, 900, 1.0, 7, 1.7, mask=step(noise(s + 8, 3, 30), -0.8, 1.6))
    deep, shallow, gravel, stone, tone = broken(s, noise(s + 9, 2, 60, 1.35) + 0.9 * step(joint, 25, 0), 0.038)
    h = h - holes * (1 - shallow) - shallow * (1.1 + 0.55 * noise(s + 14, 40, 400, 0.6))
    crack, hair = cracks(s), lines(s + 16, 14, 200, 0.07, 0.6, None, branch=0.6)
    h = h * (1 - deep) + gravel * deep - 4 * crack * (1 - 0.6 * deep) - 1.0 * hair
    # color
    t = 0.5 + 0.15 * noise(s + 17, 1, 8, 1.3) + 0.10 * noise(s + 18, 8, 120, 1.0) + 0.05 * g.normal(0, 1, n)[i]
    c = tint(ramp(np.clip(t, 0, 1), '7b7a77', '8e8c87', '9e9b94', 'afaca3'), [1.04, 1.0, 0.94], step(noise(s + 19, 2, 12, 1.2), -0.5, 2.0))
    c = c * (1 + 0.022 * noise(s + 20, 100, 512, 0.3) + 0.012 * grain + 0.03 * noise(s + 34, 20, 200, 0.8))[..., None]
    c = mix(c, rgb('b9b6aa'), 0.35 * step(noise(s + 21, 4, 200, 1.0), 0.7, 2.2))             # lime bloom
    rock = ramp(tone, '77756f', '918a82', 'a89e8f', '877a70', 'b3ac9e') * (1 + 0.06 * noise(s + 22, 60, 512, 0.5))[..., None]
    c = mix(c, c * np.array([1.07, 1.03, 0.95]) + 0.02, shallow)
    c = mix(c, mix(rgb('9a9285') * (1 + 0.08 * noise(s + 23, 60, 512, 0.4))[..., None], rock, stone), deep)
    source = np.maximum(step(joint, 3, 0) * step(noise(s + 24, 5, 60, sy=.3), 0.5, 1.6), 0.9 * step(dt, 12, 8))
    source = np.maximum(np.maximum(source, 0.9 * deep * step(noise(s + 25, 6, 50), 0.2, 1.5)), 0.7 * crack)
    wet = np.clip(blur(runs(source, 95, s + 26, 3), 1.5) * (0.8 + 0.4 * noise(s + 27, 20, 200, 0.8, sy=10)), 0, 1)
    c = tint(c, [0.62, 0.60, 0.55], 0.80 * wet)
    c = mix(c, rgb('7a5636'), 0.45 * np.clip(blur(runs(step(dt, 10, 8), 60, s + 28, 3), 2.2), 0, 1))
    c = mix(c, rgb('57544d'), 0.5 * step(noise(s + 29, 1, 40, 1.3), 0.4, 2.6))               # soot
    c = mix(c, rgb('5c6148'), 0.40 * step(noise(s + 30, 2, 100, 1.1) + 1.2 * wet, 1.2, 3.0) * (1 - deep))        # moss
    c = mix(c, rgb('3b3731'), 0.80 * np.clip(low(h, (3, 9)) * (1 - 0.45 * deep) + 0.7 * crack + 0.5 * hair, 0, 1))
    c = mix(c, c * 1.15 + 0.03, 0.7 * edge(blur(h, 1.0), 4))
    return c, normal(h), 0.84 + 0.04 * noise(s + 31, 5, 200) - 0.20 * wet + 0.06 * deep


def boards(n):
    """Rows of the scan where a form board ends: there the whole row leans up or down. Empty for a wall without boards."""
    lean = np.abs(n[..., 1].mean(1) - np.median(n[..., 1].mean(1)))
    found = []
    for y in np.argsort(-lean):
        if lean[y] < max(0.05, 6 * np.median(lean)): break
        if all(abs(away(y, q)) > 40 for q in found): found.append(int(y))
    return found if len(found) <= 10 else []


def cover_concrete(s, c, n, ro):
    joint, dt = np.full((N, N), 999.0), np.full((N, N), 999.0)
    rows = sorted(boards(n))
    if rows:                                         # cast in boards: it leaks at their joints and has holes from the form ties
        joint = np.minimum.reduce([np.abs(away(Y, y)) for y in rows])
        _, dt = rivets([(x, (rows[k] + 58) % N) for x in (256, 768) for k in (0, len(rows) // 2)][:4 if len(rows) > 1 else 2], 10)
    own = c.mean((0, 1)) / rgb('a09c94')             # new surfaces take the tone of the scan
    deep, shallow, gravel, stone, tone = broken(s, noise(s + 9, 2, 60, 1.35) + 0.5 * step(joint, 25, 0), 0.045)
    crack = cracks(s)
    h = (-7 * step(dt, 12, 9) - shallow * 1.4) * (1 - deep) + gravel * deep - 3.5 * crack
    c = mix(c, c * np.array([1.10, 1.06, 0.98]) + 0.02, shallow)
    rock = ramp(tone, '77756f', '918a82', 'a89e8f', '877a70', 'b3ac9e')
    c = mix(c, own * mix(rgb('948d80') * (1 + 0.08 * noise(s + 23, 60, 512, 0.4))[..., None], rock, stone), deep)
    source = np.maximum(step(joint, 3, 0) * step(noise(s + 24, 5, 60, sy=.3), 0.5, 1.6), 0.9 * step(dt, 12, 8))
    source = np.maximum(np.maximum(source, 0.9 * deep * step(noise(s + 25, 6, 50), 0.2, 1.5)), 0.7 * crack)
    wet = np.clip(blur(runs(source, 110, s + 26, 3), 1.5) * (0.8 + 0.4 * noise(s + 27, 20, 200, 0.8, sy=10)), 0, 1)
    c = tint(c, [0.62, 0.60, 0.55], 0.75 * wet)
    c = mix(c, rgb('7a5636'), 0.5 * np.clip(blur(runs(step(dt, 10, 8), 60, s + 28, 3), 2.2), 0, 1))
    c = mix(c, own * rgb('5c6148'), 0.4 * step(noise(s + 30, 2, 100, 1.1) + 1.2 * wet, 1.2, 3.0) * (1 - deep))
    c = mix(c, own * rgb('3b3731'), 0.8 * np.clip(low(h, (3, 9)) * (1 - 0.45 * deep) + 0.7 * crack, 0, 1))
    return c, add(n, normal(h)), np.clip(ro - 0.18 * wet, 0, 1)


# ---- brick, planks, mud

def brick(s):
    px = X + 1.6 * noise(s, 8, 60, 1.2) + 0.8 * noise(s + 1, 60, 400, 0.8)
    py = Y + 1.6 * noise(s + 2, 2, 30, 1.5) + 0.6 * noise(s + 3, 60, 400, 0.8)
    i, u, v, w, hh, n = pieces(s, 26, 8, 9, 0.10, px, py, 0.05)
    g = np.random.default_rng(s)
    pick = lambda lo, hi: g.uniform(lo, hi, n).astype(np.float32)[i]
    wear = np.clip(g.gamma(1.6, 0.35, n), 0.1, 2.2).astype(np.float32)[i]
    d = inside(u, v, w, hh, pick(2.6, 3.8), pick(3, 7))
    d = d - wear * np.clip(1.6 * noise(s + 4, 16, 90, 1.0), 0, 5)                            # eaten edges
    body = 1 - np.exp(-np.clip(d, 0, None) / 2.6)
    tilt = pick(-1, 1) * (u / w - 0.5) * 2.2 + pick(-1, 1) * (v / hh - 0.5) * 1.6
    skin = 0.17 * noise(s + 5, 60, 512, 0.5) + 0.55 * noise(s + 6, 12, 120, 1.1) + 0.25 * noise(s + 7, 20, 400, 0.7, sx=7)
    pits = dents(s + 8, 1100, 0.9, 5, 2.0)
    gone = step(rank(noise(s + 9, 10, 90, 1.2) + 0.9 * (wear - 0.6)), 0.88, 0.91)            # face has flaked off
    chip = lines(s + 26, 70, 60, 0.10, 0.6, None, branch=0.5) * step(noise(s + 27, 6, 30), -0.2, 0.4)     # cracked bricks
    face = 7.2 - 2.5 * chip + pick(-1.3, 1.6) + tilt + skin * (0.6 + 0.5 * wear) - 0.8 * pits - 2.0 * gone * (1 + 0.3 * noise(s + 10, 30, 300, 0.7))
    sand = 0.28 * noise(s + 11, 90, 512, 0.2) + 0.6 * noise(s + 12, 20, 100, 1.1)
    lost = step(rank(noise(s + 13, 4, 30, 1.2)), 0.90, 0.96)                                 # mortar has fallen out
    mortar = 4.2 + sand + 0.5 * noise(s + 14, 3, 20) - 3.2 * lost
    solid = d > 0
    h = np.where(solid, np.maximum(mortar - 1.2, mortar * (1 - body) + face * body), mortar)
    over = step(blur(mortar, 2) + 1.5 * noise(s + 15, 8, 70, 1.3) - 0.9 - blur(h, 1), -0.5, 0.5) * (1 - lost)     # mortar smeared over the edge
    h = np.where(solid, np.maximum(h, h * (1 - over) + (h + 0.6 + 0.6 * sand) * over), h)
    over = np.where(solid, over, 1)
    # color: every brick its own firing, blotches inside it
    kiln = np.clip(g.beta(2.2, 2.2, n), 0, 1).astype(np.float32)[i]
    c = ramp(np.clip(kiln + 0.05 * noise(s + 16, 10, 100), 0, 1),
             (0, '4b3530'), (0.18, '68403a'), (0.38, '824b3e'), (0.55, '945845'), (0.72, 'a2684f'), (0.88, 'ad8063'), (1, 'b0977d'))
    blot = noise(s + 17, 10, 120, 1.0)
    c = c * (1 + 0.10 * blot + 0.055 * noise(s + 18, 80, 512, 0.4) + 0.04 * noise(s + 28, 14, 300, 0.8, sx=6))[..., None]
    c = mix(c, c * 0.45, 0.8 * chip)
    c = tint(c, [0.72, 0.68, 0.72], step(blot + pick(-1.4, 0.9), 0.3, 1.7) * 0.8)            # burnt skin
    c = mix(c, c * np.array([1.12, 1.05, 0.98]) + np.array([0.05, 0.02, 0]), gone * 0.8)
    c = mix(c, c * 1.20 + np.array([0.03, 0.02, 0.01]), 0.8 * edge(blur(h, 0.8), 3.5))
    c = mix(c, ramp(rank(blur(sand, 0.8)), '82796b', '968d7e', 'a69d8d', 'b5ad9d') * (1 + 0.10 * noise(s + 19, 2, 30, 1.2))[..., None], over)
    c = mix(c, rgb('b8a795'), 0.42 * step(noise(s + 20, 6, 300, 0.9) + 0.6 * noise(s + 21, 1, 6), 0.7, 2.4) * solid)     # lime bloom
    dirt = np.clip(low(h, (4, 10)) * 1.1 - 0.12, 0, 1)
    c = mix(c, rgb('3a3028'), 0.70 * dirt)
    c = tint(c, [0.50, 0.49, 0.50], 0.75 * step(noise(s + 22, 1, 60, 1.35) + 0.25 * noise(s + 23, 30, 300, 0.6), 0.3, 2.6))      # soot
    c = mix(c, rgb('4d5233'), 0.55 * step(noise(s + 24, 3, 200, 1.0) + 1.3 * dirt, 1.5, 2.6))                                    # moss
    return c, normal(h), 0.86 + 0.03 * noise(s + 25, 10, 300) + 0.05 * over - 0.10 * step(kiln, 0.3, 0.05)


def planks(s):
    """Boards lying sideways. Turn the texture for upright ones."""
    rows = 12
    i, u, v, w, hh, n = pieces(s, rows, 1, 2, 0.35, py=Y + 0.8 * noise(s, 2, 30, 1.4, sx=2), row_jitter=0.10)
    g = np.random.default_rng(s)
    pick = lambda lo, hi: g.uniform(lo, hi, n).astype(np.float32)[i]
    ox, oy = g.integers(0, N, n)[i], g.integers(0, N, n)[i]                                  # every board reads the noise somewhere else
    at = lambda x: x[(Y.astype(int) + oy) % N, (X.astype(int) + ox) % N]
    # growth rings: distance from the middle of a log that is not quite parallel to the board
    y = v - hh * pick(-0.2, 1.2)
    a, b = 6 * at(noise(s + 1, 1, 4, 1.6, sy=6)), 15 * at(noise(s + 2, 1, 3, 1.7, sy=6))
    ring = np.hypot(y + a, pick(14, 60) + b)
    knot, kd = np.zeros((N, N), np.float32), np.full((N, N), 1e9, np.float32)                # knots push the rings aside
    for _ in range(15):
        kx, ky, kr = g.uniform(0, N), (g.integers(rows) + g.uniform(0.25, 0.75)) * N / rows, g.uniform(4, 9)
        dx, dy = away(X, kx), away(Y, ky)
        same = i == i[int(ky) % N, int(kx) % N]
        q = np.hypot(dx / 1.35, dy) / kr
        knot = np.maximum(knot, np.where(same, step(q, 1.1, 0.9), 0))
        kd = np.where(same, np.minimum(kd, q), kd)
        ring = ring + np.where(same, kr * 3.2 * np.exp(-(dx / (kr * 5)) ** 2 - (dy / (kr * 2.2)) ** 2), 0)
    ring = ring + 0.55 * at(noise(s + 3, 20, 200, 1, sx=16))
    saw = np.mod(ring / pick(5, 9), 1)
    late = step(saw, 0.25, 0.85) * step(saw, 1.0, 0.90)                                      # hard, dark part of a ring
    pores = step(at(noise(s + 17, 110, 512, 0.2, sx=70)), 0.9, 2.4)
    hair = np.maximum(lines(s + 18, 420, 150, 0.006, 0.55, 0, 0.012), 0.8 * lines(s + 19, 40, 420, 0.006, 0.9, 0, 0.01))
    fine, fibre = at(noise(s + 4, 60, 512, 0.35, sx=45)), at(noise(s + 5, 14, 300, 0.7, sx=30))
    split = step(rank(at(noise(s + 6, 16, 200, 1.0, sx=30))), 0.968, 0.988) * (1 - knot) * step(noise(s + 20, 3, 14), 0.0, 1.0)
    d = inside(u, v, w, hh, pick(1.2, 2.6), pick(1.5, 4)) - np.clip(0.9 * noise(s + 7, 8, 90, 1.2, sx=3), 0, 4)
    cup = pick(-1.6, 1.6) * ((v / hh - 0.5) ** 2 * 4 - 0.3)
    top = 7 + pick(-1.2, 1.2) + cup + 0.55 * late + 0.40 * fibre + 0.28 * fine - 0.5 * pores - 1.6 * hair - 2.6 * split + 0.9 * knot \
        + 0.6 * noise(s + 8, 3, 40, 1.2) - 1.3 * step(np.abs(kd - 1.05), 0.16, 0.02)
    points = []                                                                              # nails: two at every board end, and in the middle
    for k in range(n):
        m = i == k
        if not m[::4, ::4].any(): continue
        rowy, left, wide = np.median(np.nonzero(m[::4, ::4])[0]) * 4, X[m][np.argmin(u[m])], float(w[m][0])
        for f in ([14, wide - 14] if wide < 500 else [14, wide * 0.5, wide - 14]):
            for o in (-0.26, 0.26): points.append(((left + f + g.normal(0, 2)) % N, (rowy + o * N / rows + g.normal(0, 2)) % N))
    dome, dn = rivets(points, 3.6)
    h = np.where(d > 0, top * (1 - np.exp(-np.clip(d, 0, None) / 2.0)), 0)
    h = np.where(dn < 3.6, blur(h, 3) - 1.6 + dome * 0.8, h - 1.2 * step(np.abs(dn - 4.2), 1.6, 0))
    # color: grey weathered skin over brown wood
    c = ramp(np.clip(pick(0.0, 1.0) + 0.06 * noise(s + 9, 3, 40), 0, 1), '655c54', '7a7066', '8a7f73', '978b7c', 'a69d90')
    c = tint(tint(c, [1.04, 0.98, 0.90], pick(0, 1)), [0.66, 0.60, 0.54], 0.75 * late)
    c = c * (1 + 0.05 * fibre + 0.075 * fine - 0.22 * pores)[..., None]
    c = mix(c, c * 0.40, 0.75 * hair)
    silver = step(at(noise(s + 10, 3, 200, 1.0, sx=6)), -0.4, 1.6)
    c = mix(c, rgb('a19a8e') * (1 + 0.09 * fine - 0.22 * pores)[..., None], 0.38 * silver * (1 - 0.8 * late) * (1 - hair))
    warm = step(at(noise(s + 11, 3, 120, 1.0, sx=5)), 0.4, 2.0)                               # fresher wood shows
    c = mix(c, rgb('86624a') * (1 + 0.12 * fibre - 0.25 * late)[..., None], 0.35 * warm)
    c = mix(c, mix(rgb('3d2a1e'), rgb('5c3e29'), step(np.mod(kd * 4, 1), 0.2, 0.8)), 0.9 * knot)
    c = mix(c, rgb('32241a'), 0.45 * step(kd, 2.1, 1.0) * (1 - knot))
    c = mix(c, c * 1.20 + 0.03, 0.75 * edge(blur(h, 0.7), 3))
    c = mix(c, rgb('3f362e'), 0.45 * step(np.minimum(u, w - u), 46, 0) * step(noise(s + 12, 8, 200, 0.9, sx=3), -1, 1))
    c = mix(c, rgb('2b2420'), 0.60 * np.clip(blur(runs(step(dn, 5, 4), 20, s + 13), 1.5) + 0.8 * step(dn, 13, 4), 0, 1))     # iron stains
    c = mix(c, ramp(rank(noise(s + 14, 60)), '2e2420', '4a372c', '5f5046'), step(dn, 4, 3.4))
    dirt = np.clip(low(h, (2.5, 7)) * 0.9 + 0.8 * split + step(d, 2.0, -0.5), 0, 1)
    c = mix(c, rgb('1b1511'), 0.88 * dirt)
    c = tint(c, [0.60, 0.58, 0.55], 0.6 * step(noise(s + 15, 1, 80, 1.25), 0.5, 2.4))
    c = mix(c, rgb('5b6047'), 0.40 * step(noise(s + 16, 2, 200, 1.0) + 0.8 * dirt, 1.3, 2.8))                                # moss
    return c, normal(h), 0.80 + 0.05 * fibre - 0.08 * late + 0.06 * silver + 0.1 * dirt


def mud(s):
    """Damp earth with pebbles: wet and smooth in the low places, crumbs and stones on the high ones."""
    ground = 9 * noise(s, 1, 14, 1.6) + 2.6 * noise(s + 1, 8, 60, 1.2)
    ground = ground + 2.4 * (1 - np.abs(noise(s + 2, 18, 120, 1.0))) * step(noise(s + 3, 3, 30), -1, 1)      # lumps with creases
    level = np.quantile(blur(ground, 6), 0.20)
    wet = step(blur(ground, 4) + 1.0 * noise(s + 4, 10, 80), level + 8, level - 3)
    ls, lt, lu = stones(s + 17, 5200, 4.5, 20, 2.0, 0.55, 0.42, ground, np.clip(1 - wet, 0.05, 1))           # lumps of earth
    ground = blur(np.maximum(ground, ls), 1.8)
    crumbs = 0.45 * noise(s + 5, 70, 512, 0.45) + 0.7 * noise(s + 6, 25, 160, 0.9)
    ground = ground * (1 - 0.55 * wet) + level * 0.55 * wet + crumbs * (1 - 0.80 * wet)
    where = np.clip(0.55 + 0.35 * noise(s + 7, 2, 30, 1.2) - 0.35 * wet, 0.05, 1)
    ct, ctone, cup = stones(s + 8, 15000, 1.4, 6.5, 2.1, 0.75, 0.30, ground, np.clip(where * 1.1, 0, 1))
    pt, ptone, pup = stones(s + 9, 3600, 4.0, 26, 2.0, 0.62, 0.34, ground, where)
    lump, h = ct > ground, np.maximum(ground, ct)
    peb, h = pt > h, np.maximum(h, pt)
    settle = step(blur(peb.astype(np.float32), 5), 0.05, 0.6) * (1 - peb)                    # mud rises a little round stones
    h = h + 0.7 * settle + np.where(peb, 0.28 * noise(s + 10, 50, 512, 0.6), 0)
    # color
    t = 0.5 + 0.17 * noise(s + 11, 1, 12, 1.3) + 0.10 * noise(s + 12, 12, 200, 0.9) + 0.05 * crumbs
    c = ramp(np.clip(t + 0.10 * (lt - 0.5) * (lu > 0), 0, 1), '4b3e32', '5f4f40', '73614f', '88755f')
    c = tint(c, [1.03, 0.98, 0.92], step(noise(s + 13, 2, 20, 1.2), -1, 1.5))
    c = c * (1 + 0.05 * noise(s + 18, 60, 512, 0.5) + 0.06 * noise(s + 19, 10, 60, 1.0))[..., None]
    earth = ramp(np.clip(0.5 * ctone + 0.5 * t, 0, 1), '4d3d2f', '62503d', '756049', '87745c')
    grit = ramp(np.mod(ctone * 7.3, 1), '6b645a', '8b8172', '9d917c', '5b5148')
    c = mix(c, np.where((ctone > 0.50)[..., None], grit, earth), lump * step(cup, 0.0, 0.7))
    rock = ramp(ptone, (0, '5d5a55'), (0.2, '777067'), (0.4, '8c8272'), (0.55, '6d5f50'), (0.7, '9b9384'), (0.85, '7d6552'), (1, 'a9a294'))
    rock = rock * (1 + 0.09 * noise(s + 14, 30, 300, 0.8) + 0.05 * noise(s + 15, 100, 512, 0.3))[..., None]
    muddy = np.clip(step(pup, 4.5, 0.5) * 0.9 + 0.55 * step(noise(s + 16, 14, 200, 0.9), 0.1, 1.4), 0, 1)
    c = mix(c, mix(rock, rgb('6a5339') * (1 + 0.08 * crumbs)[..., None], 0.85 * muddy), peb)
    c = tint(c, [0.60, 0.58, 0.57], 0.85 * wet)
    c = mix(c, c * 0.72, 0.8 * settle)
    c = mix(c, rgb('2c221a'), 0.55 * np.clip(low(h, (4, 14)) - 0.06, 0, 1))
    c = mix(c, c * 1.22 + 0.02, 0.6 * edge(h, 3))
    return c, normal(h), np.clip(0.92 - 0.52 * wet * (1 - 0.5 * peb) + 0.03 * crumbs - 0.12 * peb, 0.22, 1)


# ---- pictures from elsewhere

def add(a, b):
    """Two normal maps on top of each other."""
    v = np.stack([a[..., 0] + b[..., 0], a[..., 1] + b[..., 1], a[..., 2] * b[..., 2]], 2)
    return v / np.linalg.norm(v, axis=2, keepdims=True)


def guess(c):
    """Normal map and roughness from the brightness: dark = low."""
    g = blur(light(c), 0.7)
    d = g - blur(g, 25)
    deep = 2.4 * min(1, d.std() / 0.05)                              # a calm picture is a smooth surface
    return normal(deep * np.tanh(d / (d.std() + 1e-6))), 0.75 + 0.2 * rank(-d)


def scan(folder):
    """Color, normal (OpenGL) and roughness of a fetched texture. Maps that are missing are guessed."""
    find = lambda kind: next(iter(sorted(p for p in Path(folder).glob('*') if re.search(rf'(^|[_-]){kind}(_\d+k)?\.(jpe?g|png)$', p.name.lower()))), None)
    files = [find(k) for k in (r'(diff\w*|\w*color|albedo)', r'(nor\w*gl|nor(mal)?|nor\w*dx)', r'rough\w*')]
    if not files[0]: raise SystemExit(f'FAILED: no color picture (jpg or png) in {folder}. Fetch one with tools/get-art.ps1')
    got = iter(fit(a[..., :3], N) for a in read(*[f for f in files if f]))
    c, n, ro = [next(got) if f else None for f in files]
    if n is None: n = guess(c)[0]
    else:
        n = n * 2 - 1
        if 'dx' in files[1].name.lower().split('nor')[-1]: n[..., 1] *= -1
    return c, n / np.linalg.norm(n, axis=2, keepdims=True), guess(c)[1] if ro is None else ro[..., 0]


def soft(a, s):
    """Blur of a strip that does not wrap."""
    k = np.exp(-np.arange(-3 * s, 3 * s + 1) ** 2 / (2 * s * s))
    for axis in (0, 1):
        pad = [(0, 0)] * 3
        pad[axis] = (3 * s, 3 * s)
        a = np.apply_along_axis(np.convolve, axis, np.pad(a, pad, mode='symmetric'), k / k.sum(), 'valid')
    return a


def close_seam(a, closed=False, overlap=150, play=160):
    """Make left and right fit: find the width where both sides look most alike, then cut along the least visible line."""
    m, best = a.shape[1], (1e9, 0, 0)
    small = ((a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5)[::3]
    for start in range(0, 61, 4):
        for t in range(m - overlap - start - play, m - overlap - start + 1, 2):
            best = min(best, (float(np.mean((small[:, start:start + overlap] - small[:, start + t:start + t + overlap]) ** 2)), start, t))
    _, start, t = best
    left, right = a[:, start:start + overlap], a[:, start + t:start + t + overlap]
    cost = ((left - right) ** 2).sum(2)
    cost = np.concatenate([cost + 0.3 * cost.mean() * np.abs(np.linspace(-1, 1, overlap)) ** 4] * (3 if closed else 1))
    for y in range(1, len(cost)):
        p = np.pad(cost[y - 1], 1, constant_values=1e9)
        cost[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    path = np.empty(len(cost), int)
    path[-1] = int(np.argmin(cost[-1, 6:-6])) + 6
    for y in range(len(cost) - 2, -1, -1):
        lo = max(path[y + 1] - 1, 4)
        path[y] = lo + int(np.argmin(cost[y, lo:min(path[y + 1] + 2, overlap - 4)]))
    path = path[len(a) if closed else 0:][:len(a)]
    w = 1 / (1 + np.exp(-(np.arange(overlap)[None] - path[:, None]) / 1.2))[..., None]
    slow_l, slow_r = soft(left, 20), soft(right, 20)                 # color changes slowly, only the detail is cut hard
    ease = step(np.linspace(0, 1, overlap), 0, 1)[None, :, None]
    out = a[:, start:start + t].copy()
    out[:, :overlap] = slow_r * (1 - ease) + slow_l * ease + (right - slow_r) * (1 - w) + (left - slow_l) * w
    return np.clip(out, 0, 1)


def tile(picture):
    c = read(picture)[0][..., :3]
    h, w = c.shape[:2]
    m = min(h, w)
    if m < 500: print(f'NOTE: only {w} x {h} pixels, the tile will be blurred')
    c = fit(c[(h - m) // 2:, (w - m) // 2:][:m, :m], int(np.clip(m, 700, 1200)))
    c = close_seam(close_seam(c).transpose(1, 0, 2), closed=True).transpose(1, 0, 2)
    c = fit(c, N)
    slow = blur(light(c), 130)                                       # takes out slow changes of light
    c = np.clip(c * ((slow.mean() / slow) ** 0.7)[..., None], 0, 1)
    return c, *guess(c)


# ---- signs

BROWSERS = [Path(os.environ.get(v, 'C:/')) / p for p in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')
            for v in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')]


def draw(svg):
    """SVG -> color and alpha, longest side 1024 px."""
    try: top = ET.parse(svg).getroot()
    except (OSError, ET.ParseError) as e: raise SystemExit(f'FAILED: cannot read {svg}: {e}')
    box = [float(x) for x in re.findall(r'[\d.-]+', top.get('viewBox', ''))] or [0, 0] + [float(re.match(r'[\d.]+', top.get(k, '100'))[0]) for k in ('width', 'height')]
    if top.tag != '{http://www.w3.org/2000/svg}svg' or len(box) != 4 or min(box[2:]) * 20 < max(box[2:]) or min(box[2:]) <= 0:
        raise SystemExit('FAILED: the first line needs <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 WIDTH HEIGHT">, not longer than 20 to 1')
    w, h = [round(q / max(box[2:]) * N / 4) * 8 for q in box[2:]]    # drawn at double size
    exe = next((b for b in BROWSERS if b.exists()), None)
    if not exe: raise SystemExit('FAILED: neither Chrome nor Edge found')
    with tempfile.TemporaryDirectory(prefix='sign-', ignore_cleanup_errors=True) as t:
        page, shot = Path(t) / 'page.html', Path(t) / 'shot.png'
        page.write_text(f'<body style="margin:0"><img src="{Path(svg).resolve().as_uri()}" style="display:block;width:{w}px;height:{h}px">', 'utf-8')
        # do-not-de-elevate: started as administrator, Chrome would hand over to a second Chrome and return before the picture is there
        subprocess.run([exe, '--headless=new', '--do-not-de-elevate', f'--user-data-dir={t}/user', '--no-first-run', '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--default-background-color=00000000', f'--window-size={max(w, 600)},{h + 200}', f'--screenshot={shot}', page.as_uri()],
                       check=True, capture_output=True, timeout=60)
        a = read(shot)[0][:h, :w]
    c, a = a[..., :3], a[..., 3]
    if not (a >= 0.9).any(): raise SystemExit('FAILED: the sign is empty or see-through everywhere. Give it a solid background')
    kind = (c * 31).astype(int) @ [1024, 32, 1] - 99999 * (a < 0.9)
    names, count = np.unique(kind[a >= 0.9], return_counts=True)
    paper = c[kind == names[np.argmax(count)]].mean(0)               # the most common color is the paper
    return shrink(mix(paper, c, a), 2), shrink(a, 2)[..., 0], paper


def age(c, s, paper):
    """Old paper from a clean sign. Returns color, height, roughness, alpha (0 = torn off)."""
    h0, w0 = c.shape[:2]
    cut = lambda a: a[:h0, :w0]
    x, y = cut(X), cut(Y)
    n = lambda k, *a, **b: cut(noise(s + k, *a, **b))
    # two folds and wrinkles
    crease, bend = np.zeros((h0, w0), np.float32), np.zeros((h0, w0), np.float32)
    for k, axis, size in (1, x, w0), (2, y, h0):
        d = axis - size / 2 + 1.5 * n(k, 3, 60, 1.3)
        crease = np.maximum(crease, step(np.abs(d), 2.2, 0.3) * step(n(3, 8, 120), -1.6, 0.3))
        bend += 5 * np.exp(-np.abs(d) / 26)
    d = cells(s + 5, 7, X + 26 * noise(s + 6, 2, 20, 1.4), Y + 26 * noise(s + 7, 2, 20, 1.4))[0]
    fine = cut(step(d, 1.6, 0.2) * step(noise(s + 8, 2, 14), 0.0, 1.2))
    height = bend + 4 * n(9, 1, 8, 1.9) + 1.5 * cut(np.clip(d, 0, 40) / 40) + 0.10 * n(10, 60, 512, 0.4) - 0.8 * fine - 1.3 * crease
    # ink: rubbed off on folds, thin in patches, dots of bare paper
    ink = np.clip(np.abs(c - paper).sum(2) * 1.4, 0, 1)
    worn = np.clip(0.9 * crease + 0.6 * fine + step(n(11, 6, 300, 0.8), 1.2, 2.2) * 0.8 + 0.22 * step(n(12, 100, 512, 0.3), 0.3, 1.5), 0, 1)
    c = mix(c, paper * 0.72 + 0.26, worn * (0.30 + 0.5 * ink))
    c = c * (0.88 + 0.12 * ink)[..., None] + 0.05 * ink[..., None]                            # faded blacks
    # yellowing, water marks with a dark rim, drips
    rim = np.minimum(np.minimum(x, w0 - x), np.minimum(y, h0 - y))
    c = tint(c, [0.80, 0.71, 0.54], np.clip(0.75 * np.exp(-rim / 45) * (1 + 0.4 * n(13, 4, 60)) + 0.12 * n(14, 2, 60, 1.2), 0, 1))
    pool = n(15, 2, 40, 1.9)
    c = tint(c, [0.92, 0.86, 0.75], 0.7 * step(pool, 1.35, 1.45))
    c = tint(c, [0.80, 0.70, 0.56], 0.5 * step(np.abs(pool - 1.4), 0.07, 0.0))
    c = tint(c, [0.62, 0.50, 0.38], 0.55 * cut(runs(step(noise(s + 16, 10, 90), 2.0, 2.6), 90, s + 17, 3)))
    c = mix(c, rgb('40372b'), 0.35 * step(n(18, 3, 300, 0.9), 1.0, 2.6))
    c = mix(c, c * 0.55, 0.5 * np.maximum(cut(blur(np.pad(crease, ((0, N - h0), (0, N - w0))), 1.6)) * 0.8, 0.6 * fine))
    c = c * (1 + 0.03 * n(19, 60, 512, 0.4))[..., None]
    # torn border: straight paper edge, eaten corners
    corner = np.minimum(np.hypot(np.minimum(x, w0 - x), np.minimum(y, h0 - y)), 200)
    bite = rim - 3 - np.clip(2.5 * n(20, 6, 60, 1.1) - 1.5, 0, 9) - 40 * np.exp(-corner / 16) * step(n(21, 1, 4), -0.6, 0.9) \
        - 38 * step(n(22, 2, 25, 1.3), 1.55, 2.3) + n(23, 30, 300, 0.7)
    alpha = step(bite, 0, 1.4)
    c = mix(c, rgb('e6dcc0'), 0.75 * step(bite, 5, 1.5) * step(n(24, 8, 90), -0.6, 0.6))      # white torn fibre
    return c, height + 1.5 * alpha, 0.80 + 0.05 * n(25, 5, 200) - 0.12 * ink * (1 - worn), alpha


def sign(svg, s, clean):
    """Returns color with alpha, normal, roughness and the picture of it on a plain wall."""
    c, shape, paper = draw(svg)
    h, ro, a = np.zeros(shape.shape, np.float32), np.full(shape.shape, 0.5, np.float32), shape
    if not clean:
        c, h, ro, a = age(c, s, paper)
        a = a * shape
    spot = np.s_[N - len(h) // 2:N - len(h) // 2 + len(h), N - 60 - h.shape[1] // 2:N - 60 - h.shape[1] // 2 + h.shape[1]]
    grain = np.tile(noise(5, 2, 400, 1.0), (2, 2))
    wc, wr, wa, wh = (0.5 + 0.03 * grain)[..., None] * np.ones(3), np.full(grain.shape, 0.9), np.zeros(grain.shape), 0.6 * grain
    wa[spot] = a
    shade = (np.roll(wa, (4, 5), (0, 1)) + np.roll(wa, (2, 3), (0, 1))) / 2 * (1 - wa)
    wc = wc * (1 - 0.35 * shade)[..., None]
    wc[spot], wr[spot], wh[spot] = mix(wc[spot], c, a), wr[spot] * (1 - a) + ro * a, wh[spot] * (1 - a) + h * a
    return np.dstack([c, a]), normal(h), ro, look(wc, normal(wh), wr, tiles=1, cam=0.74)


MAKE = {'metal': metal, 'concrete': concrete, 'brick': brick, 'planks': planks, 'mud': mud}
COVER = {'metal': cover_metal, 'concrete': cover_concrete}


def main():
    root = Path(__file__).resolve().parents[2]
    os.chdir(root)
    flags = [a for a in sys.argv[1:] if a.startswith('--')]
    what, *rest = [a for a in sys.argv[1:] if not a.startswith('--')] or ['']
    seed = int(rest.pop()) * 1000 if rest and rest[-1].isdigit() else 1000
    if len(rest) != {'make': 2, 'cover': 3, 'tile': 2, 'sign': 2}.get(what) or set(flags) - {'--dx', '--clean'} \
            or rest[0] not in {'make': MAKE, 'cover': COVER}.get(what, rest):
        raise SystemExit('FAILED: use texture.py make|cover|tile|sign ... TARGET. The commands are listed at the top of this file')
    target, picture = (root / rest[-1]).resolve(), None
    if root not in target.parents: raise SystemExit('FAILED: TARGET must be inside the game folder, for example assets/textures/hangar_wall')
    target = target.relative_to(root)
    if what == 'make': c, n, ro = MAKE[rest[0]](seed)
    if what == 'cover': c, n, ro = COVER[rest[0]](seed, *scan(rest[1]))
    if what == 'tile': c, n, ro = tile(rest[0])
    if what == 'sign': c, n, ro, picture = sign(rest[0], seed, '--clean' in flags)
    png(Path('build/texture') / f'{target.name}.png', look(np.clip(c, 0, 1), n, ro) if picture is None else picture)
    if '--dx' in flags: n = n * [1, -1, 1]
    for name, a in ('color', c), ('normal', n * 0.5 + 0.5), ('rough', ro): png(target.with_name(f'{target.name}_{name}.png'), a)
    print(f'DONE: {target.as_posix()}_color.png, _normal.png ({"DirectX" if "--dx" in flags else "OpenGL"}), _rough.png, {c.shape[1]} x {c.shape[0]}. '
          f'Look at build/texture/{target.name}.png')


if __name__ == '__main__':
    try: main()
    except Exception as fault:                                       # one line, without the name of his Windows account in it
        text, home = f'{type(fault).__name__}: {fault}', str(Path.home())
        for form in (home.replace('\\', '\\\\'), home, home.replace('\\', '/')): text = text.replace(form, '%USERPROFILE%')
        raise SystemExit(f'FAILED: {text}') from None
