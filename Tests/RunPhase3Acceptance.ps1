[CmdletBinding()]
param(
    [string]$EngineRoot = 'F:\levn\game\Epic\UE_5.9',
    [switch]$NewSystemsOnly,
    [switch]$ManualStart,
    [ValidateSet('Default', 'D3D11')][string]$RHI = 'Default'
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$projectFile = Join-Path $projectRoot 'WastelandAdventure.uproject'
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path -LiteralPath $projectFile)) { throw "Project missing: $projectFile" }
if (-not (Test-Path -LiteralPath $editor)) { throw "Editor missing: $editor" }
if (Get-Process -Name UnrealEditor -ErrorAction SilentlyContinue) { throw 'Close Unreal Editor safely before melee acceptance.' }

# Each attempt has its own directory. Failed attempts are never overwritten by a rerun.
$evidence = Join-Path $projectRoot ('Saved\Verification\Phase3Complete\Run-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
$reportRoot = Join-Path $evidence 'Report'
$runLog = Join-Path $evidence 'Phase3Acceptance.log'
$filter = if ($NewSystemsOnly) { 'WastelandAdventure.Phase3.' } else { 'WastelandAdventure.' }
$expected = @(
    'WastelandAdventure.Phase3.FeedbackState30FPS',
    'WastelandAdventure.Phase3.FeedbackState60FPS',
    'WastelandAdventure.Phase3.DeathRespawn30FPS',
    'WastelandAdventure.Phase3.DeathRespawn60FPS',
    'WastelandAdventure.Phase3.Stability30FPS',
    'WastelandAdventure.Phase3.Stability60FPS'
)
if (-not $NewSystemsOnly) {
    $expected += @(
        'WastelandAdventure.Combat.HitTiming30FPS',
        'WastelandAdventure.Combat.HitTiming60FPS',
        'WastelandAdventure.Combat.Montage30FPS',
        'WastelandAdventure.Combat.Montage60FPS',
        'WastelandAdventure.Combat.MeleeRulesPIE',
        'WastelandAdventure.Combat.MeleeStatePIE',
        'WastelandAdventure.Combat.MeleeBoundaryPIE',
        'WastelandAdventure.Combat.MeleeInputPIE',
        'WastelandAdventure.Character.AnimationPIE',
        'WastelandAdventure.Character.CameraPIE',
        'WastelandAdventure.Character.DodgePIE',
        'WastelandAdventure.Character.Integration30FPS',
        'WastelandAdventure.Character.Integration60FPS',
        'WastelandAdventure.Character.SprintPIE',
        'WastelandAdventure.Health.ActorPIE',
        'WastelandAdventure.Health.ComponentRules',
        'WastelandAdventure.Stamina.ComponentRules',
        'WastelandAdventure.Stamina.Integration30FPS',
        'WastelandAdventure.Stamina.Integration60FPS'
    )
}
$arguments = @(
    $projectFile,
    '/Game/ThirdPerson/Lvl_ThirdPerson',
    '-unattended', '-nosplash', '-nop4', '-nosound', '-NoLiveCoding',
    # Keep the editor Home Panel internet check out of the offline game acceptance session.
    '-ini:Engine:[ConsoleVariables]:HomeScreen.EnableHomeScreen=0',
    '-TestExit=Automation Test Queue Empty',
    "-ReportExportPath=$reportRoot",
    "-ABSLOG=$runLog"
)
if ($RHI -eq 'D3D11') { $arguments += '-d3d11' }
if ($ManualStart) {
    Write-Host "After foreground inspection, stop PIE and enter: Automation RunTests $filter"
} else {
    $arguments += "-ExecCmds=Automation RunTests $filter"
}
$startedAt = Get-Date
[ordered]@{
    StartedAt = $startedAt.ToString('o'); Mode = $(if ($NewSystemsOnly) { 'NewSystemsOnly' } else { 'ThirdPhaseAndRegression' });
    ManualStart = [bool]$ManualStart; RHI = $RHI; Filter = $filter;
    Editor = $editor; Arguments = $arguments; ExpectedTests = $expected;
    RenderedEditor = $true; NullRHI = $false
} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $evidence 'RunConfiguration.json') -Encoding UTF8
Write-Host "PHASE3_ACCEPTANCE_EVIDENCE=$evidence"
& $editor @arguments | Out-Host
$editorExit = $LASTEXITCODE

$reportFile = Join-Path $reportRoot 'index.json'
$failures = @()
$report = $null
if (Test-Path -LiteralPath $reportFile) {
    try { $report = Get-Content -LiteralPath $reportFile -Raw | ConvertFrom-Json }
    catch { $failures += 'Runtime report could not be parsed: ' + $_.Exception.Message }
} else { $failures += 'Runtime report is missing.' }
foreach ($name in $expected) {
    $items = @($report.tests | Where-Object fullTestPath -eq $name)
    if ($items.Count -ne 1) { $failures += "Missing or duplicated test: $name" }
    elseif ($items[0].state -ne 'Success' -or $items[0].errors -ne 0) { $failures += "Test failed or has errors: $name" }
}
if ($null -ne $report -and ($report.failed -ne 0 -or $report.notRun -ne 0 -or $report.inProcess -ne 0)) {
    $failures += 'Runtime report contains failed, not-run, or in-process tests.'
}

# Historical startup Condition failures are counted and retained, never removed from the log.
# The same text during a test remains an error. Any other startup/runtime/shutdown critical error fails the run.
$lines = if (Test-Path -LiteralPath $runLog) { @(Get-Content -LiteralPath $runLog) } else { @() }
$firstTest = -1
$queueEmpty = -1
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($firstTest -lt 0 -and $lines[$i] -match 'LogAutomationController:.*Test Started\..*Path=\{WastelandAdventure\.') { $firstTest = $i }
    if ($firstTest -ge 0 -and $lines[$i] -match 'LogAutomationCommandLine:.*Automation Test Queue Empty \d+ tests performed\.') { $queueEmpty = $i }
}
$criticalPattern = '\b(?:Error:|Fatal:)|Fatal error:|Assertion failed|Ensure condition failed'
$knownStartupPattern = 'LogAutomationTest:\s*Error:\s*Condition failed\s*$'
$startupLines = @()
$testLines = @()
$shutdownLines = @()
if ($firstTest -ge 0) {
    if ($firstTest -gt 0) { $startupLines = @($lines[0..($firstTest - 1)]) }
    if ($queueEmpty -ge $firstTest) {
        $testLines = @($lines[$firstTest..$queueEmpty])
        if ($queueEmpty + 1 -lt $lines.Count) { $shutdownLines = @($lines[($queueEmpty + 1)..($lines.Count - 1)]) }
    }
}
$knownStartupErrors = @($startupLines | Where-Object { $_ -match $knownStartupPattern })
$unexpectedStartup = @($startupLines | Where-Object { $_ -match $criticalPattern -and $_ -notmatch $knownStartupPattern })
$testCritical = @($testLines | Where-Object { $_ -match $criticalPattern })
$shutdownCritical = @($shutdownLines | Where-Object { $_ -match $criticalPattern })
if ($firstTest -lt 0 -or $queueEmpty -lt $firstTest) { $failures += 'Missing actual project test-start or queue-completed log interval.' }
if ($unexpectedStartup.Count -gt 0) { $failures += 'Unexpected critical errors occurred before tests.' }
if ($testCritical.Count -gt 0) { $failures += 'Critical errors occurred during the project test interval.' }
if ($shutdownCritical.Count -gt 0) { $failures += 'Critical errors occurred after the project test interval.' }
if ($editorExit -ne 0) { $failures += "Editor exited with code $editorExit" }

[ordered]@{
    HistoricalStartupConditionErrorCount = $knownStartupErrors.Count;
    HistoricalStartupConditionErrorLines = $knownStartupErrors;
    UnexpectedStartupCriticalLines = $unexpectedStartup;
    TestIntervalCriticalLines = $testCritical;
    ShutdownCriticalLines = $shutdownCritical;
    FirstTestLogLine = $(if ($firstTest -ge 0) { $firstTest + 1 } else { $null });
    QueueEmptyLogLine = $(if ($queueEmpty -ge 0) { $queueEmpty + 1 } else { $null })
} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $evidence 'LogClassification.json') -Encoding UTF8
if ($report.succeeded -ne $expected.Count) { $failures += 'Unexpected success count.' }
$pass = $failures.Count -eq 0
[ordered]@{
    VerifiedAt = (Get-Date).ToString('o'); StartedAt = $startedAt.ToString('o');
    Result = $(if ($pass) { 'PASS' } else { 'FAIL' }); EditorExitCode = $editorExit;
    Mode = $(if ($NewSystemsOnly) { 'NewSystemsOnly' } else { 'ThirdPhaseAndRegression' });
    ExpectedTestCount = $expected.Count; ExpectedTests = $expected;
    Tests = @($report.tests | Select-Object fullTestPath, state, errors, warnings);
    ReportSucceeded = $report.succeeded; ReportFailed = $report.failed; ReportNotRun = $report.notRun;
    HistoricalStartupConditionErrors = $knownStartupErrors.Count;
    UnexpectedStartupCriticalErrors = $unexpectedStartup.Count;
    TestIntervalCriticalErrors = $testCritical.Count; ShutdownCriticalErrors = $shutdownCritical.Count;
    Failures = $failures; Report = $reportFile; Log = $runLog;
    GitCommitted = $false; GitPushed = $false; GitMerged = $false
} | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath (Join-Path $evidence 'RunnerResult.json') -Encoding UTF8
Write-Host ('PHASE3_ACCEPTANCE_RESULT=' + $(if ($pass) { 'PASS' } else { 'FAIL' }) + " EDITOR_EXIT_CODE=$editorExit REPORT=$reportFile")
if (-not $pass) { Write-Host ($failures -join [Environment]::NewLine); exit 1 }
exit 0
