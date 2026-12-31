# Looks at what is about to be saved (staged in git) and stops when it finds something that must stay private.
# Prints the file and line, never the value. Exit code 0 = clean, 1 = something found, 2 = the check did not run.
# Run: powershell -NoProfile -ExecutionPolicy Bypass -File tools/check-secrets.ps1
# Another folder: add  -Repo C:/path/to/repository

param([string]$Repo = '.')

# Git answers in UTF-8. Without this, file names with letters such as a-umlaut are read wrongly and not checked.
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false } catch { }

$names = @(git -C $Repo -c core.quotepath=off diff --cached --name-only --no-renames --diff-filter=ACM)
if ($LASTEXITCODE -ne 0) { Write-Output 'CHECK DID NOT RUN: git reported an error.'; exit 2 }
if ($names.Count -eq 0) { Write-Output 'CHECK DID NOT RUN: no new or changed file is staged.'; exit 2 }

$found = @()
$badName = '(^|/)\.env($|\.(?!example$))|^secrets/|\.(pem|key|pfx|p12|db|sqlite3?|dump)$|(^|/)id_(rsa|ed25519)$'
foreach ($name in $names) {
    if ($name -match $badName) { $found += "$name : this kind of file must not be uploaded" }
    $size = git -C $Repo cat-file -s ":$name"
    if ($size -and [long]$size -gt 50MB) { $found += "$name : larger than 50 MB" }
}

$patterns = [ordered]@{
    'private key'                 = '-----BEGIN [A-Z ]*PRIVATE KEY'
    'GitHub login key'            ='\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})'
    'Anthropic or OpenAI key'     = '\bsk-[A-Za-z0-9_-]{20,}'
    'AWS key'                     = '\bAKIA[0-9A-Z]{16}\b'
    'Google key'                  = '\bAIza[0-9A-Za-z_-]{30,}'
    'Discord address with key'    = 'discord(app)?\.com/api/webhooks/\d+/'
    'login inside an address'     = '\b[a-z][a-z0-9+]*://[^\s/:@]+:[^\s/@]+@'
    'password or key in the text' = '(?i)(password|passwd|secret|token|api_?key)["'']?\s*[:=]\s*["''][^"'']{8,}["'']'
    'email address'               = '\b[A-Za-z0-9._%+-]+@(?!users[.]noreply[.]github[.]com|\dx\.)[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b'
    'server address'              = '(?<![Vv]ersion["'']?\s*[:=]\s*["'']?)(?<![\d.])(?!(127|10|0)\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|255\.)(\d{1,3}\.){3}\d{1,3}(?![\d.])'
}

$file = ''
$line = 0
$diff = @(git -C $Repo -c core.quotepath=off diff --cached -U0 --no-color --no-ext-diff --no-renames --src-prefix=a/ --dst-prefix=b/ --diff-filter=ACM)
if ($LASTEXITCODE -ne 0) { Write-Output 'CHECK DID NOT RUN: git could not show the changes.'; exit 2 }
$inHeader = $true
foreach ($row in $diff) {
    if ($row.StartsWith('diff --git ')) { $inHeader = $true; continue }
    if ($row -match '^@@ -\S+ \+(\d+)') { $line = [int]$Matches[1]; $inHeader = $false; continue }
    if ($inHeader) {
        if ($row -match '^\+\+\+ b/(.*?)\t?$') { $file = $Matches[1] }
        continue
    }
    if ($row.StartsWith('+')) {
        foreach ($kind in $patterns.Keys) {
            if ($row.Substring(1) -cmatch $patterns[$kind]) { $found += "$file line $line : $kind" }
        }
        $line++
    }
}

foreach ($row in git -C $Repo -c core.quotepath=off diff --cached --numstat --no-renames --diff-filter=ACM) {
    if ($row -match '^-\t-\t(.+\.(txt|md|json|cfg|ini|ya?ml|toml|xml|csv|ps1|py|js|ts|cs|gd))$') { $found += "$($Matches[1]) : the check cannot read this file. Save it as UTF-8" }
}

if ($found.Count -gt 0) {
    Write-Output 'STOP: this may be private.'
    $found | ForEach-Object { Write-Output "  $_" }
    exit 1
}
Write-Output "CLEAN: $($names.Count) files checked."
exit 0
