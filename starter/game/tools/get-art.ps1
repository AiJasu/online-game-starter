# Gets free textures and 3D models from Poly Haven (licence CC0: free for any use, no credit needed)
# and writes the source into docs/CREDITS.md. Takes only picture and model files, never programs.
#
# 1. Search. Shows up to 6 hits and saves their preview pictures in build/art-preview:
#    powershell -NoProfile -ExecutionPolicy Bypass -File tools/get-art.ps1 -Kind textures -Find "concrete floor"
# 2. Get one of them:
#    powershell -NoProfile -ExecutionPolicy Bypass -File tools/get-art.ps1 -Kind textures -Get concrete_floor_01 -To assets/textures
#
# -Kind   textures or models
# -Size   1k (normal), 2k (large surfaces) or 4k (only when he wants the detail)
# -Normal gl (Godot, Unity, browser) or dx (Unreal). Only for textures
# Exit code 0 = done, 1 = nothing found or failed.

param(
    [Parameter(Mandatory = $true)][ValidateSet('textures', 'models')][string]$Kind,
    [string]$Find,
    [string]$Get,
    [string]$To,
    [ValidateSet('1k', '2k', '4k')][string]$Size = '1k',
    [ValidateSet('gl', 'dx')][string]$Normal = 'gl'
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$root = Split-Path $PSScriptRoot

function New-Client {
    $client = New-Object Net.WebClient
    $client.Encoding = [Text.Encoding]::UTF8
    $client.Headers['User-Agent'] = 'friends-game-art/1.0'
    return $client
}

function Get-Json([string]$Address) {
    return (New-Client).DownloadString($Address) | ConvertFrom-Json
}

function Save-File($Entry, [string]$Path) {
    if ($Entry.url -notmatch '^https://dl\.polyhaven\.org/') { throw "unexpected address for $Path" }
    if ($Path -notmatch '\.(jpg|png|gltf|bin)$') { throw "unexpected kind of file: $Path" }
    New-Item -ItemType Directory -Force -Path (Split-Path $Path) | Out-Null
    (New-Client).DownloadFile($Entry.url, $Path)
    $hash = [Security.Cryptography.MD5]::Create().ComputeHash([IO.File]::ReadAllBytes($Path))
    if ([BitConverter]::ToString($hash).Replace('-', '') -ne $Entry.md5) { throw "damaged download: $Path" }
}

try {
    if (-not $Find -and -not $Get) { throw 'use -Find "words" or -Get name' }
    $all = Get-Json "https://api.polyhaven.com/assets?type=$Kind"

    if ($Find) {
        $words = @($Find.ToLowerInvariant() -split '\s+' | Where-Object { $_ })
        $hits = foreach ($entry in $all.PSObject.Properties) {
            $a = $entry.Value
            $text = (@($entry.Name, $a.name, $a.category) + @($a.tags) + @($a.categories) -join ' ').ToLowerInvariant()
            $missing = @($words | Where-Object { -not $text.Contains($_) })
            if ($missing.Count -eq 0) { [pscustomobject]@{ Name = $entry.Name; Info = $a } }
        }
        $hits = @($hits | Sort-Object { -[long]$_.Info.download_count } | Select-Object -First 6)
        if ($hits.Count -eq 0) { throw "nothing found for '$Find'. Try one simpler English word" }
        $folder = Join-Path $root 'build\art-preview'
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        foreach ($hit in $hits) {
            $picture = Join-Path $folder "$($hit.Name).png"
            (New-Client).DownloadFile("https://cdn.polyhaven.com/asset_img/thumbs/$($hit.Name).png?width=256&height=256&format=png", $picture)
            "$($hit.Name) | $($hit.Info.description) | build/art-preview/$($hit.Name).png"
        }
        exit 0
    }

    if (-not $To) { throw 'say where it goes, for example -To assets/textures' }
    if ($all.PSObject.Properties.Name -cnotcontains $Get) { throw "no $Kind called '$Get'" }
    $target = Join-Path (Join-Path $root $To) $Get
    if (Test-Path -LiteralPath $target) { throw "$To/$Get is already there" }
    $files = Get-Json "https://api.polyhaven.com/files/$Get"

    if ($Kind -eq 'textures') {
        $saved = 0
        foreach ($map in 'Diffuse', "nor_$Normal", 'Rough', 'AO', 'Metal') {
            $entry = $files.$map.$Size.jpg
            if ($entry) { Save-File $entry (Join-Path $target "$($Get)_$($map.ToLowerInvariant()).jpg"); $saved++ }
        }
        if (-not $files.Diffuse.$Size.jpg) { throw "'$Get' has no plain color picture. Take another one" }
    }
    else {
        $model = $files.gltf.$Size.gltf
        if (-not $model) { throw "'$Get' has no model in size $Size" }
        Save-File $model (Join-Path $target "$Get.gltf")
        $saved = 1
        foreach ($part in $model.include.PSObject.Properties) {
            if ($part.Name -notmatch '^[\w./-]+$' -or $part.Name -match '\.\.|^/') { throw "unexpected file name: $($part.Name)" }
            Save-File $part.Value (Join-Path $target ($part.Name -replace '/', '\'))
            $saved++
        }
    }

    $authors = $all.$Get.authors.PSObject.Properties.Name -join ', '
    $row = "| $To/$Get | $authors | https://polyhaven.com/a/$Get | CC0 | $(Get-Date -Format 'yyyy-MM-dd') | no |"
    $credits = Join-Path $root 'docs\CREDITS.md'
    $old = [IO.File]::ReadAllText($credits).TrimEnd()
    [IO.File]::WriteAllText($credits, "$old`n$row`n", (New-Object Text.UTF8Encoding $false))
    "DONE: $saved files in $To/$Get, line added to docs/CREDITS.md"
    exit 0
}
catch {
    if ($target -and $files -and (Test-Path -LiteralPath $target)) { Remove-Item -LiteralPath $target -Recurse -Force }
    "FAILED: $($_.Exception.Message)"
    exit 1
}
