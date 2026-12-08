# PyInstaller spec for the Windows build of Replicator.
# Build from the repo root on Windows:
#   .venv\Scripts\python.exe -m PyInstaller packaging\windows\replicator.spec --noconfirm
# Output: dist\Replicator\Replicator.exe
#
# REPLICATOR_CONSOLE=1 builds a console exe for diagnosing start-up errors.
from __future__ import annotations

import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

ROOT = Path(SPECPATH).resolve().parent.parent

datas = [
    (str(ROOT / "replicator" / "qml"), "replicator/qml"),
    (str(ROOT / "replicator" / "shaders"), "replicator/shaders"),
    (str(ROOT / "assets"), "assets"),
    (str(ROOT / "replicator" / "fixtures"), "replicator/fixtures"),
    (str(ROOT / "docs"), "docs"),
    (str(ROOT / "replicator" / "knowledge"), "replicator/knowledge"),
    (str(ROOT / "replicator" / "llm" / "prompts"), "replicator/llm/prompts"),
    # Imported geometry and export helpers look for these names at run time.
    (str(ROOT / "vendor" / "mcp-for-blender"), "vendor/mcp-for-blender"),
]
datas += collect_data_files("trimesh")       # templates, schemas and GLTF helpers load at run time
datas += collect_data_files("collada")       # pycollada reads its 1.4.1 XML schema from package data

binaries = (collect_dynamic_libs("manifold3d")
            + collect_dynamic_libs("cascadio")
            + collect_dynamic_libs("shapely"))

hiddenimports = [
    "PySide6.QtQuick",
    "PySide6.QtQuick3D",
    "PySide6.QtQuickControls2",
    "PySide6.QtQml",
    "PySide6.QtSvg",
    "PySide6.QtNetwork",
    "PySide6.QtOpenGL",
    "shiboken6",
    "manifold3d",
    "trimesh",
    "cascadio",
    "collada",
    "jsonpatch",
    "jsonpointer",
    "shapely",
    "lxml.etree",
    "lxml._elementpath",
    "scipy.spatial",
    "scipy.sparse",
    "scipy.sparse.csgraph",
    "PIL.Image",
]

ico_path = ROOT / "assets" / "replicator.ico"
if not ico_path.is_file():
    raise SystemExit(f"Missing required Windows icon: {ico_path}")

a = Analysis(
    [str(ROOT / "packaging" / "windows" / "entry.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtWebEngineQuick",
        "PySide6.Qt3DCore",
        "PySide6.QtCharts",
        "PySide6.QtDataVisualization",
        "PySide6.QtGraphs",
        "PySide6.QtMultimedia",
        "PySide6.QtWebChannel",
        "PySide6.QtWebSockets",
        "tkinter",
        "pytest",
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Replicator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=os.environ.get("REPLICATOR_CONSOLE") == "1",
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ico_path),
    version=str(ROOT / "packaging" / "windows" / "version_info.txt"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Replicator",
)
