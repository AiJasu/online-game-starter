# Keeps the work around the game small and fast. Costs almost nothing: one word, FINE, when all is well.
#
# 1. Run something that may take longer than a minute, with a time limit in minutes. It is stopped at the limit.
#    The full output goes to build/last-run.log, only the end is shown:
#    powershell -NoProfile -ExecutionPolicy Bypass -File tools/keep-simple.ps1 -Name "door model" -Minutes 5 -Run "blender --background ..."
#    One command per run, because only the last one is waited for. Call the program directly (& "C:\path\x.exe" ...),
#    without Start-Process or exit, otherwise a failure is reported as DONE.
# 2. Look for things that became too slow or too big:
#    powershell -NoProfile -ExecutionPolicy Bypass -File tools/keep-simple.ps1

param([string]$Name, [double]$Minutes = 5, [string]$Run)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$times = Join-Path $root 'build\times.csv'

if ($Run) {
    if (-not $Name) { 'NOT STARTED: give it a -Name.'; exit 1 }
    if ($Run -match '(?i)\b(git|gh|butler|winget|pip[\d.]*)(\.exe)?\b|\bnpm\b(?!(\.cmd)?\s+(run|test)\b)') { 'NOT STARTED: run this one directly, so that the app can ask him first.'; exit 1 }
    New-Item -ItemType Directory -Force -Path (Join-Path $root 'build') | Out-Null
    $log = Join-Path $root 'build\last-run.log'
    $errors = Join-Path $root 'build\last-run-errors.log'
    $code = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("`$ProgressPreference = 'SilentlyContinue'; $Run | Out-Default; if (-not `$? -and `$null -eq `$LASTEXITCODE) { exit 1 }; exit `$LASTEXITCODE"))
    $clock = [Diagnostics.Stopwatch]::StartNew()
    $job = Start-Process powershell -ArgumentList '-NoProfile', '-ExecutionPolicy', 'Bypass', '-EncodedCommand', $code -WorkingDirectory $root -NoNewWindow -PassThru -RedirectStandardOutput $log -RedirectStandardError $errors
    $null = $job.Handle
    $result = 'done'
    if (-not $job.WaitForExit([int]($Minutes * 60000))) {
        taskkill /T /F /PID $job.Id 2>&1 | Out-Null
        $result = 'stopped'
    }
    else {
        $job.WaitForExit()
        if ($job.ExitCode -ne 0) { $result = 'failed' }
    }
    $seconds = [int]$clock.Elapsed.TotalSeconds
    [pscustomobject]@{ Name = $Name; Seconds = $seconds; Result = $result } | Export-Csv -LiteralPath $times -Append -NoTypeInformation -Encoding UTF8
    Get-Content -LiteralPath $log -Tail 15
    Get-Content -LiteralPath $errors -Tail 5
    "$($result.ToUpperInvariant()): $Name, $seconds seconds"
    if ($result -eq 'done') { exit 0 } else { exit 1 }
}

$look = @()
if (Test-Path -LiteralPath $times) {
    foreach ($group in Import-Csv -LiteralPath $times | Group-Object Name) {
        $last = $group.Group[-1]
        if ($last.Result -in 'named', 'failed') { continue }
        $named = @($group.Group | Where-Object Result -eq 'named')
        $start = if ($named) { $named[-1] } else { @($group.Group | Where-Object Result -eq 'done')[0] }
        $text = ''
        if ($last.Result -eq 'stopped') { $text = 'did not finish within its time limit' }
        elseif ($group.Name -eq 'check' -and [int]$last.Seconds -gt 120 -and -not $named) { $text = "takes $($last.Seconds) seconds" }
        elseif ([int]$last.Seconds -gt 60 -and [int]$last.Seconds -gt 2 * [int]$start.Seconds) { $text = "was $($start.Seconds) seconds before, now $($last.Seconds)" }
        if ($text) {
            $look += "$($group.Name): $text"
            # Written down, so that each problem is named once and not at every save. Long but steady jobs are fine.
            [pscustomobject]@{ Name = $group.Name; Seconds = $last.Seconds; Result = 'named' } | Export-Csv -LiteralPath $times -Append -NoTypeInformation -Encoding UTF8
        }
    }
}
$pages = @{ 'CLAUDE.md' = 180; 'docs\PROGRESS.md' = 60; 'docs\ENGINE-NOTES.md' = 40 }
foreach ($page in $pages.Keys) {
    $path = Join-Path $root $page
    if ((Test-Path -LiteralPath $path) -and @(Get-Content -LiteralPath $path).Count -gt $pages[$page]) { $look += "${page}: longer than $($pages[$page]) lines, Claude reads it every time" }
}
$routines = @(Get-ChildItem -LiteralPath (Join-Path $root '.claude\skills') -Directory).Count
if ($routines -gt 8) { $look += "$routines routines, 6 were enough at the start" }
$scripts = @(Get-ChildItem -LiteralPath $PSScriptRoot).Count
if ($scripts -gt 10) { $look += "$scripts helpers in tools, 5 were enough at the start" }
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch { }    # git answers in UTF-8
foreach ($file in git -C $root -c core.quotepath=off ls-files) {
    $item = Get-Item -LiteralPath (Join-Path $root $file) -ErrorAction SilentlyContinue
    if ($item -and $item.Length -gt 20MB) { $look += "${file}: $([int]($item.Length / 1MB)) MB, use a smaller version" }
}

if ($look.Count -eq 0) { 'FINE'; exit 0 }
'LOOK:'
$look | Select-Object -First 5 | ForEach-Object { "  $_" }
exit 1
