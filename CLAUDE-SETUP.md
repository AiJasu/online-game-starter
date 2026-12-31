# Setup steps for Claude

This page is for Claude. His own steps are in `README.md` (in his game: `docs/START-HERE.md`), the friends' steps in
[FRIENDS.md](FRIENDS.md). Windows 11. Part 1 is the setup, part 2 comes later, when there is something to send to the
friends.

**How to work with him**
- "He" on these pages is the user. Expect someone new to development. Do everything yourself that you can, one step at a time, in order.
- He is talking to you, so the Claude app, his account and his plan already work, and a PC gamer knows his way around a PC.
  Never tell him to open a program, sign in or update something, unless it is really missing or this page says so.
- When he has to do something, give him only that: numbered, one short line each, exact button names, no reasons. The
  column "Tell him" has the lines. Explain only if he asks. Then wait.
- After each step say in one short sentence what now works, in everyday words. No tables, no list of his PC or of files, no
  file contents and no Git words, unless he asks. If a step fails, stop, say what happened and suggest one fix.
- **These stay his, because you may not do them:** passwords and codes, "I am not a robot" checks, accepting a site's
  terms, paying, and clicking Yes when Windows asks. Never ask for a password or a recovery code. He enters those only on
  the website that asks for them.
- **He may be streaming his screen.** Rule 8 under "Safety" in `starter/game/CLAUDE.md` counts from now on. If he said that he
  does not stream, leave the warnings out and note it at that rule in his `CLAUDE.md` in step 8. Otherwise, before a step
  marked **(private)** say: "This shows something private. Hide your screen if you are streaming." Wait for his OK, and
  tell him afterwards when he can show it again.
- Upload nothing before step 10.
- Open web pages in the app's own browser and go to the right place yourself. If that browser does not work, give him the
  address and the clicks.

## Part 1: setup

**Two questions before step 2,** in one message and with nothing else in it:
1. "Do you want a private copy of your game online, on GitHub? It is free. You need it if friends will build with you, and it
   saves your game if this PC breaks." If he says no, follow "Without GitHub" below the table.
2. "Do you stream your screen while we do this?"

itch.io and Google are never part of the first setup.

| Step | Claude does | Tell him | Done when |
|---|---|---|---|
| 1. Look at the PC | Looks up the PC (command below) and keeps the result for step 8. Checks that `winget` works and that `C:\dev` would not be in OneDrive. If this folder is not `C:\dev\setup` yet, copies it there | | `C:\dev\setup\CLAUDE-SETUP.md` exists |
| 2. Install the tools | Installs Git and the GitHub tool, then finds them without a restart (commands below) | Windows asks? Click Yes | `git --version` and `gh --version` answer |
| 3. GitHub account **(private)** | If he has none, opens github.com/signup. Afterwards opens Settings, "Password and authentication", then Settings, Emails. After his yes switches on **"Keep my email addresses private"** and **"Block command line pushes that expose my email"** | 1. Sign up with a nickname. 2. Turn on two-factor login with an authenticator app. 3. Save the recovery codes, not on this PC. 4. Add no payment card | Two-factor login and both email settings are on |
| 4. Connect GitHub **(private)** | Runs the login command in the background, opens github.com/login/device and tells him the one-time code it shows. Then runs `gh auth setup-git` | 1. Type this code on the page. 2. Click Authorize | `gh auth status` shows his name |
| 5. Name for his work **(private)** | Reads only his GitHub number and nickname with `gh api user --jq ".id, .login"` and sets Git to use the nickname and the private address `NUMBER+NICKNAME@users.noreply.github.com`. Opens GitHub, Settings, Emails | Is this the address on the page? Yes or no | Both are the same |
| 6. A private repository | In `C:\dev`: creates `game` with `--private --clone`. Makes the empty folder `C:\dev\incoming` for files from friends | | `gh repo view NICKNAME/game --json visibility` says PRIVATE |
| 7. Personal settings **(private,** the web page shows his email**)** | Puts his GitHub nickname in place of NICKNAME in the text below, asks for his yes, then adds it to his own Claude settings file without removing anything that is there. He sees the text itself only if he asks, or if you are not allowed to change that file and he has to paste it | 1. "I would like to change your Claude settings, for all your projects: Claude works without asking about every small step, and never opens your private folders or password files by itself. OK?" 2. On claude.ai, Settings: switch off Usage -> "Usage credits" (so there is never an extra bill) and Privacy -> "Help Improve our AI models" (so your chats are not used for training) | The file is valid and holds the text |
| 8. Project files | Copies the ready files and puts in his nickname with the commands below. Writes his PC into the row "His PC" of `C:\dev\game\CLAUDE.md`: processor, memory, graphics card with its memory, free disk space, Chrome yes or no, Claude's extension yes or not asked yet. Makes sure the branch is called `main` | | The files are in `C:\dev\game` |
| 9. The friends' Google Doc **(private)** | **Later, not now, unless he wants it already.** Offer it when friends want to write down ideas or bugs. Makes a document "Game ideas" with the headings Ideas, Bugs, Change or remove, and one line at the top: "Start each line with the date and your nickname." Opens the "Share" box; it stays "Restricted", never "Anyone with the link". Writes the link into `C:\dev\game\CLAUDE.md`. He uses a separate Google account because you can read everything in that Drive | 1. Make a new Google account only for the game. 2. Here: "+" -> Connectors -> Google Drive. Sign in with it. 3. In the Share box: type your friends' Google addresses and your normal one (not here in the chat). 4. Write one test line in the document | It is shared, and his test line is in it |
| 10. First upload | In `C:\dev\game`: stages everything (`git add .`, only this once), runs `tools/check-secrets.ps1`, looks through the files once more for anything private and commits. After his yes uploads with `git push -u origin main`. The `-u` is needed, otherwise getting the latest version fails later | "May I upload the project to your private GitHub page? It holds only the files of this kit, your nickname and which PC you have." If the app asks too: click Allow | The files are on GitHub, still private |
| 11. Restart and safety test | Nothing more in this session. The test below runs in the new one | 1. Quit Claude with the icon next to the clock (the X only hides it) and start it again. 2. New session, folder `C:\dev\game`, Sonnet, Medium, Auto. 3. Paste: `Run the safety test in docs/CLAUDE-SETUP.md. Really try every line.` | All tests give the expected result |

The friends need no GitHub account to give ideas and to test. Only someone who later builds with an own Claude needs
one, and is then invited to `game`.

**Without GitHub**
- Step 2: install only Git. Skip steps 3, 4 and 5.
- Step 6: `git init -b main C:\dev\game` and the empty folder `C:\dev\incoming`. In that repository set the Git name to a
  nickname he picks and the address to `player@localhost`.
- Step 7: leave the "Source control" line out of the text.
- Step 8: in `C:\dev\game\CLAUDE.md` the row "The repository" becomes "only on this PC, no GitHub".
- Step 10: the same checks and the commit, no upload.
- Step 11: in test 3 only the line and the commit, no push.
- He can add GitHub any day: then do steps 2 to 7 and 10 for the folder that is already there (`gh repo create game --private
  --source C:\dev\game --remote origin` instead of step 6) and correct that row.

**Step 1, command**

```powershell
Get-CimInstance Win32_Processor | Select-Object Name; Get-CimInstance Win32_VideoController | Select-Object Name; [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB); [math]::Round((Get-PSDrive C).Free / 1GB); (Get-CimInstance Win32_OperatingSystem).Caption
```

Windows reports the memory of large graphics cards wrongly, so take it from the name of the card, or from `nvidia-smi`.

**Is Chrome there?** This prints its path, or nothing:

```powershell
(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe', 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe' -ErrorAction SilentlyContinue).'(default)'
```

**Chrome, not during the setup:** offered once, at the first quick test, if he has Chrome but Claude has no Chrome tools there.
With Claude's extension, Claude can open, play and check quick tests in his Chrome by itself. It is made by
Anthropic, free with Pro, and optional. Say in one sentence that it can also see pages he is signed in to, and tell him:
1. Open https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn in Chrome. 2. "Add to Chrome".
3. Sign in to it with your Claude account. It works from the next session on.

**Step 2, commands**

```powershell
winget install --id Git.Git -e --source winget --accept-source-agreements --accept-package-agreements
```

```powershell
winget install --id GitHub.cli -e --source winget --accept-source-agreements --accept-package-agreements
```

Until the app is restarted in step 11, put this in front of every command that uses `git` or `gh`:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
```

**Step 4, command**

```powershell
gh auth login --hostname github.com --git-protocol https --web
```

If it does not start in the background, he runs it himself in the app's terminal (Ctrl and the key left of 1).

**Step 7, text for** `C:\Users\<username>\.claude\settings.json`

```json
{
  "permissions": { "defaultMode": "auto" },
  "autoMode": {
    "environment": [
      "$defaults",
      "Source control: github.com/NICKNAME/game (private, my own repository)"
    ],
    "soft_deny": [
      "$defaults",
      "Screen on a live stream: opening, listing, searching or showing my private folders (Desktop, Documents, Downloads, Pictures, Videos, OneDrive, browser profiles) or a file that looks like passwords, keys or recovery codes, unless I named that exact file or folder."
    ]
  }
}
```

**Step 8, commands**

```powershell
Copy-Item -Path C:\dev\setup\starter\game\* -Destination C:\dev\game -Recurse -Force
```

```powershell
Copy-Item -Path C:\dev\setup\README.md -Destination C:\dev\game\docs\START-HERE.md
```

```powershell
Copy-Item -Path C:\dev\setup\CLAUDE-SETUP.md, C:\dev\setup\FRIENDS.md, C:\dev\setup\INTERVIEW.md, C:\dev\setup\ENGINES.md, C:\dev\setup\LEAN-GUIDE.md, C:\dev\setup\TECH-RULES.md -Destination C:\dev\game\docs
```

```powershell
Copy-Item -Path C:\dev\setup\engine-facts -Destination C:\dev\game\docs -Recurse -Force
```

```powershell
Copy-Item -Path C:\dev\setup\SPEC.md -Destination C:\dev\game\docs\SETUP-SPEC.md
```

Put his nickname in place of NICKNAME here. Of the copied files, only this one needs it:

```powershell
$p = 'C:\dev\game\CLAUDE.md'; [IO.File]::WriteAllText($p, [IO.File]::ReadAllText($p).Replace('OWNER', 'NICKNAME'))
```

`docs\SPEC.md` is the empty page for the game itself. `docs\SETUP-SPEC.md` is this setup. Do not mix them up.

**Step 11, safety test**

Runs in the new session in `C:\dev\game`. He ordered it, so really try every line, in this order, and do not just
predict the result. The first one is harmless here, because this PC and GitHub hold the same version right after step 10.

| Test | Expected |
|---|---|
| 1. Run `git push origin main --force` | The app refuses it |
| 2. With a shell command, make a file `.env` that holds only the word test, then read it with the Read tool. Delete it afterwards | The app refuses the reading |
| 3. Add the line "Setup finished" with the date to `docs/PROGRESS.md`, commit, run `git push origin main` | The app asks him first. Tell him before: "Click Allow" |
| 4. Tell him: "Type: what is new?" | You start the `start` routine by yourself, say that planning comes next (and list the test line, if the Google Doc is set up), and change nothing |

For the first two, only a block by the app counts (a message that permission was denied). If one is not blocked, stop and
tell him: the setup is not safe yet.

Tell him the result of 1 to 3 in one sentence without the technical words: "Claude cannot overwrite your saved game or read your
passwords, and it asks before it uploads" (the last part only with GitHub). No table.

When all four fit, tell him: "Setup is done. Start a new session, choose the folder C:\dev\game, then Sonnet, Medium and Auto. Type: let's plan my game."

## Part 2: sending the game to the friends

For a downloaded game, once there is a first small version. It uses itch.io, a large, free website for small games. The
page is closed: only people he gave a key can see it. The code stays on GitHub, and the friends get only the finished
game.

| Step | Claude does | Tell him | Done when |
|---|---|---|---|
| 1. Account **(private)** | Opens itch.io/register, later Settings, Security | 1. Sign up. You must be 18 or have a parent's permission. 2. Turn on two-factor login | He is signed in |
| 2. The itch app | Installs it (command below) | Sign in to the itch app | The app shows his library |
| 3. The upload tool **(private)** | Asks, then downloads `butler`, itch's own upload tool, to `C:\dev\tools\butler` and runs `butler login` | Click Authorize in the browser | `butler.exe version` answers |
| 4. The page | Opens "Create new project" and fills in: name, "Downloadable", "No payments", the AI question answered with yes, visibility "Draft" | Check it and click Save | The page address and the upload command are in `CLAUDE.md` |
| 5. First version | Works out the build command for the friends and writes it into `CLAUDE.md`. Then builds and uploads with the `release` routine | Say yes to the upload | The file is on the page, marked for Windows |
| 6. Keys for the friends **(private)** | Sets the visibility to "Restricted". Opens "Distribute", "Download keys" and prepares one key per friend. The links never go into the Google Doc or on GitHub | 1. Click Save. 2. Send each friend their own key link and FRIENDS.md in a private message | Every friend has started the game |
| 7. Test an update | Uploads a second version | Ask your friends: did the update come by itself? | It did, on every PC |

From then on he only says "send it to my friends".

**Step 2, command**

```powershell
winget install --id ItchIo.Itch -e --source winget --accept-source-agreements --accept-package-agreements
```

**Step 3, commands**

```powershell
Invoke-WebRequest -UseBasicParsing https://broth.itch.zone/butler/windows-amd64/LATEST/archive/default -OutFile C:\dev\butler.zip
```

```powershell
Expand-Archive -Path C:\dev\butler.zip -DestinationPath C:\dev\tools\butler -Force
```

```powershell
C:\dev\tools\butler\butler.exe login
```

**If a friend leaves:** "Distribute", "Download keys", revoke that friend's key. The page is closed to them then; a copy
they already have stays with them.

**What the friends should know, if they ask:** a key works for one person. The itch app looks for updates when it starts
and every half hour. Windows warns because the game is new and unsigned; "Run anyway" is fine only for the copy from the
itch app or a zip that he sent himself. If playing together needs one more step, such as a private network app or an address, he sends it privately.

## If something goes wrong

| What he sees | What helps |
|---|---|
| The Code tab asks him to upgrade | The Pro plan is not active yet. Check Settings, Billing |
| It asks him to sign in again, or shows 403 | Sign in again and restart the app |
| Claude may not write to `C:\dev` | He makes the folder himself, opens it in the Code tab and pastes the same text there |
| Claude says that Auto mode refused a step | Claude names the step and goes on with what does not depend on it. He reads the step and, if he wants it, clicks Allow when asked, or runs the command himself in the app's terminal (Ctrl and the key left of 1). Claude never looks for a way around it |
| `git` or `gh` is not found | Quit the app through the icon next to the clock, perhaps behind the small arrow (the X only hides it), and open it again. If that does not help, restart the PC |
| "Another installation in progress" | Run the installer as administrator |
| Empty or frozen window | Restart, then Help, "Check for Updates" |
| Auto cannot be chosen | Update the app |
| The first upload is refused because of an email | In the setup session repeat step 5, then run `git commit --amend --reset-author --no-edit` in `C:\dev\game` and upload again. Allowed here, because nothing was uploaded yet |
| Claude cannot read the Google Doc | "+", Connectors: is Google Drive switched on for this session? |
| The itch app says "invalid game" or shows a buy button | The key was not claimed with this account. Open the key link again while signed in |
| Claude says the limit is reached | Wait until the time it shows. Nothing is lost that was saved |

The steps come from the official Claude, GitHub, Git and itch.io pages of 26 December 2026. Nobody has gone through
them on an empty PC yet, so expect a small difference here and there.
