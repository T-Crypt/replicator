# Build the Windows executable on this machine.
#   powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1
# Optional: -Console for a console build that prints start-up errors.
# Optional: -SkipSmoke to skip the launch and screenshot check.
param([switch]$Console, [switch]$SkipSmoke)
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$root = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    throw "Create the venv first: python -m venv .venv; .venv\Scripts\pip install -r packaging\windows\requirements.lock"
}

# A developer shell can leak settings that corrupt PyInstaller's analysis.
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
Remove-Item Env:QT_PLUGIN_PATH -ErrorAction SilentlyContinue
Remove-Item Env:QML2_IMPORT_PATH -ErrorAction SilentlyContinue

if ($Console) { $env:REPLICATOR_CONSOLE = "1" } else { Remove-Item Env:REPLICATOR_CONSOLE -ErrorAction SilentlyContinue }

# Old output must never be mistaken for a fresh build.
if (Test-Path "$root\dist\Replicator") {
    Remove-Item -Recurse -Force "$root\dist\Replicator"
}

& $py -m PyInstaller packaging\windows\replicator.spec --noconfirm --clean
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed with exit code $LASTEXITCODE" }

$exe = Join-Path $root "dist\Replicator\Replicator.exe"
if (-not (Test-Path $exe)) { throw "Expected output binary missing: $exe" }

$required = @(
    "_internal\replicator\qml\Main.qml",
    "_internal\replicator\qml\panels\Sources.qml",
    "_internal\replicator\shaders\holo.frag",
    "_internal\replicator\fixtures\rocket_engine.json",
    "_internal\replicator\knowledge\pc_water_cooling.md",
    "_internal\replicator\llm\prompts\program.md",
    "_internal\docs\COOLING-SOURCES.md",
    "_internal\docs\CAD-SOURCES.md",
    "_internal\PySide6\plugins\platforms\qwindows.dll",
    "_internal\PySide6\qml\QtQuick\Controls\qmldir",
    "_internal\PySide6\qml\QtQuick\Dialogs\qmldir",
    "_internal\PySide6\qml\QtQuick\Layouts\qmldir",
    "_internal\PySide6\qml\QtQuick\Shapes\qmldir",
    "_internal\PySide6\qml\QtQuick3D\qmldir",
    "_internal\PySide6\qml\QtCore\qmldir",
    "_internal\PySide6\qml\QtQml\qmldir"
)
foreach ($rel in $required) {
    $p = Join-Path $root "dist\Replicator\$rel"
    if (-not (Test-Path $p)) { throw "Built executable is missing $rel" }
}

if (-not $SkipSmoke) {
    $shot = Join-Path $env:TEMP "replicator_smoke_win.png"
    $fixture = Join-Path $root "replicator\fixtures\rocket_engine.json"
    Remove-Item $shot -ErrorAction SilentlyContinue
    # A GUI-subsystem exe can return before PowerShell sees the process exit. Start-Process -Wait is explicit.
    $proc = Start-Process -FilePath $exe -ArgumentList "`"$fixture`" --software --shot `"$shot`"" -PassThru -Wait
    if ($proc.ExitCode -ne 0) {
        throw "Post-build smoke test failed with exit code $($proc.ExitCode)"
    }
    for ($i = 0; $i -lt 60 -and -not (Test-Path $shot); $i++) { Start-Sleep -Milliseconds 500 }
    if (-not (Test-Path $shot)) {
        throw "Post-build smoke test produced no screenshot: $shot"
    }
    Write-Host "Smoke test passed: $shot"
}

Write-Host "Built $exe"
