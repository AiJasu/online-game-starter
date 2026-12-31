# Building blocks for game sounds: fetch a free recording, cut it, add layers, mix, measure, picture.
# Needs Python 3 and numpy, nothing else. Ready recipes: recipes.py in this folder. Try those first.
# These first lines are all you need to use it. Do not read the code, except to write a recipe of your own.
#
#   python tools/sound/sound.py find WORDS...     good recordings and gun recordings with these words in their line
#   python tools/sound/sound.py find --all WORDS  also about 20,000 more (loads a list of 27 MB once)
#   python tools/sound/sound.py look SOURCE...    fetches them, prints numbers, writes build/sound/look.png
#   python tools/sound/sound.py page TARGET       writes build/sound/listen.html, where he listens and tells you a number.
#                                                 TARGET = a folder, or the start of the names, e.g. assets/sounds/rifle
#
# A SOURCE is dev/273116 or eval/369981 (FSD50K, only clips under CC0), gun/AR-15/D_32 (Free Firearms SFX Library,
# CC0) or a wav file of his own. Everything fetched stays in build/sound, only finished sounds go into the game.
import csv, datetime, json, math, os, struct, sys, time, urllib.parse, urllib.request, wave, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
try: import numpy as np
except ImportError: raise SystemExit('numpy is missing. Run, with the same python: python -m pip install -q numpy')

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
KEEP = ROOT / 'build' / 'sound'
CLIPS = 'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/ccf1acaff12f3f4a4c10052dddafbb6d22152c9b/'
GUNS = 'https://raw.githubusercontent.com/buddingmonkey/FreeFirearmsSFXLibrary/beb2f4041f3d6740fa0aeaf0e71159bd65a78c1b/Master%20Tracks/'
SR = 48000
rng = np.random.default_rng(7)
used = {}


def n(seconds): return int(seconds * SR)
def db(gain): return 10 ** (gain / 20)
def noise(seconds): return rng.standard_normal(n(seconds))
def norm(x, gain=0): return x / (np.max(np.abs(x)) + 1e-12) * db(gain)


# ---- finding and fetching

def rows(name):
    with open(HERE / name, encoding='utf-8') as f:
        return [line.rstrip('\n').split('\t') for line in f if line.strip() and not line.startswith('#')]


def good(): return {r[1]: r for r in rows('good.tsv')}       # what, source, seconds, title, maker, remark
def guns(): return {r[0]: r[1] for r in rows('guns.tsv')}    # GUN/FILE, what it contains


def download(address, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        ask = urllib.request.Request(address, headers={'User-Agent': 'friends-game-art/1.0'})
        with urllib.request.urlopen(ask, timeout=120) as answer: data = answer.read()
        part = path.with_name(f'{path.name}.{os.getpid()}.part')
        part.write_bytes(data)
        part.replace(path)
    return path


def everything():
    """All clips of the large collection that are CC0: {source: (title, maker, text)}."""
    found = {}
    for part in 'dev', 'eval':
        info = json.loads(download(f'{CLIPS}metadata/{part}_clips_info_FSD50K.json', KEEP / f'{part}.json').read_text('utf-8'))
        with open(download(f'{CLIPS}labels/{part}.csv', KEEP / f'{part}.csv'), encoding='utf-8') as f:
            labels = {r[0]: r[1] for r in csv.reader(f)}
        for number, c in info.items():
            if 'publicdomain/zero' in c['license']:
                text = ' '.join([labels.get(number, ''), c['title'], ' '.join(c['tags']), c['description']])
                found[f'{part}/{number}'] = (c['title'], c['uploader'], ' '.join(text.split()))
    return found


def fetch(source):
    """The file of a source on this PC. Remembers where it came from for docs/CREDITS.md."""
    kind, _, name = source.partition('/')
    if kind == 'gun':
        if name not in guns(): raise SystemExit(f'no gun recording called {name}')
        used[source] = ('Ben Jaszczak and others', 'Free Firearms SFX Library, github.com/buddingmonkey/FreeFirearmsSFXLibrary')
        return download(GUNS + urllib.parse.quote(name) + '.wav', KEEP / (source.replace('/', '_') + '.wav'))
    if kind in ('dev', 'eval') and name.isdigit():
        known = good().get(source)
        maker = known[4] if known else everything().get(source, (0, None))[1]
        if not maker: raise SystemExit(f'{source} is not under CC0 or does not exist')
        used[source] = (maker, f'freesound.org/s/{name}, through FSD50K')
        return download(f'{CLIPS}clips/{source}.wav', KEEP / f'{kind}_{name}.wav')
    if not Path(source).exists(): raise SystemExit(f'there is no file {source}')
    return Path(source)


def fetch_all(*sources):
    with ThreadPoolExecutor(8) as pool: got = dict(zip(dict.fromkeys(sources), pool.map(fetch, dict.fromkeys(sources))))
    return [got[s] for s in sources]


def rec(source): return load(fetch(source))


def place(target):
    """TARGET as a path that starts at the game folder. Nothing is ever written outside of it."""
    full = (ROOT / target).resolve()
    if ROOT not in full.parents: raise SystemExit('FAILED: TARGET must be inside the game folder, for example assets/sounds/rifle')
    return full.relative_to(ROOT)


def run(work):
    """Runs a command from the game folder. A fault becomes one line, without the name of his Windows account in it."""
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    os.chdir(ROOT)
    try: work(sys.argv[1:])
    except Exception as fault:
        text, home = f'{type(fault).__name__}: {fault}', str(Path.home())
        for form in (home.replace('\\', '\\\\'), home, home.replace('\\', '/')): text = text.replace(form, '%USERPROFILE%')
        raise SystemExit(f'FAILED: {text}') from None


def credit(what):
    """One line in docs/CREDITS.md for a finished sound and all recordings in it."""
    if not used: return
    makers = ', '.join(sorted({m for m, _ in used.values()}))
    places = '; '.join(sorted({p for _, p in used.values()}))
    page, lock = ROOT / 'docs' / 'CREDITS.md', KEEP / 'credits.lock'
    for _ in range(100):                                     # two recipes at once: one after the other here
        try: lock.mkdir(parents=True); break
        except OSError: time.sleep(0.1)
    try:
        old = [line for line in page.read_text('utf-8').rstrip().split('\n') if not line.startswith(f'| {what} |')]
        page.write_text('\n'.join(old + [f'| {what} | {makers} | {places} | CC0 | {datetime.date.today()} | no |']) + '\n', 'utf-8', newline='\n')
    finally:
        if lock.exists(): lock.rmdir()


# ---- recordings

def load(path):
    """A wav file as mono at 48 kHz."""
    try:
        with wave.open(str(path)) as w:
            ch, width, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
            raw = np.frombuffer(w.readframes(w.getnframes()), np.uint8)
    except (wave.Error, EOFError): raise SystemExit(f'FAILED: {Path(path).name} is not a plain wav file with 16 or 24 bit. mp3, m4a and ogg do not work here') from None
    if not raw.any(): raise SystemExit(f'FAILED: {Path(path).name} is empty or silent')
    if width == 1:
        x = raw.astype(float) - 128
    elif width == 3:
        b = np.zeros((len(raw) // 3, 4), np.uint8)
        b[:, 1:] = raw[:len(raw) // 3 * 3].reshape(-1, 3)
        x = b.reshape(-1).view('<i4').astype(float)
    else:
        x = raw[:len(raw) // width * width].view({2: '<i2', 4: '<i4'}[width]).astype(float)
    x = x[:len(x) // ch * ch].reshape(-1, ch).mean(axis=1)
    if rate != SR:
        spectrum = np.fft.rfft(x)
        size = int(round(len(x) * SR / rate))
        out = np.zeros(size // 2 + 1, complex)
        k = min(len(out), len(spectrum))
        out[:k] = spectrum[:k]
        x = np.fft.irfft(out, size)
    return norm(x)


def events(x, threshold=-26, gap=0.12):
    """Start times in seconds of the separate hits in a recording."""
    hop = n(0.005)
    level = np.array([np.max(np.abs(x[i:i + hop])) for i in range(0, len(x) - hop, hop)])
    loud = level > db(threshold) * level.max()
    starts, quiet = [], 10 ** 9
    for i, on in enumerate(loud):
        if on and quiet * 0.005 >= gap:
            starts.append(i * 0.005)
        quiet = 0 if on else quiet + 1
    return starts


def cut(x, start=0, length=1.0, fade=0.08, lead=0.002):
    """One event out of a recording, with a short fade at the end."""
    y = x[max(0, n(start) - n(lead)):][:n(length)].copy()
    f = min(len(y), n(fade))
    y[-f:] *= np.linspace(1, 0, f) ** 2
    return y


def takes(x, count=8, longest=2.0, threshold=-26, gap=0.12):
    """The separate sounds of a recording, loudest first. With many to choose from it leaves out the very loudest and the weakest."""
    starts = events(x, threshold, gap) + [len(x) / SR]
    parts = [cut(x, a, min(longest, b - a), min(0.06, (b - a) / 4)) for a, b in zip(starts, starts[1:])]
    parts = [p for p in parts if len(p) > n(0.04)]
    if not parts: raise SystemExit('FAILED: no separate sounds in this recording. For one long sound use the recipe loop')
    parts.sort(key=lambda p: -np.sum(p ** 2))
    spare = min(2, max(0, (len(parts) - count) // 2))
    return parts[spare:spare + count]


def denoise(x, amount=12, quiet=None):
    """Lowers steady background noise. quiet = (start, end) in seconds of a part with noise only."""
    size, hop = 1024, 256
    win = np.hanning(size)
    pad = np.pad(x, (size, size))
    frames = np.array([pad[i:i + size] * win for i in range(0, len(pad) - size, hop)])
    spec = np.fft.rfft(frames)
    mag = np.abs(spec)
    if quiet:
        part = np.fft.rfft(np.array([x[i:i + size] * win for i in range(n(quiet[0]), n(quiet[1]) - size, hop)]))
        floor = np.abs(part).mean(axis=0)
    else:
        floor = np.percentile(mag, 15, axis=0)
    gain = np.clip((mag - 1.5 * floor) / (mag + 1e-9), db(-amount), 1)
    gain[1:] = np.maximum(gain[1:], gain[:-1] * 0.7)
    out = np.zeros(len(pad))
    for i, frame in enumerate(np.fft.irfft(spec * gain, size)):
        out[i * hop:i * hop + size] += frame * win
    return out[size:size + len(x)] / 1.5


# ---- shaping

def filt(x, kind, freq, q=0.707, gain=0, times=1):
    """Filter that does not smear the start. kind: low, high, band, peak, lowshelf, highshelf."""
    w = 2 * math.pi * freq / SR
    c, s = math.cos(w), math.sin(w)
    a = s / (2 * q)
    g = db(gain / 2)
    if kind == 'low': b, d = [(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + a, -2 * c, 1 - a]
    elif kind == 'high': b, d = [(1 + c) / 2, -1 - c, (1 + c) / 2], [1 + a, -2 * c, 1 - a]
    elif kind == 'band': b, d = [a, 0, -a], [1 + a, -2 * c, 1 - a]
    elif kind == 'peak': b, d = [1 + a * g, -2 * c, 1 - a * g], [1 + a / g, -2 * c, 1 - a / g]
    else:
        r, sign = 2 * math.sqrt(g) * a, 1 if kind == 'lowshelf' else -1
        b = [g * ((g + 1) - sign * (g - 1) * c + r), sign * 2 * g * ((g - 1) - sign * (g + 1) * c), g * ((g + 1) - sign * (g - 1) * c - r)]
        d = [(g + 1) + sign * (g - 1) * c + r, -sign * 2 * ((g - 1) + sign * (g + 1) * c), (g + 1) + sign * (g - 1) * c - r]
    size = len(x) + n(0.25)
    z = np.exp(-2j * math.pi * np.arange(size // 2 + 1) / size)
    h = (b[0] + b[1] * z + b[2] * z * z) / (d[0] + d[1] * z + d[2] * z * z)
    return np.fft.irfft(np.fft.rfft(x, size) * h ** times, size)[:len(x)]


def band(x, low, high, times=2): return filt(filt(x, 'high', low, times=times), 'low', high, times=times)


def env(x, attack, decay):
    """Attack in seconds, then a fall by 60 dB within decay seconds."""
    t = np.arange(len(x)) / SR
    return x * np.minimum(1, t / max(attack, 1 / SR)) * np.exp(-6.9 * np.maximum(0, t - attack) / decay)


def shape(x, points):
    """Volume curve from (seconds, 0..1) points."""
    t = np.arange(len(x)) / SR
    return x * np.interp(t, [p[0] for p in points], [p[1] for p in points])


def sat(x, drive): return np.tanh(drive * norm(x)) / math.tanh(drive)


def squash(x, threshold=-18, ratio=4, attack=0.002, release=0.08):
    """Compressor: brings up the quiet parts, makes a hit feel denser."""
    x = norm(x)
    hop = 48
    level = np.sqrt(np.array([np.mean(x[i:i + hop] ** 2) for i in range(0, len(x), hop)]) + 1e-12)
    out, held = np.zeros(len(level)), 0.0
    up, down = math.exp(-hop / SR / attack), math.exp(-hop / SR / release)
    for i, v in enumerate(level):
        k = up if v > held else down
        held = k * held + (1 - k) * v
        over = 20 * math.log10(held + 1e-9) - threshold
        out[i] = -max(0, over) * (1 - 1 / ratio)
    return norm(x * db(np.interp(np.arange(len(x)), np.arange(len(level)) * hop, out)))


def pitch(x, semitones):
    """Higher and shorter, or lower and longer, like a tape."""
    size = int(len(x) / 2 ** (semitones / 12))
    return np.interp(np.linspace(0, len(x) - 1, size), np.arange(len(x)), x)


# ---- layers from nothing. Good for weight, dust, air and tones, never for the body of a real thing

def sweep(start, end, glide, seconds):
    """Sine that slides from start to end Hz. Short and low: the weight under a hit."""
    f = end + (start - end) * np.exp(-np.arange(n(seconds)) / SR / glide)
    return np.sin(2 * math.pi * np.cumsum(f) / SR)


def ring(freqs, decays, gains=None):
    """Sum of fading sines: metal, wood, glass."""
    size = n(max(decays) * 1.1)
    t = np.arange(size) / SR
    gains = gains or [0] * len(freqs)
    return sum(db(g) * np.sin(2 * math.pi * f * t + rng.uniform(0, 6)) * np.exp(-6.9 * t / d) for f, d, g in zip(freqs, decays, gains))


def grains(seconds, count, low, high, size=(0.004, 0.02), front=2.0):
    """Many tiny knocks: falling dirt, debris, gravel. front > 1 puts more at the start."""
    out = np.zeros(n(seconds) + n(size[1]) * 3)
    for _ in range(count):
        d = rng.uniform(*size)
        g = env(rng.standard_normal(n(d * 2)), 0.0004, d) * rng.uniform(0.15, 1) ** 2
        g = filt(g, 'band', math.exp(rng.uniform(math.log(low), math.log(high))), q=rng.uniform(1.5, 5))
        at = n(seconds * rng.uniform(0, 1) ** front)
        out[at:at + len(g)] += g * (1 - at / len(out)) ** 1.5
    return out


# ---- putting it together

def mix(*layers):
    """Layers as (sound, start in seconds, gain in dB). Each is brought to the same peak first."""
    out = np.zeros(max(n(s) + len(x) for x, s, g in layers))
    for x, s, g in layers:
        out[n(s):n(s) + len(x)] += norm(x, g)
    return out


def room(x, seconds, bright, wet, delay=0.012):
    """Space around a sound. seconds = length, bright = highest Hz of the echo, wet in dB."""
    size = n(seconds)
    ir = np.zeros(size + n(delay))
    for low, high, share in ((80, 400, 1.0), (400, 1600, 0.8), (1600, bright, 0.55)):
        if high > low:
            ir[n(delay):] += band(env(rng.standard_normal(size), 0.003, seconds * share), low, high, 1) * share
    for t in rng.uniform(delay, delay + 0.05, 7):
        ir[n(t)] += rng.choice([-1, 1]) * rng.uniform(2, 5)
    full = len(x) + len(ir)
    echo = np.fft.irfft(np.fft.rfft(x, full) * np.fft.rfft(ir, full), full)
    return np.pad(x, (0, len(ir))) + norm(echo, wet) * np.max(np.abs(x))


def loop(x, seconds=1.0):
    """Blends the end into the start, so that it repeats without a gap."""
    f = n(seconds)
    t = np.linspace(0, math.pi / 2, f)
    y = x[f:].copy()
    y[-f:] = y[-f:] * np.cos(t) + x[:f] * np.sin(t)
    return y


def save(x, path, peak=-1.5, looped=False, end=-60):
    x = filt(x, 'high', 28)
    if not looped:
        loud = np.nonzero(np.abs(x) > db(end) * np.max(np.abs(x)))[0]
        x = x[:loud[-1] + 1]
        f = min(len(x), n(0.015))
        x[-f:] *= np.linspace(1, 0, f)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((norm(x, peak) * 32767).astype('<i2').tobytes())
    return x


# ---- checking without ears

def loudness(x):
    k = n(0.05)
    x = norm(x)
    return 20 * math.log10(max(np.sqrt(np.mean(x[i:i + k] ** 2)) for i in range(0, max(1, len(x) - k), k // 2)) + 1e-9)


def numbers(x):
    x = norm(x)
    hit = np.abs(x)
    start = int(np.argmax(hit > db(-30)))
    first = x[start:start + n(0.1)]
    p = np.abs(np.fft.rfft(first * np.hanning(len(first) * 2)[len(first):])) ** 2
    f = np.fft.rfftfreq(len(first), 1 / SR)
    part = lambda a, b: p[(f >= a) & (f < b)].sum() / p.sum()
    tail = np.sqrt(np.mean(x[-n(0.05):] ** 2)) if len(x) > n(0.1) else 0
    return (f'{len(x) / SR:.2f} s, silence {start / SR * 1000:.0f} ms, attack {(hit.argmax() - start) / SR * 1000:.0f} ms, '
            f'density {loudness(x):.0f} dB, first 0.1 s: under 150 Hz {part(20, 150):.0%}, 150-900 {part(150, 900):.0%}, '
            f'900-4000 {part(900, 4000):.0%}, above {part(4000, SR):.0%}, end {20 * math.log10(tail + 1e-9):.0f} dB, '
            f'clipped {int(np.sum(hit > 0.9995))}')


def png(path, picture):
    h, w, _ = picture.shape
    raw = b''.join(b'\0' + picture[i].tobytes() for i in range(h))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def picture(x, width=560, height=130):
    """Top: volume over time. Below: low sounds at the bottom, high ones at the top, bright = loud."""
    x = norm(x)
    size = 2048
    pad = np.pad(x, (size // 2, size))
    at = np.linspace(0, len(x), width).astype(int)
    spec = np.abs(np.fft.rfft(np.array([pad[i:i + size] * np.hanning(size) for i in at]))) ** 2
    f = np.geomspace(40, 20000, height)
    bins = np.clip((f / SR * size).astype(int), 0, size // 2)
    d = 10 * np.log10(spec[:, bins] + 1e-9)
    d = np.clip((d - d.max() + 75) / 75, 0, 1).T[::-1]
    img = np.stack([d ** 0.7 * 255, d ** 1.6 * 235, d ** 4 * 160 + (1 - d) * 38], 2)
    for hz in (100, 1000, 10000):
        img[height - 1 - int(np.argmin(np.abs(f - hz))), ::6] = 150
    top = np.full((60, width, 3), 24.0)
    step = max(1, len(x) // width)
    for c in range(width):
        v = np.max(np.abs(x[c * step:(c + 1) * step])) if c * step < len(x) else 0
        top[30 - int(v * 29):31 + int(v * 29), c] = (120, 200, 255)
    return np.vstack([top, img]).clip(0, 255).astype(np.uint8)


def pictures(path, sounds, across=3):
    """All sounds in one picture, from left to right, then the next line."""
    tiles = [np.pad(picture(x), ((0, 6), (0, 6), (0, 0)), constant_values=255) for x in sounds]
    tiles += [np.full_like(tiles[0], 255)] * (-len(tiles) % across if len(tiles) > across else 0)
    png(path, np.vstack([np.hstack(tiles[i:i + across]) for i in range(0, len(tiles), across)]))


# ---- commands

def find(words, more):
    words = [w.lower() for w in words]
    has = lambda text: all(w in text.lower() for w in words)
    hits = [f'{r[1]}  {r[0]}, {r[2]} s, {r[3]}: {r[5]}' for r in good().values() if has(' '.join(r))]
    kinds = {line.split('\t')[0][2:]: line.split('\t')[1].strip() for line in open(HERE / 'guns.tsv', encoding='utf-8') if line.startswith('# ') and '\t' in line}
    hits += [f'gun/{name}  {text}' for name, text in guns().items() if has(f'gun {name} {kinds[name.rpartition("/")[0]]} {text}')]
    if more: hits += [f'{s}  {title} by {maker}: {text[:160]}' for s, (title, maker, text) in everything().items() if has(text)]
    print('\n'.join(hits[:30]) or 'nothing found. Try one simple English word, or --all')
    if len(hits) > 30: print(f'and {len(hits) - 30} more, add a word')


def page(target):
    folder, start = (Path(target), '') if Path(target).is_dir() else (Path(target).parent, Path(target).name)
    files = sorted(folder.glob(f'{start}*.wav'))
    if not files: raise SystemExit(f'no wav files at {target}')
    out = KEEP / 'listen.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    level = {f: loudness(load(f)) for f in files}
    quiet = min(level.values())
    line = lambda i, f: f'<p><b>{i}</b><audio controls preload="none" data-v="{db(quiet - level[f]):.3f}" src="{urllib.parse.quote(os.path.relpath(f, KEEP).replace(os.sep, "/"))}"></audio>{f.stem.replace("_", " ")}</p>'
    out.write_text(
        '<!doctype html><meta charset="utf-8"><title>Listen</title><style>body{font:18px system-ui;background:#16181c;color:#eee;max-width:760px;margin:40px auto}'
        'p{display:flex;gap:16px;align-items:center;margin:10px 0}b{width:2em;text-align:right;font-size:22px}</style><h1>Which one? Say the number.</h1>'
        + ''.join(line(i, f) for i, f in enumerate(files, 1)) + '<script>for(const a of document.querySelectorAll("audio"))a.volume=a.dataset.v</script>', 'utf-8')
    print('\n'.join(f'{i} {f.name}' for i, f in enumerate(files, 1)) + '\nopen build/sound/listen.html')


def main(words):
    what, rest = (words[0], words[1:]) if len(words) > 1 else ('', [])
    if what == 'find': find([w for w in rest if w != '--all'], '--all' in rest)
    elif what == 'page': page(place(rest[0]))
    elif what == 'look':
        sounds = [load(p) for p in fetch_all(*rest)]
        for name, x in zip(rest, sounds): print(name, numbers(x), 'hits at', [round(e, 2) for e in events(x)][:12])
        pictures(KEEP / 'look.png', sounds)
        print('picture: build/sound/look.png, in this order from the left')
    else: raise SystemExit('use: sound.py find WORDS, sound.py look SOURCE, sound.py page TARGET')


if __name__ == '__main__': run(main)
