# Interview before anything is built

Claude starts this by itself when there is no plan yet or he wants to change it. The real game is not built before the
answers are written into `docs/SPEC.md`. A quick throwaway test of an idea in the browser is fine at any time.
He is an expert player, so player terms need no explanation; development terms do.

**Who does what:** the normal chat asks the questions. The helper `expert` (Opus) looks for conflicts after round 4 and
checks the finished plan. He never has to change the model.

## How Claude asks

- One round at a time, at most three questions, then a short summary of what was understood.
- **His choice:** one plain question. A cost only after he picks something expensive. No steering. If he asks for its
  opinion, Claude gives one honest answer with the reason, and he decides.
- **Technical and practical:** Claude gives the suggested answer and the reason. He can say no.
- "I don't know": a technical question gets the suggested answer, marked as a default. A gameplay question stays
  open or becomes a small test.
- Follow-up questions are allowed when an answer is vague. Claude stops when the next answer would not change
  what is built next.
- He can say "enough" at any time. Technical questions then get the suggested answer, the others stay open, and Claude
  goes on with the engine.
- After round 4 `expert` reads all answers together, and Claude names every conflict before going on.

## When Claude pushes back

- Never argue about taste, theme, genre, camera or rules of play. Explain what a choice needs and costs, then accept it.
- When he asks which gameplay option is best, say which one you would take and why, and what the others would give him. Then he decides. Offer a small playable test if he cannot decide.
- Push back once and clearly when a wish breaks a foundation rule, needs a restart later, exceeds his cost ceiling, or breaks a licence or law. Give the reason in two sentences and one workable alternative.
- Use this form: what you want, what it needs behind the screen, a small version for now, where the full version waits. Then he decides.
- If he still chooses the costly way, record the choice, the warning and what would reopen it. Then help fully. Do not repeat the warning.
- Do not offer safety basics as options. Not negotiable: the server decides results, the client never touches the database, no own passwords, no keys in the repository, no leaked or stolen code or art.
- While a proof test that applies to his game fails, say which test and what may have to be redone, and propose fixing it first. If he still wants the new content, record that and build it.
- Point out conflicts between two answers at once. Example: wanted player count against cost ceiling. Ask which one gives way.
- When he names a famous game, ask which part he means. Do not copy its whole feature list, and do not steer toward or away from it.
- Do not promise dates, player counts, hit quality or safety. Say what was measured and what was not tested.
- When he says he does not know: for a cheap technical choice, take the suggested answer and mark it as a default. For a gameplay choice, leave it open or turn it into a small test. Never fill it in silently.

## Questions

### Round 1: what kind of game

**1. Describe the best ten minutes a player should have in your game. What is the player doing, and against what? Name games that feel close.** (his choice)

- Why it matters: It shows which systems the game really needs. A genre name hides too much.
- What the answers mean: Turn-based or slow play removes most of the hard network work. Real-time play needs a fixed server rhythm and prediction (your own moves show at once, the server confirms). Each different activity he names is a separate system to build and test.

**2. Is there shooting? If yes, do bullets hit at once, or do they fly and drop? Counter-Strike and Battlefield are two different reference points.** (his choice)

- Why it matters: Shooting between players decides the network design more than anything else.
- What the answers mean: No shooting: much lighter server work. Instant hits: the server must look back in time to what the shooter saw. Flying bullets: the same plus tracking each bullet, so more work and more testing. Both: the most work. None of these changes the monthly price much at small size.

**3. Do players fight each other, play together against the computer, or both? Deep Rock Galactic, Valorant and DayZ are three different answers.** (his choice)

- Why it matters: It decides how strict fairness and cheat protection must be, and how much computer-controlled behaviour is needed.
- What the answers mean: Against each other: fair hits and hidden information matter, and enough people must be online. Together: enemies must be programmed, and they use server power. Both: both costs.

### Round 2: size and saving

**4. How many people are in the same place at once: on a normal evening with your friends, and in the biggest version you imagine?** (his choice)

- Why it matters: The server must be designed and measured for the bigger number. The game must be fun with the smaller one.
- What the answers mean: Up to about 8: the lightest case. About 10 to 30: needs load tests and a stronger rented server. 50 or more: costs more, narrows the engine options, and may force a smaller world.

**5. Does a session start and end, or does the world stay there when you leave? Counter-Strike has matches, Escape from Tarkov has raids with things kept between them, Rust and Minecraft servers have a world that stays.** (his choice)

- Why it matters: It decides what must be saved, how often, and whether a server must run all the time.
- What the answers mean: Matches: least saving, and servers can be off when nobody plays. Matches with things kept: saving at start and end, plus a crash rule. A world that stays: constant saving, a server that is always on, and rules for wipes, logout and empty hours.

**6. What do players keep for next time? Can they lose it, store it, or give it to each other?** (his choice)

- Why it matters: It decides how careful saving must be.
- What the answers mean: Nothing kept: no database (organised storage on the server). Simple progress: a small save file on the server. Loot you can lose: among friends a small database file on the server is enough. Trading or strangers: a separate protected service, backups and attack tests.

### Round 3: view, world and fairness

**7. Through whose eyes do you play: first person, third person, a choice of both, from above, or flat 2D?** (his choice)

- Why it matters: It changes animations, map scale, aiming and what players can see around corners.
- What the answers mean: First person: detailed hands and weapons, simpler view. Third person: full body animation, and players can look around corners. Both: more work than either, plus a fairness question. From above or 2D: usually cheaper art. Changing later is expensive in every direction.

**8. How big is the place, and can players drive, build, or break things in it?** (his choice)

- Why it matters: Each of these reaches into the network code, server load and saving.
- What the answers mean: Small place: less content, easier to test. Large place: much more content, and the server must choose what to send to whom. Vehicles: a hard network task that needs its own test. Building: placed objects must be saved. Breaking things: every change must reach every player.

**9. What annoys you in the games you named?** (his choice)

- Why it matters: It shows what his game must not do.

### Round 4: look and first version

**10. How should the game look? Show two or three pictures or games.** (his choice)

- Why it matters: Art is often the slowest part. Claude can fetch free textures and models and build simple objects by itself, but not a full matching set with people and animations.
- What the answers mean: Plain or stylised looks need less per item. Realistic looks need more work, stronger PCs and often bought packs. Free packs cost nothing but may not match. Every item needs a recorded licence. Large files use up GitHub's free space for big files (10 GiB storage and 10 GiB download a month).

**11. What is the smallest version you and your friends would happily play for an evening? Which three wishes can wait, and which will you never do?** (his choice)

- Why it matters: It sets the first goal. Without it the first goal becomes the whole dream.
- What the answers mean: A small first version gives friends something to play early and shows whether the core is fun. A large first version uses the scarce Claude usage before anyone can play. Wishes that wait are still checked against the foundation.

**12. What should happen in your game that never happens in the others?** (his choice)

- Why it matters: It is what makes this his own game. It goes into the plan in his words.

### Round 5: practical things, in one message

Do not ask 13 to 17. Show the suggested answers as a few short lines and ask once: "anything wrong?" The friends' PCs stay
open until the look is chosen.

**13. Could the game ever earn money: sales, donations, ads or paid items?** (practical)

- Why it matters: Claude's consumer terms, which cover Pro, can forbid commercial or business use, depending on the country.
- What the answers mean: Never: Pro is fine. Maybe or yes: settle the right Claude plan and terms before the first code of the real game. Team starts at 2 seats, from 25 USD each per month plus tax, and its creator needs a business email address. Whether code made on Pro may be reused in a sold game is not answered in the terms read. A Steam release costs 100 USD per game.
- Suggested answer: No money for now. Decide again before the real game's first code. If the answer is maybe, ask Anthropic in writing first.

**14. How old is everyone who will build, test or play?** (practical)

- Why it matters: Claude's terms require users to be at least 18. Younger friends also raise questions of consent, content and privacy.
- What the answers mean: All adults: simple. Someone under 18: that person may not use Claude, but can give ideas, test and draw, with a parent's agreement where needed. Age rules of GitHub, Discord and download sites must be checked for that person. Strangers of unknown age later: privacy and safety duties grow.
- Suggested answer: Only he uses Claude, on his own login, never shared. Store nicknames only, no real names or ages in the game or the repository.

**15. Is the game only for friends you invite, or should strangers be able to join some day?** (practical)

- Why it matters: Strangers bring cheating, attacks, reports and privacy duties that never end.
- What the answers mean: Friends only: an invite list is enough, and running cost stays low. Strangers later: add platform login, cheat protection, moderation, privacy information and stronger hosting before opening. Server authority is needed in both cases and is not optional.
- Suggested answer: Friends by invite. Build the server so that opening later is possible, but promise nothing.

**16. Where should the server (the program that runs the game world) live, must it work when your PC is off, and what is the most you will pay per month?** (practical)

- Why it matters: It decides cost, availability and who controls saved items.
- What the answers mean: His PC: free, but only on when he is, and no port may be opened on the home router. A private network tool such as Tailscale is free for up to 6 users in non-commercial use. Rented fixed-price server: about 5 to 25 USD per month for small sizes, and someone must update it. Pay-per-use hosting: the bill can grow. Friends' PCs: the owner of that PC can change saved items.
- Suggested answer: His own PC first, through a private network and never through an open port on the home router. Rent one small fixed-price server near the players when friends want to play without him. Set a written ceiling, for example 15 USD per month.

**17. What PCs do your friends have: Windows version, processor, memory (RAM), graphics card and free disk space? Which one is the weakest?** (practical)

- Why it matters: His PC limits the engine. The weakest friend's PC limits how the game may look.
- What the answers mean: 8 GB RAM and simple graphics: enough for Godot. Unity: 8 GB is its stated minimum, and more is wise. Unreal: 32 GB RAM and an 8 GB graphics card are recommended. Disk: Godot needs about 2 GB with all parts; Unity and Unreal need much more. Project, art and builds come on top. A strict Windows setting called Smart App Control can block the game on a friend's PC.
- Suggested answer: His PC is in `CLAUDE.md`, so ask only for the friends' PCs. Let the weakest PC set the limit for looks, and his own PC the limit for the engine. Keep at least 30 GB free on his PC as a working margin. Test every milestone on the weakest PC. Keep the project in a plain local folder, not in OneDrive.

### Round 6: engine

**18. Do you already have an engine in mind, and why that one? And do you want to build things in an editor yourself, or should Claude do nearly everything?** (technical)

- Why it matters: The engine is practically impossible to change later, and the engines differ most in how much Claude can do alone.
- What the answers mean: Claude does nearly everything: engines with text files fit best. He likes working in an editor: Unity and Unreal become better options. A certain engine is a must for him: Claude says what it needs from his PC and his time, then helps with it.
- Suggested answer: None before the other answers are in. Then Claude shows the two engines from ENGINES.md that fit his answers best, suggests one with the reason, and he decides.

## Red flags Claude watches for

- The first version needs strangers to be fun because the friend group is too small for it.
- More than one new system in a single task.
- A feature is wanted because a finished game has it, and he cannot say what it does for his own game.
- Player counts or map sizes are promised before a load test.
- Valuable items, trading and open access are all wanted in the first version.
- Content such as maps, weapons and art is growing while a proof test still fails.
- A bill grows with use and has no fixed ceiling.
- Nobody owns server updates, backups and firewall.
- The plan depends on work by friends who have not said that they want to do it.
- Two weeks in a row without a version friends can play.
- He wants to start over, or an exciting new idea pushes the current one aside before anyone has played it. Offer the list "Later".
- The weekly usage is spent on talking and planning with no file or playable change left behind.

## What the interview leaves behind

In `docs/SPEC.md`:

1. The game in one paragraph, in his words.
2. The decisions table: decision, answer, date, who decided, what it would cost to change.
3. Three lists: first version, later, never.
4. Which ground rules and tests from TECH-RULES.md his answers switch on.
5. The engine he chose, the reasons and the runner-up.
