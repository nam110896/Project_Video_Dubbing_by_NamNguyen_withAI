$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ProgressPreference = 'SilentlyContinue'
$work = Join-Path $PWD '.work'
New-Item -ItemType Directory -Force $work | Out-Null

function Get-VerifiedFile($uri, $target, $hash) {
    if (!(Test-Path $target) -or (Get-FileHash $target).Hash -ne $hash) {
        Invoke-WebRequest -UseBasicParsing -Uri $uri -OutFile $target
    }
    if ((Get-FileHash $target).Hash -ne $hash) { throw "Download checksum mismatch for $target" }
}
function Find-Compiler {
    foreach ($dir in @([Environment]::GetFolderPath('ProgramFilesX86'), "$env:LOCALAPPDATA\Programs", $env:ProgramFiles)) {
        $exe = Join-Path $dir 'Inno Setup 6\ISCC.exe'
        if (Test-Path $exe) { return $exe }
    }
}
function Invoke-BuildStep {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Build step failed with exit code $LASTEXITCODE" }
}
if (![Environment]::Is64BitOperatingSystem) { throw '64-bit Windows is required.' }
if (!(Test-Path bin\ffmpeg.exe) -or !(Test-Path bin\ffprobe.exe)) { throw 'Extract the whole project before rebuilding.' }
$iscc = Find-Compiler
if (!$iscc) {
    Write-Host 'Please complete the Inno Setup developer tools wizard with its default folder.'
    $setup = Join-Path $work 'innosetup-6.4.3.exe'
    Get-VerifiedFile 'https://github.com/jrsoftware/issrc/releases/download/is-6_4_3/innosetup-6.4.3.exe' $setup 'f3c42116542c4cc57263c5ba6c4feabfc49fe771f2f98a79d2f7628b8762723b'
    Start-Process -FilePath $setup -ArgumentList '/CURRENTUSER','/NOICONS' -Wait
    $iscc = Find-Compiler
    if (!$iscc) { throw 'Inno Setup 6 compiler not found.' }
}
$python = Join-Path $work 'runtime\tools\python.exe'
if (!(Test-Path $python)) {
    Write-Host 'Preparing private Python 3.12 build environment...'
    $archive = Join-Path $work 'python.zip'
    Get-VerifiedFile 'https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg' $archive '0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8'
    Expand-Archive -LiteralPath $archive -DestinationPath (Join-Path $work 'runtime') -Force
}
$env:PYTHONNOUSERSITE = '1'
Invoke-BuildStep $python @('-m','pip','install','-r','requirements.txt')
Invoke-BuildStep $python @('-m','pytest','tests','-q')
Invoke-BuildStep $python @('-m','PyInstaller','--workpath','.work\pyi','--distpath','dist','--clean','--noconfirm','packaging\app.spec')
Invoke-BuildStep $iscc @('packaging\installer.iss')
