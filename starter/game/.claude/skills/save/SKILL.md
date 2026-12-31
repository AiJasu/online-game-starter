---
name: save
description: Save the work safely - run the check, look for secrets, commit, merge when it is tested and played, and upload after he says yes. Use when a task is finished or he says it is good, when he wants to stop or take a break, when the usage limit is close, and when he wants to see, take back or bring back an older version. Not after every small step.
---

# Save

**No GitHub** (`git remote` prints nothing): do everything here except the uploads, and do not ask for one. The work is then only on this PC: say that once after the first playable version, and offer GitHub (`docs/CLAUDE-SETUP.md`, "Without GitHub") or a copy on a USB stick.

1. Run the check command from `CLAUDE.md`. If it fails, say so in one line. Broken work is saved only on its branch, never in the main version. If there is no check command yet, or it cannot run, say that nothing was checked automatically.
2. Rewrite `docs/PROGRESS.md`: one page, keep all its headings. No addresses, codes or real names.
   - If he could notice the change and has not said whether it works, ask now, not in step 6. If it goes into the main version, write the new version number at "Latest playable version".
   - Take over unchanged: "Requests last read", "Requests not decided yet", and what was tried on a bug that is still open.
   - If this save finishes a friend's wish and it is played or tested, take it off the list and tell him whose wish it was.
   - Write "Handover to the next chat" new each time, in two or three lines: what was just done, what is half done or did not work, a wish of his that still holds (such as "do not open windows by yourself"), and the first step next time. A new chat knows only what the notes say.
3. Look at `git status --short`, then stage by file or by folder, for example `git add Assets/Doors`. Never `git add .` or `git add -A`.
4. Look before every commit:
   - Run `powershell -NoProfile -ExecutionPolicy Bypass -File tools/keep-simple.ps1`. After `FINE` say nothing about it. Make a picture, model or sound that is too big smaller; leave a file that the engine needs or that is in Git LFS. For everything else after `LOOK` follow "Keep it simple" in `CLAUDE.md`. If you changed something, stage it and run the check command again.
   - Run `powershell -NoProfile -ExecutionPolicy Bypass -File tools/check-secrets.ps1`. Commit after `CLEAN`. After `STOP` or `CHECK DID NOT RUN`, fix the reason first. If only deleted files are staged, it has nothing to check, and that is fine.
   - A hit that is clearly harmless you may clear yourself after looking at the line, and then commit: a maker's email address inside an add-on's own folder that was already there when the add-on was downloaded, a version number with four parts, such as `1.0.0.x`, that was taken for a server address, or a plain game text or name that was taken for a password. Say so in one sentence. An address of the owner, a friend or a player and a real password or key are never cleared. In doubt it stays a `STOP`.
   - It cannot see invite codes, real names of him, friends or players, passwords without quotes, or assets from outside the group without a line in `docs/CREDITS.md`. Look for those yourself in `git diff --cached`, before an upload also in `git log -p HEAD --not --remotes`.
   - Say which file and line, never the value. If any other hit looks like a false alarm, tell him in plain words what the line is and let him decide. Do not change the scanner to make a hit disappear.
5. Tell him in one or two plain sentences what changed. Commit with a short message that says what changed.
6. Is there anything to play in this save?
   - **No, only notes, plans or the empty project from the first look at the engine:** do not ask whether he played it. If the work is on a branch that holds only such things, merge it into main. Upload with `git push origin main`, without a version tag. Never take unplayed game code along.
   - **Yes, but nothing he could notice** (for example a repair inside the server), and your own test in the running game passed: say so in one sentence and go on as if he had played it.
   - **Yes, and he has played it and it works, or he wants to go on without playing and your own test passed:** bring it into the main version as described below.
   - **Yes, but not played yet or not working:** upload only the working branch with `git push -u origin BRANCH`.

   Say before the upload what goes where. The app asks him, and his yes there is the permission. If he says no, note that in the handover and do not try again until he asks.
7. End with one line: what is saved, where, and what comes next. If the task is finished and he is not still tuning it, add once: "The handover note is saved. Open a new session or type `/clear`, then say 'what is next?'. That saves your limit." Do not say it in the middle of a task, and carry on without comment if he stays in this chat.

## Into the main version

1. If the game has a version number, set it to the next one and commit.
2. `git switch main`, then `git merge --no-ff --no-commit BRANCH`. If only `docs/PROGRESS.md` is in conflict, write it new from both versions (the later "Requests last read", all open wishes), stage it and go on.
3. If main changed since the branch began, run the check once more. If it fails: `git merge --abort` (if Git refuses because the check changed a file, `git restore` that file first), then `git switch BRANCH`. Say so and treat it as not played.
4. Commit, give it the next version tag, starting with `v0.1`, and upload both in one command, for example `git push origin main v0.4`.

## Going back

- **Only look:** `git switch --detach v0.3`, start the game for him, later `git switch main`. The version before the first tag is `v0.1^1`. Nothing is changed by looking.
- **Take a version back for good,** after his yes: `git revert --no-commit -m 1 v0.4`, then `git restore --source=HEAD --staged --worktree docs/PROGRESS.md` so that the notes stay (a conflict in them is normal here and is solved by this). Run the check and commit. Then write it into the notes, commit those separately, give the next version tag and upload as above.
- **Bring it back after all:** `git revert --no-edit COMMIT-OF-THE-UNDO`, then the check, the notes, the tag and the upload. Merging the old branch again does not bring it back.
- **Drop an idea:** after his yes, `git switch main`, then delete its branch (`git branch -D NAME`, and `git push origin --delete NAME` if it was uploaded). Throwing away work that never came into the main version is fine.
- Never erase the history of the main version.
