# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller recipe for the BPI Windows desktop application."""
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT = Path(SPECPATH).resolve().parent
ASSETS = ROOT / "desktop" / "assets"
PAYLOAD = ROOT / "build" / "tesseract"

datas = [
    (str(ROOT / "frontend" / "dist"), "frontend/dist"),
    (str(ROOT / "desktop" / "splash.html"), "desktop"),
    (str(ASSETS), "desktop/assets"),
    (str(ROOT / "docs"), "docs"),
    (str(ROOT / "README.md"), "."),
    (str(ROOT / "CHANGELOG.md"), "."),
    (str(ROOT / "THIRD-PARTY-NOTICES.txt"), "."),
]
binaries = []
hiddenimports = []

if PAYLOAD.exists():
    datas.append((str(PAYLOAD), "tools/tesseract"))

for package in ("webview", "pythonnet", "pillow_heif", "imagehash"):
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

hiddenimports += collect_submodules("uvicorn")
hiddenimports += collect_submodules("app")
hiddenimports += [
    "clr",
    "clr_loader",
    "pythonnet",
    "webview.platforms.edgechromium",
    "webview.platforms.winforms",
    "sqlalchemy.dialects.sqlite",
    "sqlalchemy.dialects.sqlite.pysqlite",
    "pydantic_settings",
    "multipart",
    "openpyxl",
    "openpyxl.cell._writer",
]

a = Analysis(
    [str(ROOT / "desktop" / "bpi_desktop.py")],
    pathex=[str(ROOT / "backend"), str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "paddle",
        "paddleocr",
        "paddlex",
        "modelscope",
        "matplotlib",
        "pandas",
        "pytest",
        "IPython",
        "PyQt5",
        "PyQt6",
        "PySide6",
        "tkinter",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="BPI",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    icon=str(ASSETS / "bpi.ico"),
    version=str(ROOT / "desktop" / "version_info.txt"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="BPI",
)
