@echo off
setlocal
set "EDITOR=F:\levn\game\Epic\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if defined UE59_ROOT set "EDITOR=%UE59_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%EDITOR%" (
    echo Set UE59_ROOT to the UE_5.9 installation directory.
    exit /b 1
)
if not exist "%~dp0WastelandAdventure.uproject" exit /b 2
if not exist "%~dp0Binaries\Win64\UnrealEditor-WastelandAdventure.dll" (
    echo Build the Editor target with Tests\BuildEditor.ps1 first.
    exit /b 3
)
for %%L in (Prologue\Rooms02\L_PR02_MercerHome Prologue\Rooms02\L_PR02_CedarHollowPD Asylum\L_Asylum_Arrival_01) do (
    if not exist "%~dp0Content\Maps\%%L.umap" exit /b 4
)
if /i "%~1"=="--check" (
    echo Home, police station and chapter one are present.
    exit /b 0
)
if /i "%~1"=="home" goto home
if /i "%~1"=="station" goto station
if /i "%~1"=="arrival" goto arrival
echo [1] Mercer home       [2] Cedar Hollow PD       [3] Asylum entrance       [Q] Quit
choice /c 123Q /n /m "Open in UE 5.9: "
if errorlevel 4 exit /b 0
if errorlevel 3 goto arrival
if errorlevel 2 goto station
:home
set "LEVEL=/Game/Maps/Prologue/Rooms02/L_PR02_MercerHome"
goto launch
:station
set "LEVEL=/Game/Maps/Prologue/Rooms02/L_PR02_CedarHollowPD"
goto launch
:arrival
set "LEVEL=/Game/Maps/Asylum/L_Asylum_Arrival_01"
:launch
start "" /D "%~dp0" "%EDITOR%" "%~dp0WastelandAdventure.uproject" "%LEVEL%" -d3d12 -NoLiveCoding -NoSplash -NoP4
