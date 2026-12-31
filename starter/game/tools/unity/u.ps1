# Unity in one command each. Only for a Unity game: with another engine delete the folder tools/unity.
# These first lines are all you need to use it. Do not read the code.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools/unity/u.ps1 COMMAND
#
#   check            compiles, lets the bot play, takes a picture of the start of the game. About 12 s. Prints PASS or FAIL and the
#                    seconds of every step. Do all changes first, then run it once
#   compile          only compiles and lists the errors
#   shot [FILE.cs]   starts the game and takes a picture: build/shot.png. FILE.cs is C# that runs in the game before the picture, for
#                    example to move the camera or to place a robot; it ends with: return "ok";
#   try FILE.cs      runs C# in the open editor or in the running game, for example Tuning.Speed = 7; return "ok";
#   build            builds the game to double-click and writes play.cmd next to it
#
#   -Seconds 25      longest time for the bot
#
# While the bot plays, every frame is exactly 1/50 second of game time, as fast as the PC can. So the same game gives the same answer
# every time. Do not speed it up with Time.timeScale: then shots miss by chance. Give Random a fixed seed when the bot is on.
#
# The editor stays open, it may be in the background. Not open: unity open PATH, then unity status --until-ready --project-path PATH.
#
# The bot belongs to the game: a small script that plays by itself when it is switched on, checks what must be true and ends with
# Debug.Log("BOT PASS ...") or Debug.Log("BOT FAIL reason"). It gives up by itself after a time in GAME seconds. The switch, for both cases:
#   in the editor   UnityEditor.SessionState.GetBool("BotTest", false)       (inside #if UNITY_EDITOR)
#   built game      the option -bottest: System.Environment.GetCommandLineArgs()
# Leave the bot out of the version for the friends of an online game.
param([Parameter(Position = 0)][string]$Command = 'check', [Parameter(Position = 1)][string]$File, [int]$Seconds = 25)

$root = Split-Path (Split-Path $PSScriptRoot)
$version = @(Get-Item (Join-Path $root 'ProjectSettings\ProjectVersion.txt'), (Join-Path $root '*\ProjectSettings\ProjectVersion.txt') -ErrorAction SilentlyContinue)
if ($version.Count -ne 1) { "FAIL: found $($version.Count) Unity projects in $root, wanted 1"; exit 1 }
$project = Split-Path (Split-Path $version[0].FullName)
$out = Join-Path $root 'build'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$steps = @()

function Stop-With([string]$text) { $text; if ($script:steps) { 'seconds: ' + ($script:steps -join ', ') }; exit 1 }

function Step([string]$name, [scriptblock]$work) {
    $clock = [Diagnostics.Stopwatch]::StartNew()
    $result = & $work
    $script:steps += ('{0} {1:0.0}' -f $name, $clock.Elapsed.TotalSeconds)
    $result
}

# One call of Unity's tool. The text comes back, $script:code says whether it worked.
function Ask {
    $text = (& unity @args --no-banner --project-path $project 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -notmatch '^<claude-code-hint' }) -join "`n"
    $script:code = $LASTEXITCODE
    $text.Trim()
}

function Run([string]$name, [string]$code, [int]$limit = 30) {
    $path = Join-Path $out "unity-$name.cs"
    [IO.File]::WriteAllText($path, $code)
    Ask command script eval --file $path --timeout $limit
}

function Compile {
    $text = Step 'compile' { Ask recompile }
    if ($script:code -ne 0) { Stop-With ("FAIL: does not compile`n" + ((($text -split "`n") | Select-Object -First 25) -join "`n")) }
}

# Without sound: he may be doing something else meanwhile.
function Start-Game { $null = Run 'mute' 'UnityEditor.EditorUtility.audioMasterMute = true; return "ok";'; $text = Ask command editor.playmode start; if ($script:code -ne 0) { Stop-With "FAIL: the game does not start`n$text" } }
function Stop-Game { $null = Ask command editor.playmode stop; $null = Run 'mute' 'UnityEditor.EditorUtility.audioMasterMute = false; return "ok";' }

function Picture([string]$pose) {
    Step 'picture' {
        Start-Game
        if ($pose) {
            $text = Ask command script eval --file (Resolve-Path -LiteralPath $pose).Path --timeout 30
            if ($script:code -ne 0) { Stop-Game; Stop-With "FAIL: $pose`n$text" }
        }
        # A picture of another shape than the Game window would be stretched. The wait lets shaders and the first frames finish.
        $size = Run 'size' @'
using UnityEngine; using UnityEditor;
int first = Time.frameCount; var clock = System.Diagnostics.Stopwatch.StartNew();
await Wait.Until(() => (Time.frameCount > first + 5 && !ShaderUtil.anythingCompiling) || clock.Elapsed.TotalSeconds > 8);
var s = Handles.GetMainGameViewSize(); return "SIZE " + (int)s.x + " " + (int)s.y;
'@
        $width = 960; $height = 540
        if ($size -match 'SIZE (\d+) (\d+)') { $height = [int](960 * [int]$Matches[2] / [int]$Matches[1]) }
        $script:shot = Ask command capture game_view --output-path (Join-Path $out 'shot.png') --width $width --height $height
        $worked = $script:code -eq 0
        Stop-Game
        if (-not $worked) { Stop-With "FAIL: no picture`n$script:shot" }
    }
}

if ($File -and -not (Test-Path -LiteralPath $File)) { "FAIL: no file $File"; exit 1 }
# Busy, for example loading a package: wait. Not open at all: say so.
function Wait-Ready {
    $state = Ask status
    if ($state -match '(?m)^\d+\t' -and $state -notmatch '\tready\t') { $state = Ask status --until-ready --timeout 180 }
    if ($state -notmatch '\tready\t') { "FAIL: the project is not open or not ready. unity open `"$project`", then unity status --until-ready --project-path `"$project`""; $state; exit 1 }
}
Wait-Ready

# A line was added to the package list by hand: Unity loads it only when told.
$list = Join-Path $project 'Packages\manifest.json'
$lock = Join-Path $project 'Packages\packages-lock.json'
if ((Test-Path -LiteralPath $lock) -and (Get-Item -LiteralPath $list).LastWriteTime -gt (Get-Item -LiteralPath $lock).LastWriteTime) {
    Step 'packages' {
        $null = Run 'packages' 'UnityEditor.PackageManager.Client.Resolve(); return "ok";'
        $clock = [Diagnostics.Stopwatch]::StartNew()
        while ((Get-Item -LiteralPath $list).LastWriteTime -gt (Get-Item -LiteralPath $lock).LastWriteTime -and $clock.Elapsed.TotalSeconds -lt 60) { Start-Sleep -Milliseconds 300 }
        (Get-Item -LiteralPath $lock).LastWriteTime = Get-Date   # also when nothing had to change
        Wait-Ready
    }
}

switch ($Command) {
    'compile' { Compile; 'PASS'; 'seconds: ' + ($steps -join ', ') }
    'try' {
        if (-not $File) { Stop-With 'FAIL: which file?' }
        Ask command script eval --file (Resolve-Path -LiteralPath $File).Path --timeout $Seconds
        exit $script:code
    }
    'shot' { Picture $File; 'PICTURE build/shot.png'; 'seconds: ' + ($steps -join ', ') }
    'check' {
        $null = Ask command editor.playmode stop
        Compile
        # The game is started from outside: started from inside the C# below, its answer gets lost right after a compile.
        $result = Step 'bot' {
            $null = Run 'on' 'UnityEditor.SessionState.SetBool("BotTest", true); return "on";'
            Start-Game
            Run 'bot' @"
using UnityEngine; using UnityEditor;
string line = null; var clock = System.Diagnostics.Stopwatch.StartNew();
void Hear(string text, string stack, LogType kind) {
    if (text.StartsWith("BOT PASS") || text.StartsWith("BOT FAIL")) line ??= text;
    else if (kind == LogType.Exception && stack.Contains("Assets/")) line ??= "ERROR " + text + "\n" + stack; // not Unity's own
}
Application.logMessageReceived += Hear;
int sync = QualitySettings.vSyncCount, rate = Application.targetFrameRate;
await Wait.Until(() => {
    if (EditorApplication.isPlaying) { QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Time.timeScale = 1f; Time.captureDeltaTime = 1f / 50f; }
    return line != null || clock.Elapsed.TotalSeconds > $Seconds; });
Time.captureDeltaTime = 0f; QualitySettings.vSyncCount = sync; Application.targetFrameRate = rate;
Application.logMessageReceived -= Hear; SessionState.SetBool("BotTest", false);
return line ?? "NO RESULT";
"@ ($Seconds + 10)
            Stop-Game
        }
        if ($result -notmatch '(?m)^BOT PASS') {
            if ($result -match 'NO RESULT') { $result = "the bot printed neither BOT PASS nor BOT FAIL in $Seconds s. Is it there, and does it read the switch `"BotTest`"?" }
            Stop-With "FAIL: $result"
        }
        Picture
        "PASS: $result"; 'PICTURE build/shot.png'; 'seconds: ' + ($steps -join ', ')
    }
    'build' {
        $null = Ask command editor.playmode stop
        $game = if ($project -eq $root) { 'Game' } else { (Split-Path $project -Leaf) -replace '[^\w-]', '' }
        $exe = Join-Path $project "Builds\Win\$game.exe"
        $text = Step 'build' { Run 'build' @"
using UnityEditor; using System.Linq;
var scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
if (scenes.Length == 0) return "BUILD Failed: no scene in the build list";
var report = BuildPipeline.BuildPlayer(scenes, "Builds/Win/$game.exe", BuildTarget.StandaloneWindows64, BuildOptions.None);
return "BUILD " + report.summary.result + ", errors " + report.summary.totalErrors;
"@ 900 }
        if ($text -notmatch 'BUILD Succeeded' -or -not (Test-Path -LiteralPath $exe)) { Stop-With "FAIL: $text" }
        $exe = $exe.Substring($root.Length + 1)
        $play = Join-Path $root 'play.cmd'
        if (-not (Test-Path -LiteralPath $play) -or [IO.File]::ReadAllText($play) -notlike "*$exe*") {
            [IO.File]::WriteAllText($play, "@echo off`r`nstart `"`" `"%~dp0$exe`"`r`n")
        }
        "PASS: $exe, starts with play.cmd"; 'seconds: ' + ($steps -join ', ')
    }
    default { "FAIL: unknown command $Command"; exit 1 }
}
