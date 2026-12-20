# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

bs4_datas, bs4_binaries, bs4_hidden = collect_all("bs4")

driver_data, driver_bins, driver_imports = collect_all("playwright")
block_cipher = None

a = Analysis(
    ["launcher.py"],
    pathex=[],
    binaries=bs4_binaries + driver_bins,
    datas=bs4_datas + driver_data,
    hiddenimports=bs4_hidden + driver_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Pasajes Accesibles CNRT",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="Pasajes Accesibles CNRT",
)
