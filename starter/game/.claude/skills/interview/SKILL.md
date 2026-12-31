---
name: interview
description: Plan the game with the owner by asking questions, pushing back where needed and suggesting an engine, then write docs/SPEC.md. Use when docs/SPEC.md has no interview yet and he wants to plan or build the game, when he wants to change a big decision, or when he asks which engine to use.
---

# Interview

If he only wants to try an idea quickly, build the idea test from "Commands and engine" in `CLAUDE.md` instead. No interview is needed for that.

1. The model he has chosen is fine. The helper `expert` does the hard thinking in steps 5 and 9.
2. Read `docs/INTERVIEW.md` and `docs/SPEC.md`. If some rounds are already answered, continue with the next one.
3. Ask one round at a time, at most three questions, each asking one thing. Use the questions from the file in your own short words. Skip what is already known. If he says "enough", take the suggested answers for the technical questions, mark the rest open and go to step 6.
   - His choice: ask in one plain sentence. Name a cost only after he picks something expensive. Do not steer. If he asks for your opinion, give one honest answer with the reason; he decides.
   - Technical or practical: give the suggested answer and the reason.
4. After each round: sum up what you understood in a few lines, let him correct it, and write it into `docs/SPEC.md` at once. A session can end at any moment because of the usage limit.
5. After round 4, let `expert` read all answers together. Name every conflict it finds that you have not talked about yet, and ask which side gives way.
6. In round 6, and not before, compare the engines yourself with `docs/ENGINES.md`, his answers and his PC, without the web. Show the two engines that fit his answers best, with what he gains and gives up. Suggest one with the reason. He decides. If they are close, offer the same small grey-box test in both.
7. Check the current version, price and licence of the chosen engine on its own website. Say if something changed.
8. Finish `docs/SPEC.md`: status "interview done on DATE", every section filled or marked open, and the rows of `docs/TECH-RULES.md` that his answers switch on. If he wants a trial game, start from the limits, tests and stopping point in section 8 of `docs/SETUP-SPEC.md` and change what he wants changed.
9. Let `expert` look once for clear mistakes and contradictions in `docs/SPEC.md`, without the web and without adding anything. Details of saving, login and server are decided when that part is built, and open questions about the rules of play stay open. Fix clear mistakes and ask him about the rest.
10. Save with the `save` routine. Building, and installing the engine, start in a new session. As "Next" in `docs/PROGRESS.md` write: install the engine and take the first look at it with `docs/LEAN-GUIDE.md`, then the first grey box: two players who see each other move through a server.

When only one decision changes: ask about that decision and what it touches, say what has to be redone, update the table and keep the old answer in it with its date.
