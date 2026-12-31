# Setup spec: a first online game built with Claude

Status: draft, 2026-12-26. Prices and plan rules were checked on that date.

This describes the setup, not the game. Genre, camera, match form, saving, map, features and the engine
are the owner's decisions. Claude asks him about them in the interview ([INTERVIEW.md](INTERVIEW.md)),
adapts to his answers and suggests what fits, before anything is built.

## 1. People and roles

| Who | Does what | Needs |
|---|---|---|
| The owner of the game ("he") | Decides what the game is, runs Claude, approves every request, plays each new version | Claude Pro, a Windows PC, GitHub if he wants it |
| The other friends (1 to 5, perhaps up to 10 testers) | Test, write ideas, bugs and changes into the shared Google Doc | A Google account, an itch.io account and a Windows PC. No GitHub |
| Claude | Asks, plans, explains, writes the code, runs the checks, keeps the notes. Its helper `expert` looks at networking, saving, login and server first | The files in section 4 |

The owner is an expert player and new to development. Claude talks to him in player terms and
explains only the development side. It also questions him: if a wish makes the game much bigger,
less safe or impossible to change later, Claude says so before building.

## 2. Accounts and money

- **Claude Pro, monthly, 20 USD plus tax.** It includes Claude Code with Sonnet and Opus. There is a
  five-hour limit and a weekly limit, shared with normal Claude chat.
- **One account per person, 18 or older.** Friends may not use his login. They write their ideas, he
  runs Claude.
- **Usage credits switched off** (Settings, Usage), so the bill cannot grow.
- **"Help Improve our AI models" switched off** in the privacy settings. Data is then kept 30 days, not up to 5 years.
- **No `ANTHROPIC_API_KEY` on his PC.** If it is set, Claude Code bills that key and not the subscription.
- **GitHub Free** is enough, and only needed for an online copy or friends who build. No payment card on the account means no surprise bill.
- **Server:** nothing at first. Later one small server at a fixed price (section 9).
- **Selling the game:** the terms of the personal plans can forbid "commercial or business purposes", depending on the country.
  A free game with friends fits. Moving to Max later does not change this, because Max is a personal plan
  too; Team (at least two people, 25 USD each a month, needs a business email address) or an API key falls
  under the business terms.
  The terms do not say whether work made earlier on Pro may be sold after such a move. So he asks
  Anthropic before the real game starts if he may ever want money from it.

## 3. Claude settings

| Setting | Choice | Why |
|---|---|---|
| Program | Claude desktop app, Code tab, plus Git for Windows and the GitHub tool `gh`, signed in as him | No terminal needed, changes are shown visually |
| The chat | Sonnet, medium effort. It talks, builds, tests and saves | Claude Code starts with Opus on Pro, which uses up the limit faster |
| Helper `expert` | Opus, high effort, reads only. Plans or checks networking, hit registration, saving, login, the big plan, and a bug the chat failed twice | These are the places where a cheap mistake forces a restart. It gets one question and gives a short plan, so little of the limit goes to Opus |
| Helper `scout` | Haiku, low effort, reads only. Long searches, logs and documentation | The cheapest model reads the long text, the chat gets a short answer |
| Permission mode | Auto. It asks for uploads, new packages and changes to a repository. Blocked is only what could leak or destroy something (appendix) | A few clear questions beat constant ones |
| Bypass permissions | Blocked | Removes the safety net |
| Safe for streaming | Always on. Claude stays out of his private folders, never shows passwords, addresses or real names, and says when to hide the screen ("Safety" 8 in `CLAUDE.md`) | He may stream the development, and nobody remembers to switch such a thing on. The rules lower the risk; what other programs show, such as pop-up messages, stays his job |
| Long chats | A fresh chat for each bigger task, not for small tweaks. After saving a finished task Claude writes a handover note and suggests a new session or `/clear`. Anything longer is shortened automatically at 200,000 tokens | Long chats cost more on every message |
| Extras | Only the Google Drive connector, for the friends' document, and, if he has Chrome and wants it, Claude's Chrome extension for trying quick tests. No plugins, and normally one helper at a time | Each one costs usage or adds risk. The connector can see everything in its Drive, so he signs in there with a Google account made only for the game |

**Why Sonnet for every day:** at medium effort the newest Sonnet solves 47% of a hard coding test and the newest Opus 56%,
but every token on Opus costs twice as much. Older versions cost the same or more and solve far less. (FrontierCode 2.0,
Anthropic's own figures, December 2026.)

**These are starting values, not limits.** He can pick any model, effort or ultracode in the menu, and that choice counts.
On a small plan Claude says once what it costs. It looks up the plan and what is left only when that would change
something (`CLAUDE.md`, "Model and effort"). Everyone uses their own account.

**Each time he works:** open the Code tab, new session, folder `C:\dev\game`, Sonnet, Medium, Auto. The app may remember an
earlier choice in the menus. Then just say what he wants, or "what is next?". Esc stops Claude.

**To make the limit last:** put a new wish into one message (what, where, how it should feel) instead of ten small
ones. Small tweaks afterwards may come one by one. When Claude says the task is saved, open a new session or type `/clear`, then say "what is next?". Nothing is lost:
the handover note in `docs/PROGRESS.md` tells the new chat where to continue.

**The model:** he does not have to change it, but he may. The helpers bring their own. Claude Code also has `opusplan` (Opus
in Plan mode, then Sonnet). It is not the start value, because every change between the two reads the whole chat again.
`/advisor` ends for subscriptions on 5 January 2027, so nothing here uses it.

**What others report on Pro** (few reports, December 2026): one to three hours of steady work per five-hour window, more with
short chats and small tasks. Several helpers at once empty it fastest.

Windows has no built-in sandbox for Claude Code. The rules below reduce the risk; they do not remove it.

## 4. Files in the game repository

All of these are ready in the downloaded kit and are copied during the setup.

| File | Purpose |
|---|---|
| `CLAUDE.md` | The rules Claude follows, how to start and test the game. 180 lines at most |
| `.claude/settings.json` | Model, effort and permissions (appendix) |
| `.claude/skills/` | The six routines below. Each describes when it fits and leaves out `disable-model-invocation`, so Claude can start it itself |
| `.claude/agents/` | The two helpers `expert` and `scout` (section 3) |
| `docs/START-HERE.md`, `docs/FRIENDS.md` | The short steps for him and for his friends |
| `docs/CLAUDE-SETUP.md` | The setup and the way to the friends, step by step for Claude, with help when something goes wrong |
| `docs/SETUP-SPEC.md` | This document |
| `docs/INTERVIEW.md`, `docs/ENGINES.md` | Read by `/interview` |
| `docs/LEAN-GUIDE.md` | Suggestions for keeping the work small with the chosen engine: what to read, what to leave alone, short output, cheap checks, testing in the game without him. Read once when the engine is chosen, later only the row that fits |
| `docs/engine-facts/` | One page per engine with its folders, logs, commands and traps, looked up at the makers' pages. Claude reads only the page of the chosen engine |
| `docs/ENGINE-NOTES.md` | What Claude found out about the chosen engine, at most 40 lines. Loaded in every chat, so nothing has to be found out twice |
| `docs/TECH-RULES.md` | Read before work on network, saving, login or the server |
| `docs/SPEC.md` | What the game is, the decisions table, what is not in this version. Written by the interview |
| `docs/PROGRESS.md` | One page, rewritten each session: what works, what is next, and the handover note for the next chat |
| `docs/CREDITS.md` | Assets and libraries from outside the group, with source and licence |
| `tools/check-secrets.ps1` | Stops a save when it finds a key, a password, an email or a server address. It knows common shapes only, so Claude also looks itself |
| `tools/get-art.ps1` | Fetches free textures and models from Poly Haven and writes down the source |
| `tools/sound/` | Makes sounds from free recordings with ready recipes: shots, steps, doors, explosions and more. Knows about 140 good recordings and 24 recorded guns, and writes down the source |
| `tools/texture/` | Makes concrete, metal and other plain surfaces by code, puts damage on fetched ones and makes signs look old |
| `tools/model/` | Turns a short list of parts into a finished model for the engine, with a check and a picture, in about a second. Needs Blender |
| `tools/unity/` | Only for Unity: compiles, lets a bot play, takes a picture and builds, each with one command. Deleted when another engine is chosen |
| `tools/keep-simple.ps1` | Gives long jobs a time limit and, once per save, names what became too slow or too big. Says only FINE when all is well |
| `.gitignore` | Keeps secrets, saves, databases and build output out. Made before the first code |

**He just talks.** Claude recognises which of these six routines fits and starts it by itself.
The names are optional shortcuts; he never has to learn them. Uploads ask him first in every case.

| Routine | Claude starts it when | What Claude does |
|---|---|---|
| `/interview` | There is no plan yet, or he wants to change it | Asks the questions, pushes back where needed, suggests an engine, writes `docs/SPEC.md` |
| `/start` | A session begins without a clear task, or he asks what is next | Reads the notes and what is new in the Google Doc, proposes one task in plain words, waits for a yes |
| `/art` | Something should look or sound better, or the grey boxes work and the looks come next | Makes or fetches the texture, model or sound, puts it into the game, writes down the source |
| `/save` | A task is finished, he says it is good, or he wants to stop | Runs the check, looks for secrets, shows what changed and commits. If it is tested and, where he could notice it, played: merges it into the main version, gives it a version tag and asks before uploading. If not: uploads only the working branch. Updates the notes |
| `/fix-bug` | He says something is broken or behaves wrong | Reproduces the bug first, fixes the cause, changes nothing else |
| `/release` | He wants the friends to get or test the new version | Builds the main version, checks that the folder holds only the game, asks, then uploads it for the friends |

## 5. Rules Claude follows

They are in `CLAUDE.md` of the game (in this kit: `starter/game/CLAUDE.md`), so they are written down only once. Only its
part "Safety" is fixed. The rest are defaults: if one slows him down or he wants it another way, Claude does it his way.

These are instructions, so Claude can still get them wrong. The permission settings are the harder limit.

## 6. GitHub: one private repository

GitHub is his choice. Without it the same Git repository lives only on his PC, and he can add GitHub any day.

`game` holds the code, the rules and the notes. At first only the owner is in it. Whoever later builds is invited.
Who else gets access is his decision.

Friends who only test and have ideas do not need GitHub. On a free personal private repository everyone who is invited
can also change the files, so invite only people he would let use his PC: a change to `.claude/` can start programs
there. Before he takes in someone else's change to `.claude/`, `CLAUDE.md` or engine add-ons, Claude reads it without running anything and
tells him what it does.

**Free private repositories lack** protection of the main version, scanning for secrets and blocking of
uploaded secrets. The `/save` check and the permission rules stand in for these. GitHub Pro (about 4 USD
a month) adds the protection of the main version; it is worth it once a second person builds.

**Settings to make once**
- The repository: Private. Invite by exact username.
- Every account: authenticator app plus passkey, recovery codes stored offline.
- Email settings: keep the address private and block uploads that expose it. Git on his PC then has to use the
  private address GitHub gives him, otherwise the first upload is refused.
- Security updates (Dependabot) on. GitHub Actions unused until needed.
- When a friend leaves: remove access and change shared secrets. Copies on their PC stay with them.
- Once a month: a full copy of the repository with its history, stored outside GitHub. Claude can make it.

## 7. How the friends work together with one Claude

1. A friend writes a line into the shared Google Doc "Game ideas", under Ideas, Bugs, or Change or remove. Everyone has a
   Google account, so the friends need no new one. The document is shared only with the group.
2. The others comment there.
3. The owner asks what is new. Claude reads the document and sums up what is new. It never writes into it.
4. **The owner names what gets built, in the chat.** A comment in the document does not count as approval, because
   every friend can write there. What he approved is kept in `docs/PROGRESS.md`, decisions in `docs/SPEC.md`.
5. Claude builds one, he plays it and says it works. Claude saves it.
6. He says the friends should get it. Claude sends them the new version after his yes. They test it together, for example once a week.

**Finished art and sound** a friend sends to the owner directly. He puts the file into `C:\dev\incoming` and tells
Claude. At most 25 MB. Allowed: pictures, 3D models and sounds (png, jpg, glb, fbx, wav, ogg, mp3).
Not allowed: programs, scripts, zip files or engine files, because those can carry code. Claude copies only that file
into the game. Nobody has to be credited or sign anything: it is a group of friends.

- **Real time:** Claude does not notice new lines on its own. Automatic triggers exist, but they spend
  the small limit on text nobody has checked. Reading the list at the start of a session is enough.
- **In parallel:** the friends can do art, maps on paper, sound, testing and bug reports at the same time.
  Claude does one task at a time, because every parallel session uses the same limit.
- **When a second friend gets Claude:** own Claude and GitHub account, invited to `game`, own branch, different part of the game, merged the
  same day.

## 8. Engine, trial game and foundation

### Engine: chosen with him, after the interview

No engine is picked in this spec. [ENGINES.md](ENGINES.md) holds everything found about Godot, Unity, Unreal,
Roblox and quick tests in the browser. After the interview Claude shows him the two that fit his answers best, suggests one
with the reason, and he decides.

| Engine | Strong when | Hard when |
|---|---|---|
| Godot | Claude should do nearly everything, the PC is weak, costs must stay low | Hit registration must be perfect from day one, graphics must be realistic |
| Unity | Shooting between players matters most and ready parts are welcome | He wants no work in the editor. AI tools may only use its command line, and that rule can change |
| Unreal | Realistic graphics matter most and the PC is strong | Claude should do nearly everything. Its server and level files need much work by hand |
| Browser | A quick test whether an idea is fun, at any time, also before the interview | The final game, which is meant to be a downloaded PC game |
| Roblox | The friends already play it and the least technical work matters | He wants his own server, own look or own rules |

- If he already has a favourite, Claude says what it needs from him and his PC, and then helps with it.
- If two are close, the same tiny grey-box test is built in both, and he judges how it feels.

### Trial game, only if he wants one

A small throwaway game that shows whether the team, the tools and the engine work. He picks its theme and rules, and he can
change every limit below. Without one he starts straight with the real game, in the build order further down.

**Limits:** same engine as the real game, one map, one mode, at most 4 players, at most 5 features, plain
shapes. No accounts, shop, trading or chat. A stop point set in advance, for example 15 tasks.

**It has to show**
1. Friends on different home connections play a full round on a separate server.
2. A friend without tools can install it and get an update.
3. One command builds the game, plays it with two bots and prints pass or fail.
4. He can do the whole cycle alone: ask, plan, build, play, save, go back to an older version.
5. How much of the weekly limit one task uses.
6. Only if the real game needs it: fair hits with delay, items that cannot be doubled, a vehicle under delay.

**Afterwards**

| Result | Next step |
|---|---|
| Tests pass, friends played two evenings and want more | Go on to the real game: in the same repository, or in a new one if a clean start is better |
| Tests pass, but tasks often break things or use up the limit | Smaller tasks, then repeat one |
| One test still fails after two redesigns | Try the same test in the runner-up engine |
| No playable round after the task limit | Shrink the real game |
| He did not enjoy the work | Stop and talk. The trial was cheap |

For a new repository, Claude repeats steps 6, 7, 8, 10 and 11 of CLAUDE-SETUP.md with a new name and folder in every command. Then copy from the trial:
`.gitignore`, `docs/SPEC.md`, `docs/CREDITS.md`, `docs/ENGINE-NOTES.md`, the section "Commands and engine" of `CLAUDE.md`
and the Google Doc link. Put the new repository name into `CLAUDE.md`.

### Build order: grey boxes first, looks last

Small steps. The next step starts when the current one plays well.

| Step | What is made | Go on when |
|---|---|---|
| 1a. Two players | Two grey boxes that see each other move through a server, in two windows on his PC | It works |
| 1b. Grey boxes ("greybox" or "blockout") | Plain grey shapes for the map, players and objects. The one thing he wants to be fun comes first, then a friend on another PC, then rules, sizes and distances | It works with friends and is fun without any looks |
| 2. Simple models | Rough models in the right size replace the boxes | Everything is easy to recognise and still plays the same |
| 3. Better models | Improved shapes and animations | The models are good enough to keep |
| 4. Textures | Surfaces and colors, then better ones | The style is the same everywhere |
| 5. Light and effects | Shadows, reflections, post-processing | It runs well on the weakest PC in the group |

- **1a comes first** because a game that gets its network later has to be rewritten in large parts. For the friend a quick
  zip is enough (`release` routine), itch.io is not needed yet.
- **Friends play the grey version,** about once a week when there is something new. More maps and models rarely save a game
  whose main action is not fun. Better change that action, or stop early.
- When step 1 is finished for the whole game, take one object or one room through steps 2 to 5 before doing the
  rest. That shows how much work one piece takes and whether the style works on everyone's PC.
- Sizes and hit shapes are settled in step 1. Changing them after step 3 means redoing models.
- Simple test sounds can come in at any time.

### Textures, models and sounds: free, legal and without work for him

He says "make this wall look like old concrete". Claude does the rest and shows it in the game.

| Need | Way | Licence |
|---|---|---|
| Signs, plain surfaces, and rust, rivets and damage on metal | Claude makes them with code | His own |
| Concrete, metal, bricks, wood, ground and other realistic surfaces | Claude fetches them from Poly Haven, or ambientCG | CC0: free for everything, no credit needed |
| Ready models, realistic | Poly Haven | CC0 |
| People with movements, simple look | Claude fetches KayKit; Quaternius with one click from him | CC0 |
| Sounds | Claude mixes free recordings (Freesound, Free Firearms SFX Library) with a few layers from code. Code alone sounds cheap | CC0 |
| Own simple objects: crates, doors, walls, furniture, simple weapons | Claude lists the parts, `tools/model/` builds them in Blender, which is free, and Claude checks the preview picture | His own |

- **Limits:** people, animals and their movements do not work well this way. Those come from finished CC0 packs or from
  a friend. Opus is clearly better at building shapes than Sonnet (91% against 82% in Anthropic's test BenchCAD 2.1).
- **AI picture and model services** only after a yes. Their free plans often limit the use or need work by hand.
- **No long renderings.** The game needs the model, not a beautiful picture of it. Every Blender job has a time limit.

### Ground rules that prevent a restart

| Rule | When |
|---|---|
| A separate server decides every result. The player's game only sends wishes | Always |
| The server is built from the first playable version, also when it runs on his own PC | Always |
| The game runs at a fixed pace, not tied to the picture rate | Real-time games |
| The server looks back to what the shooter saw, with a limit | Shooting between players |
| The player's game never touches the database and holds no password or key | Anything is saved |
| Every item is one row with one owner. Every move happens completely or not at all | Items have value |
| A repeated request does nothing new. Every change is recorded | Items have value |
| A character is on one server at a time | Several servers |
| Player text never becomes part of a database command | A database exists |
| Own passwords are never stored. Invite keys first, Steam or Discord login later | Players are recognised |
| One server program that can run many copies | Always |
| Backup every day, and a restore is tried | Saved things have value |

Together these guard against the best-known ways to inject database commands, double items or create them from
nothing. It is a recommended design, not a guarantee, and it counts only after the item attack test has passed.
The full list with test values is in [TECH-RULES.md](TECH-RULES.md); Claude reads it before work on the network,
saving, login or the server.

### Size check

Each wish is marked as content (more maps), a system (new rules) or a service (must run and be guarded
all the time). Services cost the most. He sorts the wishes into first version, later and never.

A small multiplayer game that friends enjoy is realistic. The breadth of the big commercial games is not a
realistic first goal: BattleBit took three self-taught developers about six and a half years to early access.

## 9. Getting the game to the friends, and the server

This part is for a downloaded game. A browser or Roblox game does not need the itch.io steps.

- **Sharing:** a closed page on itch.io, a large free website for small games. Only people with a key see it. The code
  stays on GitHub; the friends get only the finished game.
- **Updates:** Claude uploads a new version after his yes. Each friend has the free itch app, which looks for updates
  when it starts and every half hour and installs them by itself. The key must be claimed with the friend's own itch.io
  account, otherwise the app does not see the game. Nobody has tried this with a closed page for this kit yet, so step
  7 there tests it. The steps are in [CLAUDE-SETUP.md](CLAUDE-SETUP.md), part 2, and for the friends in
  [FRIENDS.md](FRIENDS.md).
- **Rules of itch.io:** whoever publishes is 18 or has a parent's permission, players are over 13, and the page says that
  AI helped to make the game. At most 30 GB.
- **Windows will warn** about an unsigned game. Where Smart App Control is on, Windows blocks it. Then that friend
  can only play if he decides himself to turn it off on his own PC. Nobody pressures him, and nobody turns
  their antivirus off.
- **Version check:** the server refuses an old version and says "please update".
- **Where the test server runs is his decision,** his own PC or a small rented server. The interview asks. Suggested order:
- **Server, step 1:** on his own PC while testing alone.
- **Server, step 2, playing with friends:** still on his PC, through a private network tool such as Tailscale (free for up
  to 6 people, not for business). No port is opened on the home router. By default everyone in that network can reach his
  whole PC, so before the first friend joins, Claude and he limit its access rules to the game's port.
- **Server, step 3, when friends want to play without him:** one small rented Linux server near the players at a
  fixed monthly price, roughly 5 to 15 USD for 2 to 4 GB of memory. Check the contract length and the setup fee: the
  lowest prices often need 6 months or more.
- **Someone must look after the rented server:** updates, firewall, backups. Decide who before renting it.
- **Services that start servers automatically** wait until there are real strangers to serve.

## 10. Legal and fair

| Always fine | Ask first | Never |
|---|---|---|
| Own code and own art | Assets that need credit, or bought assets | Names, characters, maps, logos or sounds from other games |
| CC0 assets, first from Poly Haven, ambientCG, KayKit and Freesound | AI image, music and voice tools (check that plan's terms) | Ripped, leaked or "found on Google" files, leaked source code |
| Libraries under MIT, BSD or Apache | GPL code or code without a licence | Shared Claude or GitHub logins |
| General game rules and ideas with own names | Discord login, accounts, chat, statistics | Paid loot boxes, gambling |
| | Letting strangers in, publishing anywhere | Making the repository public without a check |
| | Anything that brings in money, donations included (section 2) | |

- **Bought assets:** a store licence can be per person. Check before putting them in a shared repository.
- **Between the friends:** nothing formal. Only if the game may ever earn money, talk about who gets what first.
- **Strangers change everything:** privacy notice, deleting accounts, ages, moderation. Stop and plan first.
- **Real lawyer:** when money, strangers' data, a dispute or a complaint is involved.

This is general information, not legal advice.

## 11. Easy to miss

- **Project folder:** a plain folder such as `C:\dev\game`. Not the desktop, Documents or OneDrive.
- **Engine version:** fixed and written down. Everyone who opens the project uses the same one.
- **The PCs:** Claude looks up his, the interview asks about the friends'. Test on the weakest one, because a strong PC
  hides slow games.
- **Three commands to leave alone:** `/bug`, `/feedback` and `/share` send the chat to Anthropic.
- **When the limit runs out:** save early and keep a list of work that needs no Claude. The percentage is in
  Settings, Usage.
- **One person holds everything:** a second trusted person keeps the recovery codes and the monthly copy.
- **Voice and text chat:** use Discord. Building chat means moderation and privacy duties.
- **Own name for the game:** search for it before using it anywhere.
- **Cheaters:** a careful server stops invented items and impossible damage. It does not stop aimbots.

## 12. Order of work

His own steps are in `README.md` (in his game: `docs/START-HERE.md`). What Claude does in steps 2 and 6 is in
[CLAUDE-SETUP.md](CLAUDE-SETUP.md).

1. He pastes one text into Claude, which downloads this folder. No GitHub account is needed for that.
2. Claude does the rest: looks up the PC, sets up Git, `gh`, the repository, the settings and the files in section 4. The
   Google Doc comes when friends want to write something down. It also opens
   the right web pages. His part: passwords and codes, accepting terms, paying, Windows' Yes. Then Claude tests that the
   blocked commands really are blocked. Before the first upload it looks through all files once more.
3. The interview. Result: `docs/SPEC.md` and the decisions table, checked by `expert`.
4. Claude suggests an engine from ENGINES.md based on his answers. He decides. Claude
   installs the chosen version and takes a first look at it with [LEAN-GUIDE.md](LEAN-GUIDE.md): its folders, logs and
   cheapest check go into `docs/ENGINE-NOTES.md`.
5. Build the first version in grey boxes (section 8). No promised date.
6. As soon as there is a first small version: CLAUDE-SETUP.md part 2. itch's upload tool comes only from itch's own page.
   Send a second version and see whether it starts and updates on every PC (section 9).
7. Look at how it went: go on, change the engine or shrink the plan.

## Appendix: the permission rules

They are in `starter/game/.claude/settings.json`, written once for each of the two command tools (Bash and PowerShell).

- **Refused:** reading key files in the project and password lists anywhere on the PC, forced uploads, deleting a repository, making one public, showing the GitHub
  login key.
- **Asks him every time:** reading in his Desktop, Documents, Downloads, Pictures, Videos or OneDrive, uploads to GitHub and itch.io, installing something new, creating or changing a repository,
  throwing away work (`reset --hard`).
- **Everything else** goes through without a question from these rules. The app's Auto mode still does its own check.

The mode "Auto" cannot be set in this shared file. He picks it once in the app.
The text rules can be sidestepped by a differently written command, so they are a brake, not a wall.
