@echo off
setlocal
set "EDITOR=F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if defined UE59_ROOT set "EDITOR=%UE59_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
set "PROJECT=%~dp0WastelandAdventure.uproject"
if not exist "%EDITOR%" (
    echo Unreal Editor 5.9 not found. Set UE59_ROOT to your UE_5.9 directory.
    exit /b 1
)
if not exist "%PROJECT%" exit /b 2
if not exist "%~dp0Binaries\Win64\UnrealEditor-WastelandAdventure.dll" (
    echo Build the editor target with Tests\BuildEditor.ps1 first.
    exit /b 3
)
for %%M in (Prologue\Rooms02\L_PR02_MercerHome Prologue\Rooms02\L_PR02_CedarHollowPD Asylum\L_Asylum_Arrival_01) do (
    if not exist "%~dp0Content\Maps\%%M.umap" exit /b 4
)
if /i "%~1"=="--check" (
    echo Prologue paths OK.
    exit /b 0
)
start "" /D "%~dp0" "%EDITOR%" "%PROJECT%" /Game/Maps/Prologue/Rooms02/L_PR02_MercerHome -game -windowed -ResX=1440 -ResY=900 -d3d12 -NoLiveCoding -NoSplash -NoP4
