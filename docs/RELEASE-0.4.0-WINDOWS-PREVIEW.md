# Replicator 0.4.0 Windows preview

This is a Windows preview of the customer build. Unzip the whole folder and run `Replicator.exe`. It starts without Python, a model server, or a network.

## What is in this build

- Windows onedir packaging with an icon and a version resource.
- A water-loop audit with cited pump, flow, radiator, coolant and material rules.
- Flow direction arrows on pipe runs (off by default; **View > Flow indicators**, key L).
- **Help > Sources and limits**, with links to the cooling and CAD source tables.
- Preferences and Commander fit smaller screens.
- User settings under `%APPDATA%\Replicator`.

## Known limits

- Code signing is pending. SmartScreen will warn on first launch. Choose **More info**, then **Run anyway**.
- This preview is built from `main` at 0.4.0. It includes the 0.3.0 mainline features.
- There is no installer yet. Unzip the folder and run the exe.
- Blender, ComfyUI and local model servers are optional. The bundled samples work without them.

## Checks

- Linux test suite: 281 passed, 6 skipped.
- Windows test suite: 286 passed, 8 skipped.
- PyInstaller smoke test passed.
- Clean-environment launch, D3D11 launch, Sources panel and Preferences panel passed.

## SHA256

See `Replicator-0.4.0-win64.sha256` beside the zip.
