# Working lean with the chosen engine

For Claude. **These are suggestions, not rules.** Every engine has other folders, logs and checks, and a tiny project
needs less than a grown one. Use what helps here, skip what does not, and find a better way where there is one. If a
suggestion costs more than it saves, leave it. `CLAUDE.md` and the owner come first.

## How to use this page

- Read it once, right after the engine is chosen, together with the one page of his engine (list below).
- Later, come back only for the row that fits a new situation.
- Engines change. What the installed version shows on his PC counts more than anything written here.

## What is already known

Looked up at the makers' own pages on 2026-12-26, with the addresses. Almost none of the engine commands were run, so
try each one before relying on it. Read only the page of his engine.

| Engine | Page | What goes wrong most often |
|---|---|---|
| Godot 4 | `docs/engine-facts/godot.txt` | A run ends "successfully" although a script is broken: search the log for `SCRIPT ERROR` and expect a start line. The quick script check gives false alarms for autoload names. `.import` and `.uid` files belong in Git |
| Unity | `docs/engine-facts/unity.txt` | A lost `.meta` file breaks links between things. The command line cannot open a project that the editor has open. Only Unity's own tools may be used by an AI, see `docs/ENGINES.md` |
| Unreal | `docs/engine-facts/unreal.txt` | The common ignore list also drops models and libraries that are needed: look at `git status --ignored`. `__ExternalActors__` is the level itself. Close the editor before a build from outside |
| Browser game with TypeScript, Vite and Phaser or Babylon.js. Only if he asks for one; a quick idea test needs none of this | `docs/engine-facts/browser.txt` | The page runs although the types are wrong: check them separately, for the server too. The app takes pictures after every change until `autoVerify` is turned off |
| Roblox | `docs/engine-facts/roblox.txt` | Git holds only the scripts, so the place needs its own copies. Tests in the real game write real player data: use a separate game |
| Blender, Git with big files, own server, database | `docs/engine-facts/other-tools.txt` | Read only the lines of the tool that joins. A test run that finds no tests still says "passed" |

**Another engine or tool:** the first look below works for any of them. Look first at the maker's pages about version
control, the command line, logs and running without a window, then at GitHub's template collection (`github/gitignore`),
then at an empty test project. What stays unknown is written down as "not known", not guessed. If it cannot run without
a person, say so before the choice is final, because then he has to do most of the testing.

## First look at the engine

Before the game is built. The result is `docs/ENGINE-NOTES.md`: at most 40 lines, loaded
in every chat, so that no later chat has to find this out again.

1. **See what the engine makes.** Create the empty project, open it once, close it. Which folders appeared, and how
   big are they? Without a real engine, make the smallest thing that starts. That does not count as game code yet.
2. **Sort them into four groups:** what people write (read this), what the engine makes by itself (leave it), what is
   not text (never open it as text), and small helper files that look like junk but must stay in Git. When unsure about
   a file, look it up before ignoring it. A cache in Git only costs space. A missing helper file breaks the project.
3. **Fill `.gitignore`.** Then `git status --short` should show only things that belong to the game, and
   `git status --short --ignored` should hide nothing that is needed. Claude's searches skip what is listed there. That is
   no lock: give the exact path to read a log in such a folder.
4. **Find the cheapest check.** First the one that only finds code errors, then one that starts the game without
   graphics for a few seconds. That becomes the check command in `CLAUDE.md`.
5. **Break something on purpose** and run the check. If it still reports success, let it look for the error word in the
   log, or for a last line such as `CHECK OK`.
6. **Find the logs** and the word that marks the first real error.
7. **Find the short way to look up one function** for exactly the installed version.
8. **Decide how the code is divided,** before there is any: server, player's game, what both share, and data files.
   One line each into the notes. Without this the code
   becomes a tangle, and that is a reason people name for giving up a game they built with Claude.
9. Write the notes, fill in the commands in `CLAUDE.md`, and go straight on with the two moving players.

One small check script is enough. Do not build a tool around the engine. For Unity it is there already, `tools/unity/u.ps1`, so points
4 to 6 are done: only write the bot. With another engine delete the folder `tools/unity`.

## Testing in the game without him

Claude does most of the testing. He is there for what only a player can judge. Take the cheapest step that answers the
question and stop there. While the foundation is being built, one quick test per step is enough. A test that keeps him waiting
is too long: do it in one call that ends by itself, and let the game run faster than normal while a bot plays. Do that with
fixed steps (every frame the same piece of game time) and a fixed random seed, not by turning up the game speed: otherwise the
same game passes once and fails once, and you look for bugs that are not there.

1. The code check.
2. Start the game or the server without graphics for a few seconds. No errors in the log?
3. **A small test mode in the game itself.** Started with an option such as `--test jump`, the game puts a player at a
   fixed place, plays the inputs from a short script, prints numbers and one last line, `PASS` or `FAIL`, and quits. It
   uses the real map and code, not a copy made for the test. For everything online: a server and two such players. This
   is the step that saves him the most work.
4. One small picture of the spot in question, when it is about something visible. Always after placing things in a map.
   Many engines need a real window for that.
5. Clicking through the real game window, if the app allows it. Only when nothing else works: it is slow, uses a lot of
   the limit, and is no good for fast play.

- **Worth a test:** things with a clear right answer that other things rest on. Does it start, do two players see each
  other, does the wall stop him, does the shot count, is the item there exactly once after a restart.
- **Not worth one:** feel, fun, looks, and things that are still changing every day. Ask him, with one clear question.
- Keep few tests. Add one when a bug comes back or when much depends on it. The quick ones belong to the check command
  (under two minutes), the long ones to the milestones in `docs/TECH-RULES.md`.
- A test proves only what it measures.
- The test mode must not be a way to cheat: leave it out of the version for the friends, and the server never accepts its
  commands from a normal player.

## When this happens

| Situation | What usually helps |
|---|---|
| A build or test prints a lot | Send it to a file and search the file for the first error. `tools/keep-simple.ps1 -Run` already writes the file |
| A build fails with hundreds of errors | Fix the first one and build again. Most of the others follow from it |
| Something must be found in the project | Search for the name first, then read only those lines. Read whole files only when they are short or will be changed |
| The search would go through many files, or a long log or document must be read | The helper `scout` reads it cheaply and returns a short answer, which keeps this chat small. Not for small things |
| A level or scene file is huge | Search it for one object name. For more, let the engine print a short list |
| Model, picture, sound, compiled file | Do not open it as text. Look at size, name and one small picture |
| The first big files, or many models and pictures | Decide about Git LFS before they are saved, because moving them later is messy. GitHub refuses files over 100 MB |
| How it looks matters | One small picture, about 1000 pixels wide, of the part in question. Pictures stay in the chat and are paid for again. Often it is cheaper to ask him what he sees |
| A question about an engine function | The entry for that one function, for the installed version. Not the whole manual, not from memory |
| An add-on is used | Read its short guide and the functions it offers, not its inside |
| A task touches many files, or there are two ways to do it | Plan first and let him say yes (the app has a Plan mode). It costs a little and prevents building it twice |
| The same thing is built or imported again and again | Find out what makes the engine start from zero, for example a deleted cache or the app's "Worktree" switch, which makes a fresh copy without the caches. Leave that switch off |
| A server, a game or a watcher runs and does not end by itself | Run it in the background, read only the end of its log, stop it afterwards |
| A friend sends a crash report | Take the first error and the few lines around it, not the whole file |
| The chat gets long in the middle of a task | At the next working step, save with a handover note and open a new chat. If that does not fit: `/compact` and say what must be kept |
| He comes back to a long chat after an hour or more | A new chat with the handover note. Going on makes Claude read the whole old chat again at full price |
| Fixes in one place keep breaking another | The code has become tangled. Ask `expert` once what to tidy, then do that as one small task of its own |
| Something was explained for the second time | One line into `docs/ENGINE-NOTES.md`. Take out a line that is no longer true |
| A tool joins: Blender, a database, a server program | A short first look for that tool only: what it makes, what it prints, how it reports an error |
| The engine or an add-on gets a new version | A task of its own on a branch. Read only the part about changes, run the check before and after, correct the notes |
| Work was slow or used much of the limit | Ask once why: too much read, too much printed, or done twice? Change that one thing |
