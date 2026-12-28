@echo off
setlocal
set "EDITOR=F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if defined UE59_ROOT set "EDITOR=%UE59_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
set "PROJECT=%~dp0WastelandAdventure.uproject"
if not exist "%EDITOR%" (
    echo Set UE59_ROOT to the UE 5.9 directory.
    exit /b 1
)
if not exist "%PROJECT%" exit /b 2
if not exist "%~dp0Binaries\Win64\UnrealEditor-WastelandAdventure.dll" (
    echo Build the editor target with Tests\BuildEditor.ps1 first.
    exit /b 3
)
if not exist "%~dp0Content\Maps\Tests\L_I03_Receipt.umap" exit /b 4
if not exist "%~dp0Content\BenRenZaiChang\CedarHollow\Interaction\I03\SK_I03_PaperHand.uasset" exit /b 5
if not exist "%~dp0Content\BenRenZaiChang\CedarHollow\Interaction\I03\SM_I03_Receipt.uasset" exit /b 6
if /i "%~1"=="--check" (
    echo I03 paths OK.
    exit /b 0
)
start "" /D "%~dp0" "%EDITOR%" "%PROJECT%" /Game/Maps/Tests/L_I03_Receipt -game -windowed -ResX=1440 -ResY=900 -d3d12 -NoLiveCoding -NoSplash -NoP4
