param(
    [string]$InstalledApp = (Join-Path $env:LOCALAPPDATA 'Programs\VietnameseSubtitleAIDubberPro')
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$internal = Join-Path $InstalledApp '_internal'
if (!(Test-Path -LiteralPath (Join-Path $internal 'bin\ffmpeg.exe')) -or
    !(Test-Path -LiteralPath (Join-Path $internal 'bin\ffprobe.exe')) -or
    !(Test-Path -LiteralPath (Join-Path $internal 'models\model_manifest.json'))) {
    throw "Install Video Dubber Pro 2.2.6+ first, or pass -InstalledApp with its application folder."
}
# Copy bundled resources only. Never copy per-user projects or credentials.
foreach ($name in @('bin','models','notices')) {
    $src = Join-Path $internal $name
    if (Test-Path -LiteralPath $src) {
        $dst = Join-Path $repo $name
        New-Item -ItemType Directory -Force -Path $dst | Out-Null
        Get-ChildItem -LiteralPath $src -Force | Copy-Item -Destination $dst -Recurse -Force
    }
}
Write-Host "Local runtime resources copied. Run python main.py from the repository."
