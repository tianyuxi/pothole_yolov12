# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置 —— YOLOv12 道路坑洼识别检测系统

采用 onedir 模式（一个文件夹 + exe），原因：
  * torch / ultralytics 依赖体积大（>1.5GB），onefile 每次启动都要解压，极慢
  * onedir 启动快、便于排错、便于更新模型权重

用法：
    pyinstaller build.spec --noconfirm --clean
"""

from PyInstaller.utils.hooks import collect_data_files, collect_submodules
import os

# PyInstaller 6 不再向 spec 命名空间注入 SPEC_FILE；
# 执行 spec 时 CWD 就是项目根目录，据此定位。
SPEC_DIR = os.path.abspath(os.getcwd())
WEIGHTS_DIR = os.path.join(SPEC_DIR, "weights")

datas = [
    # 随包携带的数据与配置
    ("data.yaml", "."),
    ("README.md", "."),
    # 权重放到 exe 内的 weights/ 目录（只读，用户可通过 data/weights 覆盖）
    (WEIGHTS_DIR, "weights"),
]

# 收集依赖包的隐藏数据文件
for pkg in ("ultralytics", "cv2", "numpy", "PIL", "matplotlib",
            "scipy", "PyQt5"):
    try:
        datas += collect_data_files(pkg, include_py_files=False)
    except Exception:
        pass

hiddenimports = [
    # PyQt5 插件与模块
    "PyQt5.QtCore", "PyQt5.QtGui", "PyQt5.QtWidgets",
    "PyQt5.sip",
    # 应用模块
    "UiMain", "LoginWindow", "app_paths",
    # 推理依赖
    "ultralytics", "ultralytics.models.yolo",
    "ultralytics.nn.tasks", "ultralytics.utils",
    "cv2", "numpy", "yaml",
    "torch", "torchvision", "torchaudio",
    # 常见隐式依赖
    "PSF", "PIL._tkinter_finder",
    "engineio.async_drivers.threading",
]

try:
    hiddenimports += collect_submodules("ultralytics")
except Exception:
    pass

block_cipher = None

a = Analysis(
    ["main.py"],
    pathex=[SPEC_DIR],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除与本项目无关的重型模块，减小体积
        "tkinter", "IPython", "jupyter", "notebook",
        "pytest", "setuptools",
        "matplotlib.tests", "scipy.tests", "numpy.testing",
        "PyQt5.QtWebEngineWidgets", "PyQt5.QtQml", "PyQt5.QtQuick",
        "PyQt5.QtMultimedia", "PyQt5.QtBluetooth", "PyQt5.QtNetworkAuth",
        "curses",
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
    name="PotholeDetection",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,               # torch DLL 用 UPX 压缩容易损坏
    console=False,           # 隐藏控制台窗口（纯 GUI）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="PotholeDetection",
)
