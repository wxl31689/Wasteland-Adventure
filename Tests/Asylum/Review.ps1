[CmdletBinding()]
param(
    [string]$EngineRoot = 'F:\levn\game\Epic\UE_5.9',
    [switch]$Walk,
    [switch]$Play
)
$ErrorActionPreference = 'Stop'
if ($Walk -and $Play) { throw 'Choose either interactive play or an automated walk' }
$project = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$engine = Join-Path $EngineRoot 'Engine'
$exe = Join-Path $engine 'Binaries\Win64\UnrealEditor.exe'
$logs = Join-Path $project 'Saved\Verification\Arrival'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$arguments = @(
    ('"' + (Join-Path $project 'WastelandAdventure.uproject') + '"'),
    '/Game/Maps/Asylum/L_Asylum_Arrival_01', '-NoLiveCoding', '-nosplash', '-d3d12',
    ('"-ABSLOG=' + (Join-Path $logs "GateReview-$stamp.log") + '"')
)
$style = 'Normal'
if ($Walk) {
    $arguments += @('"-ExecutePythonScript=' + (Join-Path $PSScriptRoot 'ArrivalWalk.py') + '"')
    $arguments += @('-RenderOffscreen','-ResX=1440','-ResY=810','-unattended','-nop4',
                    '-multiprocess','-GateAcceptance','-ArrivalTiming')
    $style = 'Hidden'
} elseif ($Play) {
    $arguments += @('-game','-windowed','-ResX=1280','-ResY=720')
}
$p = Start-Process -FilePath $exe -ArgumentList $arguments -WindowStyle $style -PassThru
Write-Output "PID=$($p.Id) GateReview-$stamp.log"