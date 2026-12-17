# -*- coding: utf-8 -*-
"""
app_paths.py
======================================================================
应用的路径解析工具（兼容源码运行 / PyInstaller 打包运行）

关键点：
  * 只读资源（随 exe 打包进去的模型、配置）位于 sys._MEIPASS
  * 可写数据（accounts.json、results/、用户放入的 weights/）必须放在 exe
    同目录下的 data/ 中，否则每次运行都会被解压目录清理掉
======================================================================
"""

import os
import sys
import tempfile


def is_frozen():
    """是否运行于 PyInstaller 打包环境。"""
    return getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")


def bundle_dir():
    """只读资源目录：源码运行时为项目根目录，打包时为 _MEIPASS。"""
    if is_frozen():
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def app_dir():
    """可写数据根目录：源码运行时为项目根目录，打包时为 exe 所在目录。"""
    if is_frozen():
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def user_data_dir():
    """可写数据目录，打包后统一放到 exe 同级的 data/。"""
    if is_frozen():
        path = os.path.join(app_dir(), "data")
    else:
        path = app_dir()
    os.makedirs(path, exist_ok=True)
    return path


def results_dir():
    """检测结果输出目录。"""
    path = os.path.join(user_data_dir(), "results")
    os.makedirs(path, exist_ok=True)
    return path


def accounts_path():
    """账户文件路径。"""
    return os.path.join(user_data_dir(), "accounts.json")


def user_weights_dir():
    """用户权重目录（优先于内置权重）。"""
    path = os.path.join(user_data_dir(), "weights")
    os.makedirs(path, exist_ok=True)
    return path


def bundled_weights_dir():
    """随包携带的权重目录（只读）。"""
    return os.path.join(bundle_dir(), "weights")


def pack_path(*parts):
    """拼接相对于只读资源目录的路径。"""
    return os.path.join(bundle_dir(), *parts)


# 兼容原有代码的别名
BASE_DIR = bundle_dir()
RESULT_DIR = results_dir()
