---
name: art
description: Make or fetch textures, materials, 3D models and sounds for the game - free, legal and without work for the owner. Use when he wants something to look or sound better, asks for a texture, surface, color, model or sound, or when the grey boxes work and the looks come next. Not for a finished file from a friend, that is the start routine.
---

# Textures, models and sounds

Do all of it yourself. He only says what he wants and later looks at it or hears it in the game. The ways below were tried out in
advance, so take the first one that fits and do not search for others.

**A sound:** read `sounds.md` in this folder and follow it. The rest of this page is about looks.

1. If the thing does not work yet as a grey box, say once that looks come after that. If he still wants it, do it.
2. Read the look he chose in `docs/SPEC.md`. If there is none, show him two or three small examples and ask once. Everything after that follows the chosen look.
3. Make or fetch it, see "Surfaces" and "Models". Look at the preview pictures yourself and choose. Ask him only when the choice changes the style.
4. Put it into the game. The size and the hit shape stay those of the grey box. Start with size 1k and take a larger one where it shows or he wants it.
5. Look at a picture of the result from the game or the engine. Fix what is wrong, at most three times. Then tell him where to go and what he should see.
6. What you fetched needs its line in `docs/CREDITS.md`. What you made yourself needs none.
7. When he likes it, use the `save` routine.

## Surfaces

| What | First | Then |
|---|---|---|
| One color, plastic, glass, clean metal, or a simple drawn look | A material in the engine | |
| Painted or rusty metal, plates | A scan from the library, then plates, rivets and rust from code on top: `python tools/texture/texture.py cover metal` | No scan fits: all by code, `texture.py make metal` |
| Concrete, plaster | The library: `tools/get-art.ps1` | More damage on top: `cover concrete`. No scan fits: `make concrete` |
| Bricks, boards, tiles, earth, mud, grass, stones | The library: `tools/get-art.ps1` | Code only for dirt and wet spots on top |
| Signs, posters, labels | Draw it as SVG, then `texture.py sign` makes it old. Every word stays right | |

- The first lines of `texture.py` and `get-art.ps1` show how. Read only those (`head -26`), the code below is long and you do not need it.
  `texture.py` needs Python and numpy, see "Install once" in `sounds.md`.
- `get-art.ps1` takes only CC0 files from Poly Haven and writes the credits line itself. Not there: ambientcg.com, also CC0. Unpack
  under `build/`, copy only the pictures and add the line yourself.
- Code alone looks right from about three meters. Brick, wood and earth made by code look wrong from close by. Concrete and
  metal made by code are walls, their stains run down. For a floor take a scan.
- Anything striking in a texture, such as a big rust spot, shows the repeat at once. Keep the surface calm and put single marks on top.
- **Last way:** a picture model on his own graphics card, for something the library does not have. Good for old wooden boards.
  Look for one with an Apache 2.0 licence. It loads 12 to 16 GB, so only after his yes to size and licence. `texture.py tile`
  makes its pictures repeat. Count bricks and boards and read every word, because such models get both wrong.

## Models

- **Crates, walls, doors, furniture, weapons, ruins, robots from stiff parts:** a Blender script, see below.
- **Realistic objects:** `get-art.ps1 -Kind models`. It has no people and no robots.
- **People and their movements:** a finished CC0 pack, never a script. Simple stylised look: KayKit, for example
  `git clone --depth 1 https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 build/kaykit`. Its `LICENSE.txt` must say
  CC0. Copy only glb, fbx and png and add the credits line. All its people share one skeleton, so the movements fit all of them.
  More packs: quaternius.itch.io, CC0 and without an account. There he clicks "Download" himself and puts the file into `C:\dev\incoming`.
- **Nothing fits:** say so and suggest a simpler version, or a request to the friends. Another site is fine when the file's own page
  clearly says CC0. Any other licence, and every AI service, only after he said yes to it and its terms.

**Blender:** if it is missing, install it with `winget install --id BlenderFoundation.Blender -e --source winget`; the app asks him
once. The program is then under `C:\Program Files\Blender Foundation\`. Write the script to `art-source/NAME.py`, run Blender with
`--background --factory-startup --python-exit-code 1 --python art-source/NAME.py`, export into the assets folder (`glb` for Godot, `fbx`
for Unity and Unreal, never the `.blend` itself) and render one small picture with four views (front, side, top, slanted) into
`build/`. Look at the picture before you use the model. For the next change edit the script, not the model. For a difficult model let
`expert` write the script.

- **In Unity:** switch on "Bake Axis Conversion" in the model's import settings, then check in the engine that one meter is one
  meter and that the front points forward. Give it a simple hit shape there. Colors made by Blender's nodes do not come
  along: bake them to a picture, or use plain colors.

What keeps it from looking like a toy: real sizes in meters, a small bevel on every hard edge, two or three shades of each color,
corners a little darker, a few bolts, seams or panel lines. Print size, triangle count, open edges and faces that point inward. If a command is unknown, ask Blender
itself with `help()` or `dir()` in the script.
