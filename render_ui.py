# -*- coding: utf-8 -*-
"""
render_ui.py
======================================================================
离屏渲染 UI 截图，用于视觉校验与文档配图

运行：
    python render_ui.py
======================================================================
"""

import os
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
from PyQt5.QtWidgets import QApplication, QDialog
from PyQt5.QtCore import QTimer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

OUT_DIR = os.path.join(BASE_DIR, "docs", "screenshots")
os.makedirs(OUT_DIR, exist_ok=True)


def grab(widget, filename):
    """抓取控件渲染结果并保存 PNG。"""
    app = QApplication.instance()
    for _ in range(3):
        app.processEvents()
    pix = widget.grab()
    path = os.path.join(OUT_DIR, filename)
    pix.save(path)
    print("saved:", path, os.path.getsize(path), "bytes")


def render_login():
    from LoginWindow import LoginWindow
    w = LoginWindow()
    w.username_input.setText("admin")
    w.password_input.setText("123456")
    w.confirm_input.setText("123456")
    w.show()
    grab(w, "01_login.png")
    w.close()


def render_main():
    import main as M
    w = M.MainWindow(username="admin")
    w.show()

    # 构造一张带「坑洼」的模拟路面图，跑一次检测填充画面与表格
    img = np.full((480, 640, 3), 120, dtype=np.uint8)
    cv2.rectangle(img, (180, 220), (420, 400), (30, 30, 30), -1)
    cv2.rectangle(img, (60, 300), (150, 360), (45, 45, 45), -1)
    tmp = os.path.join(OUT_DIR, "_sample.jpg")
    cv2.imwrite(tmp, img)

    conf = w.confidence_spinbox.value()
    iou = w.iou_spinbox.value()
    w._start_thread(tmp, conf, iou)
    for _ in range(120):
        if not w.detection_thread.isRunning():
            break
        QApplication.instance().processEvents()
        time.sleep(0.05)
    QApplication.instance().processEvents()

    # 手动填几行表格，让截图更贴近真实使用状态
    w.results_table.setRowCount(0)
    demo = [("pothole", 0.92, 181.2, 221.5),
            ("pothole", 0.87, 62.4, 301.8),
            ("pothole", 0.74, 388.0, 156.3)]
    for name, c, x, y in demo:
        w.add_detection_result(name, c, x, y)
    w.count_label.setText("目标数: %d" % len(demo))
    w.result_info.setText("检测到 %d 个目标，类别：pothole" % len(demo))
    w.update_status("正在检测图片: road_sample.jpg")
    w.fps_label.setText("FPS: 28.4")

    QApplication.instance().processEvents()
    grab(w, "02_main.png")
    w.close()
    os.remove(tmp)


def render_main_empty():
    import main as M
    w = M.MainWindow(username="admin")
    w.show()
    w.clear_results()
    QApplication.instance().processEvents()
    grab(w, "03_main_idle.png")
    w.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    render_login()
    render_main()
    render_main_empty()
    print("done")
