# Sounds

These ways are tested, so do not search for others. Loud things sound best as recordings mixed with a few layers from code,
steps as a clean recording. Sounds made only by code sound cheap.

**Blender is there?** Then install nothing: Blender's own Python has all that is needed, also for `texture.py`. Write it where
these pages say `python`: `"/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"` in Bash, with the version that is there.

**No Blender: install once** (the app asks him for each): `winget install --id Python.Python.3.13 -e --source winget`, then
`python -m pip install -q numpy`. In the session that installed it, `python` is not found yet. Until the next session write
`"$LOCALAPPDATA/Programs/Python/Python313/python.exe"` in Bash or `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"`
in PowerShell.

## Which way

1. **A ready recipe.** The list is at the top of `tools/sound/recipes.py`. Read only that (`head -20`), not the code. Example:
   `python tools/sound/recipes.py shot "AR-15" assets/sounds/rifle`. It fetches the CC0 recordings, writes several variants,
   a picture and the credits line. A gun loads 50 to 90 MB once, into `build/`.
   - Shots, doors, explosions, bullet hits, wind, robots: recordings mixed with code.
   - A pump shotgun sounds right only with its pump: play `rack` or `bolt_back` and `bolt_forward` from `reload` about half a second after the shot.
   - Footsteps, reloading, glass, coins, rain, animals and most everyday things: only a recording, cut and cleaned. That
     is `steps`, `reload`, `takes` or `loop` with a line from `python tools/sound/sound.py find WORDS`.
2. **Nothing fits:** `sound.py find --all WORDS`, then `sound.py look SOURCE` for two or three of them, then `takes` or `loop`.
3. **Another character** (bigger, farther, more metal): copy the nearest recipe in `recipes.py` and change pitch, layers or gains.
4. **Only code** (`sweep`, `ring`, `noise` in `sound.py`): menu clicks, tones, lasers. Never for steps, doors, shots or blows.
5. Still nothing: suggest that he or a friend records it, saved as wav with 16 or 24 bit, and use `takes`. Other sites only when the file's own page says CC0.
   An AI sound service only after his yes to it and its terms.

## Check without ears

A ready recipe was checked already: after it says `DONE`, look once at the picture `build/sound/NAME.png` and go on. The numbers are for
sounds you change or cut yourself. They find faults, they do not judge taste.
- Shots, hits, steps: silence at the start under 10 ms, the peak within about 10 ms for a shot and 60 ms for a step.
  Longer silence feels like lag.
- A near shot or an explosion has 40 to 70% under 150 Hz in the first 0.1 s. Far less sounds thin. Silenced guns have almost none.
- The end is under -40 dB, except for a loop. `clipped` 1 to 3 is normal, dozens are a fault.
- Picture: a real sound is uneven and fades from the top down. A flat even block is hiss, straight thin lines are a beep.

Say that nobody has listened to it yet, and let him judge it in the game, with the other sounds around it. Only for a sound he hears all
the time, such as his main gun: two or three versions, `sound.py page assets/sounds/rifle`, open the page, ask for a number. Two rounds at most.

## Into the game

Use what the engine has, no extra sound program. One small sound player reads one table: name, files, pitch, volume, group,
distance. "The gun sounds weak" is then a changed number.
- **Variants:** never the same file twice in a row. Shots: pitch up to 0.5 semitones up or down, volume 1 dB. Steps and hits: 1.5
  semitones, 2 dB. Menu, music and voices: no random pitch.
- **Shots:** let the end of a shot ring out when the next one starts, so allow 4 to 8 at once per gun. Others' shots: `near` up to
  about 25 m, `far` from about 80 m, blended in between. Farther away and behind walls also duller.
- **Groups:** Weapons, Steps, World, Surroundings, Menu, Music, with a limiter at -1 dB over everything. Own shots push
  music and surroundings down by 3 to 6 dB.
- **Start levels** (all files have the same peak, so the table decides): own shot 0 dB, explosion 0, others' shots -2, hits -8, doors
  -8, reloading -12, others' steps -12, picking up -14, own steps -20, menu -14, surroundings -24, music -22. A guess to begin with.
- **"Weak":** first lower the other sounds, then check the start, then add low end, then the flash and a small camera kick.
- **Online:** his own shot and steps sound at once on his PC. Everybody else hears them when the server passes the event on, and
  only players near enough get it. How far steps carry is the same for everybody.
- **Loops:** switch on looping in the engine's import settings. Start each place at another point of the loop.

| Engine | Use |
|---|---|
| Godot | wav for short sounds, ogg for music. `AudioStreamRandomizer` for variants, `AudioStreamPlayer3D` for others, `AudioStreamPlayer` for himself. `max_polyphony` is 1 at first and cuts off the last shot. `AudioEffectHardLimiter` on Master. From 4.7 on area echo does nothing until `area_mask` is set |
| Unity | Import: ADPCM for steps and shots, PCM for the menu, Vorbis with streaming for music. Own small picker with `PlayOneShot`, `spatialBlend` 1 for others. "Force To Mono" off, the files are mono already. Files in `Resources/Sounds`, loaded by name. "AudioSource not found": the line `"com.unity.modules.audio": "1.0.0"` is missing in `Packages/manifest.json`. Count each sound when it plays and let the bot say which one never did |
| Unreal | `Sound Attenuation` for distance and walls, `Sound Concurrency` for how many at once, random choice in a Sound Cue or MetaSound. These are not text files: make them with editor Python or C++ |
