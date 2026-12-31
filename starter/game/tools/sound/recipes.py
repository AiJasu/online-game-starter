# Ready recipes for game sounds. Each one fetches its free recordings, builds several variants, prints numbers,
# writes one picture of all of them (build/sound/NAME.png) and the line in docs/CREDITS.md.
# These first lines are all you need to use it. Do not read the code, except to change a recipe.
#
#   python tools/sound/recipes.py RECIPE [FROM] TARGET      TARGET = folder and start of the name, e.g. assets/sounds/rifle
#
#   shot "AR-15" T      one shot: T_near_1..4 and T_far_1..2. FROM = a gun from guns.tsv, also "Walther PPQ silenced"
#   reload "AR-15" T    handling of the same gun: magazine, bolt or slide, empty click, whatever was recorded
#   steps "boots stone" T   up to 8 footsteps. FROM = words of a line in good.tsv: stone, wood, soil, gravel, metal, leaves, snow, water ...
#   takes SOURCE T      up to 8 separate sounds cut out of any recording, cleaned: knocks, coins, bottles, doors
#   loop SOURCE T       one endless sound from any recording: rain, fire, fan, engine, crickets
#   door, explosion, hit, robot, pickup, wind      each: RECIPE T
#
# Another character: copy the function, change pitch, layers or gains, compare with `sound.py page TARGET`.
import re, sys
from sound import *

pick = lambda xs, v: xs[v % len(xs)]


# ---- guns

HEAVY = {'handgun': ('1911/A_41', 'Walther PPQ/X_39'), 'shotgun': ('Nova/O_19', 'Model 12/K_19'), 'rifle': ('AK-47/C_28', 'AR-15/D_32')}
SHOTGUN = 'dev/156904'                                                # a full shotgun blast. The gun library alone sounds thin here
CLICK = ('drop bolt loaded', 'release slide loaded', 'drop slide loaded', 'release slide empty mag')


def gun(name):
    silent = name.lower().endswith(' silenced')
    name = name[:-9] if silent else name
    files = {f: t.lower() for f, t in guns().items() if f.startswith(name + '/')}
    if not files: raise SystemExit(f'no gun called "{name}". There are: ' + ', '.join(sorted({f.split('/')[0] for f in guns()})))
    shots = {f: t for f, t in files.items() if ('gunshot' in t or 'distance' in t) and 'burst' not in t and ('silenced' in t or 'Suppressed' in f) == silent}
    if not shots: raise SystemExit(f'{name} was only recorded {"without" if silent else "with"} a silencer. Write "{name}{"" if silent else " silenced"}"')
    where = lambda word: [f for f, t in shots.items() if word in t]
    kind = next(line for line in open(HERE / 'guns.tsv', encoding='utf-8') if line.startswith(f'# {name}\t'))
    return files, where, next(k for k in HEAVY if k in kind), silent


def shots_in(source, length, fade, count=2):
    x = rec(source)
    return [cut(x, s, length, fade) for s in events(x, -20, 0.5)[:count]]


def shotgun(v, p, crack, tail):
    body = shape(cut(rec(SHOTGUN), 0.01, 0.86, 0.35), [(0, 1), (0.12, 1), (0.45, 0.4), (1.1, 0.2)])
    body = filt(squash(pitch(body, p - 2), -20, 3, 0.001, 0.12), 'highshelf', 7000, gain=-4)
    tail = shape(squash(pitch(tail, -2), -32, 6, 0.004, 0.3), [(0, 0), (0.03, 0.3), (0.15, 1), (2, 0.7)])
    x = mix((body, 0, 0), (pitch(squash(crack, -22, 5, 0.0008, 0.09), p), 0, -3), (env(sweep(120, 40, 0.04, 0.6), 0.001, 0.4), 0.001, -3),
            (sat(env(band(noise(0.35), 120, 700, 1), 0.0008, 0.18), 2.5), 0.001, -8), (tail, 0, -13))
    return sat(filt(x, 'peak', 2600, 1, 2), 1.7)


def shot(name):
    files, where, kind, silent = gun(name)
    near = (where('near') or where('mid') or where('behind'))[:2]
    far = (where('far') or where('mid'))[:1]
    heavy = next(h for h in HEAVY[kind] if h not in near)
    click = next((f for want in CLICK for f, t in files.items() if want in t), None)
    full = kind == 'shotgun' and not silent
    fetch_all(*[f'gun/{f}' for f in near + far + ([] if silent or full else [heavy]) + ([click] if click and not full else [])])
    a = [s for f in near for s in shots_in(f'gun/{f}', 1.5, 0.4)]
    c = shots_in(f'gun/{far[0]}', 2.2, 0.8)
    b = [] if silent or full else shots_in(f'gun/{heavy}', 1.5, 0.4, 3)
    if click and not full: bolt = rec(f'gun/{click}'); bolt = cut(bolt, events(bolt)[0], 0.18, 0.05)
    out = {}
    for v in range(4):
        p = (0, 0.35, -0.4, 0.2)[v]
        if full: out[f'near_{v + 1}'] = shotgun(v, p, pick(a, v), pick(c, v)); continue
        blast = squash(mix((pitch(pick(a, v), p), 0, 0), *([(pitch(pick(b, v), p - 1), 0, -3)] if b else [])), -22, 5, 0.0008, 0.09)
        tail = shape(squash(pitch(pick(c, v), -1), -30, 6, 0.004, 0.25), [(0, 0), (0.03, 0.2), (0.12, 1), (2, 0.6)])
        layers = [(blast, 0, 0), (tail, 0, -13)]
        if not silent:
            layers += [(env(sweep(140, 46, 0.03, 0.4), 0.001, 0.2), 0.001, -5),
                       (sat(env(band(noise(0.25), 160, 900, 1), 0.0008, 0.11), 2.5), 0.001, -9)]
        if click: layers.append((bolt, 0.055, -14 if silent else -20))
        x = filt(filt(mix(*layers), 'peak', 3200, 1.0, 3), 'highshelf', 9000, gain=-3)
        out[f'near_{v + 1}'] = sat(x, 1.1 if silent else 1.5)
    for v, x in enumerate(c[:2]): out[f'far_{v + 1}'] = squash(squash(x, -34, 8, 0.0005, 0.3), -30, 5, 0.0005, 0.3)
    return out


PARTS = {'mag_out': r'(detach|unload) (loaded |empty |unloaded )?mag', 'mag_in': r'insert (loaded |empty |unloaded )?mag', 'rack': 'full (rack|cycle)( loaded)?',
         'bolt_back': 'bolt back|pull back (bolt|slide)|pull slide|lock back|open action', 'bolt_forward': 'bolt forward|(drop|release) (bolt|slide)|close action',
         'round_in': 'insert (round|shells)|load cylinder', 'empty_click': 'dry fire', 'open': '^open cylinder', 'close': '^close cylinder'}


def reload(name):
    files, *_ = gun(name)
    chosen = {}
    for part, words in PARTS.items():
        fits = [f for f, t in files.items() if re.search(words, t) and 'gunshot' not in t]
        if fits: chosen[part] = max(fits, key=lambda f: 'loaded' in files[f] and 'unloaded' not in files[f])
    if not chosen: raise SystemExit(f'FAILED: of {name} only shots were recorded. Take another gun for the handling')
    fetch_all(*[f'gun/{f}' for f in chosen.values()])
    out = {}
    for part, f in chosen.items():
        for v, x in enumerate(takes(denoise(rec(f'gun/{f}'), 10), 2, 1.6, -30, 0.45), 1): out[f'{part}_{v}'] = squash(x, -20, 2.5, 0.002, 0.08)
    return out


# ---- one recording

def steps(words):
    lines = [r for r in good().values() if r[0].startswith('steps') and all(w in ' '.join(r).lower() for w in words.lower().split())]
    if not lines: raise SystemExit(f'no footsteps for "{words}". Look with: sound.py find steps')
    x = denoise(rec(lines[0][1]), 14)
    if 'snow' in lines[0][0]: return snow(x)
    for loud in (-24, -18, -12, -8):                                 # steps that ring into each other need a higher limit
        found = takes(x, 8, 0.34 if 'boots' in lines[0][0] else 0.5, loud, 0.2)
        if len(found) > 5: break
    return {str(i): y for i, y in enumerate(found, 1)}


def snow(x):
    """Whole crunches, a little deeper than recorded, with the weight of the foot under them."""
    out = {}
    for i, y in enumerate(takes(x, 8, 0.42, -16, 0.2), 1):
        y = filt(filt(pitch(y, -3), 'high', 110), 'highshelf', 5000, gain=-6)
        length = len(y) / SR
        y = shape(squash(y, -22, 2.5, 0.004, 0.1), [(0, 0.5), (0.02, 1), (length * 0.6, 0.9), (length, 0)])
        out[str(i)] = mix((y, 0, 0), (env(filt(noise(0.2), 'low', 140), 0.012, 0.16), 0.02, -9))
    return out


def cuts(source): return {str(i): y for i, y in enumerate(takes(denoise(rec(source), 10), 8, 2.5), 1)}


def endless(source):
    x = rec(source)
    ends = min(1.5, len(x) / SR / 4)
    return {'loop': loop(x[n(0.1):-n(0.1)], ends)}


# ---- mixed from several

def door():
    slam, thud, slide = map(rec, ('dev/48980', 'dev/164219', 'dev/182324'))
    out = {}
    for v, p in enumerate((0, -1.5, 1), 1):
        s = events(slam)[0]
        creak = shape(filt(slide, 'high', 200), [(0, 0), (.15, .8), (1.2, .6), (1.6, 0)])
        boom = ring([61, 94, 151, 233, 390], [1.2, 1.0, .7, .5, .3], [0, -2, -5, -8, -12])
        hit = pitch(squash(cut(slam, s, 2), -20, 4, .001, .12), p)
        shut = mix((hit, 0, 0), (cut(thud, .155, .4), 0, -5), (env(sweep(95, 42, .05, .7), .002, .4), 0, -5), (boom, 0, -12))
        out[f'shut_{v}'] = room(sat(shut, 1.3), 1.8, 3000, -15)
        out[f'move_{v}'] = room(pitch(creak[:n(1.4)], p), .8, 3000, -20)
    return out


def explosion():
    blast = [rec(f'dev/{i}') for i in (67474, 67470, 67473)]
    rubble = rec('dev/132929')
    out = {}
    for v in range(3):
        main = squash(mix((pitch(blast[v], -5), 0, 0), (pitch(pick(blast, v + 1), -9), 0, -3)), -24, 5, .002, .25)
        low = sat(env(filt(filt(noise(2.4), 'low', 95), 'low', 120), .008, 1.8), 2.2)
        fall = shape(cut(pitch(rubble, v - 1), 3.4, 3.6, .8), [(0, 0), (.4, 1), (3, .8)])
        dirt = grains(2.4, 220, 300, 4200, (.004, .03), 1.6)
        x = mix((main, 0, 0), (env(sweep(110, 34, .06, .6), .002, .4), 0, -4), (low, .003, -4), (squash(fall, -26, 4), .25, -15), (dirt, .2, -18))
        out[str(v + 1)] = room(sat(x, 1.7), 2.8, 2200, -16)
    return out


def hit():
    """Bullets hitting stone."""
    stones, hammer = rec('eval/369981'), rec('dev/389692')
    chips = [cut(hammer, s, .25) for s in events(hammer, -24, .15)]
    drops = [cut(stones, s, .6) for s in events(stones, -20, .4)[1:9]]
    out = {}
    for v in range(6):
        knock = squash(pitch(pick(drops, v), rng.uniform(-2, 2)), -22, 4, .0008, .06)
        dust = shape(band(noise(.45), 900, 6500, 1), [(0, 0), (.004, 1), (.08, .3), (.45, 0)])
        x = mix((knock, 0, -1), (pitch(pick(chips, v), -7 + rng.uniform(-2, 2)), 0, -5), (env(filt(noise(.01), 'high', 1500), .0001, .005), 0, 0),
                (env(sweep(260, 90, .012, .12), .0005, .07), 0, -5), (dust, .001, -13), (grains(.6, 40, 1200, 8000, (.002, .008), 1.4), .03, -13))
        out[str(v + 1)] = room(sat(x, 1.4), .35, 5000, -20)
    return out


def robot():
    """Steps of a heavy robot: motor pulls the leg up, metal foot lands, air escapes."""
    drill, slam, thud, ratchet = map(rec, ('dev/262213', 'dev/48980', 'dev/164219', 'eval/376195'))
    bursts = events(drill, -26, .3)
    out = {}
    for v in range(4):
        at = (5.12, 6.6, 8.1, 9.56)[v]
        motor = shape(pitch(cut(drill, at, .33, .12), -13 - v % 2), [(0, 0), (.05, .7), (.3, 1), (.7, .8)])
        motor = filt(filt(motor, 'low', 3800), 'peak', 420, 1, 5)
        teeth = filt(pitch(cut(ratchet, 5.2 + v * .6, .5, .1), -9), 'low', 5000)
        foot = mix((pitch(cut(slam, .5, .6, .35), -6 - v % 3), 0, 0), (pitch(cut(thud, .155, .45), -8), 0, -1), (env(sweep(80, 34, .05, .5), .002, .3), 0, -2),
                   (ring([148, 251, 397, 688, 1130], [.5, .4, .3, .18, .1], [0, -3, -6, -9, -13]), 0, -15))
        air = shape(band(noise(.4), 1800, 9000, 1), [(0, 0), (.02, 1), (.12, .5), (.4, 0)])
        x = mix((squash(motor, -20, 3), 0, -9), (teeth, .04, -20), (squash(foot, -20, 4, .001, .1), .56, 0), (air, .7, -21))
        out[f'step_{v + 1}'] = room(sat(x, 1.4), .7, 4000, -18)
    return out


def pickup():
    """Picking up: a thing into the bag, a gun from the ground, something small."""
    bag, zipper, plastic = map(rec, ('dev/60381', 'dev/391355', 'dev/123012'))
    metal, magazine = rec('gun/AR-15/D_18'), rec('gun/AR-15/D_3')
    small = takes(denoise(plastic, 14), 4, .28)
    grab = [cut(bag, s, .34, .14) for s in (1.3, 3.55, 4.6)]
    soft = lambda f: env(sweep(f, f * .55, .02, .16), .004, .11)
    out = {}
    for v in range(3):
        cloth = filt(squash(pitch(grab[v], -1 + v * .5), -24, 4, .004, .08), 'highshelf', 6000, gain=-4)
        zip_ = filt(cut(zipper, (6.28, 2.64, 4.8)[v], .16, .05), 'high', 700)
        out[f'item_{v + 1}'] = mix((shape(cloth, [(0, 0), (.02, 1)]), 0, 0), (soft(130), .09, -6), (zip_, .17, -13))
        clack = pick(takes(metal, 4, .22), v)
        out[f'gun_{v + 1}'] = mix((shape(cloth, [(0, 0), (.02, 1)]), 0, -5), (squash(pitch(clack, -2), -20, 3), .05, 0), (pitch(pick(takes(magazine, 4, .2), v), -3), .19, -7), (soft(110), .05, -8))
        out[f'small_{v + 1}'] = mix((shape(filt(pick(small, v), 'high', 250), [(0, 0), (.01, 1)]), 0, 0), (soft(170), .03, -9))
    return out


def wind():
    """Two recordings of different length over a soft low layer, so that the repeat is hard to notice."""
    a, b = rec('dev/69509'), rec('dev/45642')
    size = n(17)
    x = np.zeros(size)
    for y, starts, g in ((a, (-1, 7, 15), 0), (pitch(b, -3), (2, 13), -11)):
        length = len(y) / SR
        y = shape(norm(y, g), [(0, 0), (1.8, 1), (length - 1.8, 1), (length, 0)])
        for at in starts:
            i, j = max(0, n(at)), min(size, n(at) + len(y))
            x[i:j] += y[i - n(at):j - n(at)]
    low = filt(filt(np.cumsum(noise(17)), 'high', 60, times=2), 'low', 500)
    slow = np.interp(np.arange(size) / SR, np.linspace(0, 17, 10), rng.uniform(.4, 1, 10))
    return {'loop': loop(filt(norm(x) + norm(low * slow, -8), 'highshelf', 4000, gain=-7), 1.5)}


RECIPES = {'shot': shot, 'reload': reload, 'steps': steps, 'takes': cuts, 'loop': endless, 'door': door, 'explosion': explosion, 'hit': hit, 'robot': robot,
           'pickup': pickup, 'wind': wind}


def main(words):
    what, *rest = words or ['']
    if what not in RECIPES or len(rest) != 1 + (what in ('shot', 'reload', 'steps', 'takes', 'loop')):
        raise SystemExit('use: recipes.py RECIPE [FROM] TARGET. The recipes are listed at the top of this file')
    target = place(rest[-1])
    done = {key: save(x, f'{target}_{key}.wav', looped=key == 'loop') for key, x in RECIPES[what](*rest[:-1]).items()}
    for key, x in done.items(): print(f'{target.name}_{key}.wav', numbers(x))
    pictures(KEEP / f'{target.name}.png', list(done.values()))
    credit(f'{target.as_posix()}_*.wav')
    print(f'DONE: {len(done)} sounds in {target.parent.as_posix()}, picture build/sound/{target.name}.png' + (', line in docs/CREDITS.md' if used else ''))


if __name__ == '__main__': run(main)
