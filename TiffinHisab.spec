# -*- mode: python ; coding: utf-8 -*-

import os
import sys

block_cipher = None

assets_dir = os.path.abspath('assets')

datas = [
    (assets_dir, 'assets'),
]

hiddenimports = [
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'sqlalchemy',
    'sqlalchemy.sql.default_comparator',
    'sqlalchemy.ext.baked',
    'pandas',
    'openpyxl',
    'reportlab',
    'reportlab.platypus',
    'reportlab.lib.colors',
    'reportlab.lib.pagesizes',
    'PIL',
    'sqlite3'
]

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'torch', 'torchvision', 'tensorflow', 'tensorboard', 'scipy',
        'sklearn', 'matplotlib', 'notebook', 'jedi', 'IPython', 'cv2',
        'PIL._tkinter_finder', 'tkinter', 'ultralytics', 'opentelemetry',
        'yt_dlp', 'altair', 'pytest', 'zmq', 'cloudpickle', 'lxml',
        'botocore', 'boto3', 'cryptography', 'Cryptodome', 'bs4',
        'fitz', 'pdf2image', 'polars', 'pyarrow', 'xgboost', 'moviepy'
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='TiffinHisab',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False, # NO TERMINAL OR COMMAND PROMPT WINDOW
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(assets_dir, 'app_icon.ico')
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='TiffinHisab',
)
