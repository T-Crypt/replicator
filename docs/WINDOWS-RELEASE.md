# Windows release check

Replicator builds as a PyInstaller onedir application. The folder `dist\Replicator\` is the product. Ship the whole
folder, not `Replicator.exe` alone.

## Build on Windows

```powershell
python -m venv .venv
.venv\Scripts\pip install -r packaging\windows\requirements.lock
powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1
```

The script removes the old `dist\Replicator`, clears `PYTHONPATH`, `QT_PLUGIN_PATH` and `QML2_IMPORT_PATH`, checks the
required QML modules and platform plugin, and runs a screenshot smoke test. Use `-SkipSmoke` only for a quick build,
never for a release.

## What the 0.1.0 build contains

- `Replicator.exe` with icon and version resource.
- `_internal\qml` with the app QML and `_internal\PySide6\qml` with QtQuick, Controls, Dialogs, Layouts, Shapes,
  QtQuick3D, QtCore and QtQml.
- `_internal\PySide6\plugins\platforms\qwindows.dll`.
- VC runtime DLLs under `_internal\PySide6`, including `MSVCP140.dll` and `VCRUNTIME140.dll`.
- `opengl32sw.dll` for the software fallback.
- `trimesh` templates, pycollada schema, shapely GEOS DLLs, cascadio and manifold3d companion DLLs.

## Clean-machine test

1. Use Windows 11 with no Python, no Qt SDK and no build tools.
2. Download the zip through Edge so the Mark-of-the-Web is attached.
3. Run Defender with cloud protection on and confirm it does not quarantine the app.
4. Launch from a shortcut whose working directory is the app folder.
5. Open `replicator\fixtures\rocket_engine.json`, open `replicator\fixtures\gaming_pc_liquid.json`, and run the cooling audit.
6. Open Help, Sources and limits, and follow one link.
7. Disconnect the network and repeat steps 4 and 5. The app must start and the sample builds must open without a
   model server.
8. On an NVIDIA-only PC, check that the D3D11 viewport draws and the app does not quit. The Linux iGPU rule does not
   apply on Windows.
9. Close the window and confirm the process exits in Task Manager.

Current limits: the build is unsigned, so SmartScreen shows "Windows protected your PC" until a code-signing
certificate is added. Windows Sandbox was disabled on the build host, so the 0.1.0 check covers a clean environment
and a separate folder, not a fresh Windows image.

## Logs

A windowed build hides start-up errors. For diagnosis, build with `-Console` or run `Replicator.exe` from
`cmd.exe`. The console build prints QML load errors and the Python traceback.
