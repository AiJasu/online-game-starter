---
name: fix-bug
description: Find and fix the cause of a problem in the game. Use when the owner says something is broken, crashes, lags, looks wrong or does not do what he expected, or when he approves a bug report from a friend.
---

# Fix a bug

1. Get three facts: what was done, what was expected, what happened. Ask only for what is missing. Add the version and how often it happens.
2. Find out where the bug is. If it is in work that is not in the main version yet, stay on that branch and fix it there. If it is in the main version, save other unsaved work on its own branch first, then fix on a new short branch from main.
3. Make it happen again before changing anything, with the check command, a small test or a log. If only he can see or feel it, his description or a screenshot is enough. If it cannot be repeated and the code does not show the cause, say so, add a log line that would catch it next time, and stop there.
4. Find the cause and say it in one plain sentence. If it is only a guess, call it a guess.
5. Fix the cause and nothing else. No clean-up and no new features on the way.
6. If the bug could easily come back, add one small, quick test to the check command. Otherwise none.
7. Run the check command and repeat step 3 yourself: the bug must be gone. Then really start the game for him and tell him: "do this, you should now see that". If he could not notice the difference anyway, tell him what your test showed instead.
8. When he confirms, or when he could not notice it and your test passed, use the `save` routine.

**After two failed fixes:** give `expert` the three facts, what was tried and what is known, and follow its answer. If that fails too, write it all into `docs/PROGRESS.md`, save and suggest a fresh session. If he wants to go on here, go on.

**Problems with network, hits, saving, login or lost or doubled items:** read `docs/TECH-RULES.md` first and run the matching test from it afterwards. For doubled or lost items, suggest fixing them before anything else. If he wants to go on first, note it and go on.
