---
name: release
description: Send the friends a new version of the game. Use only when the owner says the friends should get, download, try or test the new version, or when he wants to set up how they get it. Not for saving work, and never because a task is finished.
---

# Send a version to the friends

**Only a quick try with a friend,** also of an unfinished idea: build it from the branch he is on, check that it starts, look through the folder as in step 6, zip it under `build/` and open that folder for him. He sends the zip himself. Nothing else below is needed for that.

**Regular versions that update by themselves:**

1. Look at `CLAUDE.md`: how the game is built for the friends and where they get it. If that is "not set", do part 2 of `docs/CLAUDE-SETUP.md` with him first.
2. If anything is unsaved, use the `save` routine first. Then run `git switch main`. Only the main version is sent. If a branch is not merged yet, say in one line that it is not part of this version.
3. Run the check command. If it fails, do not send. Say what is broken.
4. Build into an empty folder under `build/`. The version number in the game is the same as the tag, and the server uses the same number.
5. Check that the build exists and starts. A finished build command alone proves nothing.
6. List what is in the folder. It may hold only what a player needs. Never the source, notes, server program, databases, `.env` or keys.
7. Tell him in two or three lines what is new and what the friends should test. Then upload with the command from `CLAUDE.md`, for example `C:/dev/tools/butler/butler.exe push build/friends ITCHNAME/GAME:windows --userversion 0.4`. Always the same name `windows`, because with a second one the friends' app has to ask which to take. The app asks him, and his yes there is the permission.
8. If the server also changed, say that it has to be updated at the same time, because old and new versions do not work together.
9. Write the sent version into `docs/PROGRESS.md`, and commit it on main. It goes up with the next save. Offer a short message for the friends: what is new, what to test, where to report bugs. Their itch app gets the version by itself when it starts, or within half an hour if it is open. The first time, give him this tip: watch them play without explaining anything, ask afterwards what they tried and what annoyed them. The fix they suggest is often wrong, the problem behind it is real.

If the upload tool cannot be used, he can send it by hand: itch app, "Upload", "Push new build", same project, channel `windows`, drop the folder in.

If a friend sees a Windows warning, explain what it is. Never tell anyone to switch off their antivirus.
