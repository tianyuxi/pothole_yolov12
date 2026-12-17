# -*- coding: utf-8 -*-
"""
test_system.py
======================================================================
系统自动化测试脚本（离屏渲染，无需手动交互）

覆盖范围：
  1. 登录 / 注册 / 密码校验 / 账户持久化
  2. UI 构建与样式应用
  3. 参数滑块 ↔ 数值框双向联动
  4. 图片检测全流程（含检测线程、表格填充、双画面渲染）
  5. 视频检测全流程（含结果视频写入）
  6. 检测线程停止 / 按钮状态管理
  7. 结果表格与双画面显示函数
  8. 状态栏动态时间戳

运行：
    python test_system.py
======================================================================
"""

import os
import sys
import time
import shutil
import tempfile

# 必须放在 QApplication 之前
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
from PyQt5.QtWidgets import QApplication, QDialog

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

PASS, FAIL = [], []


def check(name, cond, detail=""):
    if cond:
        PASS.append(name)
        print("  [PASS] %s" % name)
    else:
        FAIL.append((name, detail))
        print("  [FAIL] %s  %s" % (name, detail))
    return cond


def section(title):
    print("\n%s\n%s\n%s" % ("=" * 64, title, "=" * 64))


def make_test_video(path, frames=12, size=(320, 240)):
    """生成一段测试视频（灰底 + 深色矩形，模拟坑洼）。"""
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(path, fourcc, 10.0, size)
    for i in range(frames):
        frame = np.full((size[1], size[0], 3), 140, dtype=np.uint8)
        cv2.rectangle(frame, (60 + i, 80), (160 + i, 170), (40, 40, 40), -1)
        writer.write(frame)
    writer.release()


def patch_modal_dialogs():
    """把 QMessageBox 的模态弹窗替换为自动关闭，避免离屏测试阻塞。

    记录被调用过的弹窗类型，便于断言「确实弹出了警告」。
    """
    from PyQt5.QtWidgets import QMessageBox

    DIALOG_CALLS = []

    def _make(name, result):
        def _fn(parent, *args, **kwargs):
            DIALOG_CALLS.append((name, args))
            return result
        return staticmethod(_fn)

    QMessageBox.warning = _make("warning", QMessageBox.Ok)
    QMessageBox.critical = _make("critical", QMessageBox.Ok)
    QMessageBox.information = _make("information", QMessageBox.Ok)
    QMessageBox.question = _make("question", QMessageBox.Ok)
    return DIALOG_CALLS


# =====================================================================
def test_login_register(app):
    section("1. 登录 / 注册模块")

    import LoginWindow
    from LoginWindow import (LoginWindow as LW, _hash_password, load_accounts)

    accounts_file = LoginWindow.ACCOUNTS_FILE
    backup = None
    if os.path.exists(accounts_file):
        backup = accounts_file + ".bak"
        shutil.copy2(accounts_file, backup)
    if os.path.exists(accounts_file):
        os.remove(accounts_file)

    # 密码过短应被拒绝
    win = LW()
    win.username_input.setText("tester")
    win.password_input.setText("123")
    win.confirm_input.setText("123")
    win.handle_register()
    check("密码长度 < 6 被拒绝", "tester" not in load_accounts())

    # 两次密码不一致应被拒绝
    win.password_input.setText("test1234")
    win.confirm_input.setText("test5678")
    win.handle_register()
    check("两次密码不一致被拒绝", "tester" not in load_accounts())

    # 正常注册
    win.password_input.setText("test1234")
    win.confirm_input.setText("test1234")
    win.handle_register()
    accounts = load_accounts()
    check("注册成功并写入 accounts.json", "tester" in accounts)
    check("密码以 SHA-256 哈希存储（非明文）",
          accounts.get("tester") not in (None, "test1234")
          and len(accounts.get("tester", "")) == 64)
    check("哈希值可复现",
          accounts.get("tester") == _hash_password("test1234"))

    # 重复注册
    win.handle_register()
    check("重复用户名被拒绝", len(load_accounts()) == 1)

    # 错误密码登录
    win2 = LW()
    win2.username_input.setText("tester")
    win2.password_input.setText("wrongpass")
    win2.handle_login()
    check("错误密码登录失败", win2.result() != QDialog.Accepted)

    # 空输入登录
    win3 = LW()
    win3.username_input.setText("")
    win3.password_input.setText("")
    win3.handle_login()
    check("空用户名/密码被拒绝", win3.result() != QDialog.Accepted)

    # 正确密码登录
    win4 = LW()
    win4.username_input.setText("tester")
    win4.password_input.setText("test1234")
    win4.handle_login()
    check("正确密码登录成功", win4.result() == QDialog.Accepted)
    check("登录返回用户名", win4.logged_in_user == "tester")

    for w in (win, win2, win3, win4):
        w.close()

    if backup and os.path.exists(backup):
        shutil.move(backup, accounts_file)
    elif os.path.exists(accounts_file):
        os.remove(accounts_file)


def test_ui_build(app):
    section("2. 主界面构建与样式")

    import main as M
    win = M.MainWindow(username="tester")

    check("主窗口创建成功", win is not None)
    check("模型加载成功", win.model is not None)
    check("模型名正确", win.model_name == "yolo12n",
          "got %s" % win.model_name)

    for attr in ("image_btn", "video_btn", "camera_btn", "stop_btn",
                 "save_btn", "model_combo", "confidence_slider",
                 "confidence_spinbox", "iou_slider", "iou_spinbox",
                 "original_image_label", "result_image_label",
                 "results_table", "status_bar"):
        check("控件存在: %s" % attr, hasattr(win, attr))

    check("结果表格 4 列（序号/类别/置信度/坐标）",
          win.results_table.columnCount() == 4)

    style = win.styleSheet()
    check("样式表已应用", len(style) > 500, "len=%d" % len(style))
    check("样式含科幻风强调色 #00c0f0", "#00c0f0" in style.lower())
    check("样式含深色背景 #000018", "#000018" in style.lower())

    win.close()


def test_param_linkage(app):
    section("3. 参数滑块 <-> 数值框 双向联动")

    import main as M
    win = M.MainWindow(username="tester")

    win.confidence_slider.setValue(60)
    check("滑块->数值框: 置信度",
          abs(win.confidence_spinbox.value() - 0.60) < 1e-6,
          "got %s" % win.confidence_spinbox.value())
    check("置信度标签同步", "0.60" in win.confidence_label.text(),
          win.confidence_label.text())

    win.iou_slider.setValue(45)
    check("滑块->数值框: IoU",
          abs(win.iou_spinbox.value() - 0.45) < 1e-6,
          "got %s" % win.iou_spinbox.value())
    check("IoU 标签同步", "0.45" in win.iou_label.text(),
          win.iou_label.text())

    win.confidence_spinbox.setValue(0.33)
    check("数值框->滑块: 置信度",
          win.confidence_slider.value() == 33,
          "got %s" % win.confidence_slider.value())

    win.iou_spinbox.setValue(0.88)
    check("数值框->滑块: IoU",
          win.iou_slider.value() == 88,
          "got %s" % win.iou_slider.value())

    win.close()


def test_image_detection(app):
    section("4. 图片检测全流程")

    import main as M
    win = M.MainWindow(username="tester")

    tmpdir = tempfile.mkdtemp()
    img_path = os.path.join(tmpdir, "test_road.jpg")
    img = np.full((480, 640, 3), 130, dtype=np.uint8)
    cv2.rectangle(img, (200, 200), (400, 380), (35, 35, 35), -1)
    cv2.imwrite(img_path, img)

    win.detection_thread = None
    conf = win.confidence_spinbox.value()
    iou = win.iou_spinbox.value()
    win._start_thread(img_path, conf, iou)

    for _ in range(150):
        if not win.detection_thread.isRunning():
            break
        app.processEvents()
        time.sleep(0.1)
    app.processEvents()

    check("检测线程已结束", not win.detection_thread.isRunning())
    check("原始画面已渲染",
          win.original_image_label.pixmap() is not None)
    check("检测画面已渲染",
          win.result_image_label.pixmap() is not None)
    check("current_image 已保存", win.current_image is not None)
    check("current_result 已保存", win.current_result is not None)
    check("检测结果已记录", win.last_detection_result is not None)
    check("结果表格行数与检测数一致",
          win.results_table.rowCount() == len(win.last_detection_result or []),
          "rows=%d" % win.results_table.rowCount())
    check("目标计数标签已更新", "目标数" in win.count_label.text(),
          win.count_label.text())
    check("状态栏已更新", "检测完成" in win.status_bar.currentMessage(),
          win.status_bar.currentMessage())

    win.save_result()
    saved = [f for f in os.listdir(os.path.join(BASE_DIR, "results"))
             if f.startswith("detect_")]
    check("检测结果图片保存到 results/", len(saved) > 0)

    shutil.rmtree(tmpdir, ignore_errors=True)
    win.close()


def test_video_detection(app):
    section("5. 视频检测全流程")

    import main as M
    win = M.MainWindow(username="tester")

    tmpdir = tempfile.mkdtemp()
    vid_path = os.path.join(tmpdir, "test_clip.mp4")
    make_test_video(vid_path, frames=10)

    win.detection_thread = None
    win.is_video_running = True
    cap = cv2.VideoCapture(vid_path)
    fw = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    fh = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    if fps <= 0 or fps != fps:
        fps = 25.0

    save_path = os.path.join(
        M.RESULT_DIR, "result_test_%s.mp4" % time.strftime("%H%M%S"))
    win.video_writer = cv2.VideoWriter(
        save_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (fw, fh))

    conf = win.confidence_spinbox.value()
    iou = win.iou_spinbox.value()
    win._start_thread(vid_path, conf, iou)

    for _ in range(200):
        if not win.detection_thread.isRunning():
            break
        app.processEvents()
        time.sleep(0.05)
    app.processEvents()

    check("视频检测线程已结束", not win.detection_thread.isRunning())
    check("视频检测画面已渲染",
          win.result_image_label.pixmap() is not None)
    size = os.path.getsize(save_path) if os.path.exists(save_path) else 0
    check("结果视频已写入", size > 0,
          "%s size=%d" % (save_path, size))

    shutil.rmtree(tmpdir, ignore_errors=True)
    win.close()


def test_thread_stop(app):
    section("6. 检测线程停止 / 按钮状态管理")

    import main as M
    win = M.MainWindow(username="tester")

    tmpdir = tempfile.mkdtemp()
    vid_path = os.path.join(tmpdir, "long.mp4")
    make_test_video(vid_path, frames=200)

    win.detection_thread = None
    win._start_thread(vid_path, 0.25, 0.7)
    check("检测中：启动按钮禁用", not win.image_btn.isEnabled())
    check("检测中：停止按钮可用", win.stop_btn.isEnabled())
    check("is_running 标记为 True", win.is_running)

    app.processEvents()
    time.sleep(0.5)
    win.stop_detection()
    app.processEvents()

    check("停止后线程已退出", not win.detection_thread.isRunning())
    check("停止后启动按钮恢复", win.image_btn.isEnabled())
    check("停止后停止按钮禁用", not win.stop_btn.isEnabled())
    check("停止后 is_running=False", not win.is_running)

    shutil.rmtree(tmpdir, ignore_errors=True)
    win.close()


def test_table_and_display(app):
    section("7. 结果表格与双画面显示函数")

    import main as M
    win = M.MainWindow(username="tester")

    win.results_table.setRowCount(0)
    win.add_detection_result("pothole", 0.87, 123.4, 56.7)
    check("add_detection_result 追加 1 行", win.results_table.rowCount() == 1)
    check("类别列内容正确",
          win.results_table.item(0, 1).text() == "pothole")
    check("置信度列格式正确",
          win.results_table.item(0, 2).text() == "0.87",
          win.results_table.item(0, 2).text())
    check("坐标列格式正确",
          win.results_table.item(0, 3).text() == "(123.4, 56.7)",
          win.results_table.item(0, 3).text())

    img = np.zeros((100, 200, 3), dtype=np.uint8)
    img[:, :, 2] = 255
    win.display_image(win.result_image_label, img)
    check("display_image 设置了 pixmap",
          win.result_image_label.pixmap() is not None)

    # 颜色通道校验：输入 RGB(255,0,0) -> 显示应为红色，保存应为 BGR[2]=255
    red = np.zeros((40, 40, 3), dtype=np.uint8)
    red[:, :, 0] = 255
    win.display_image(win.result_image_label, red)
    px = win.result_image_label.pixmap().toImage().pixelColor(20, 20)
    check("RGB 通道顺序正确（显示为红色）",
          px.red() == 255 and px.green() == 0 and px.blue() == 0,
          "got R=%d G=%d B=%d" % (px.red(), px.green(), px.blue()))

    win.current_result = red
    win.save_result()
    saved_files = [f for f in os.listdir(os.path.join(BASE_DIR, "results"))
                   if f.startswith("detect_")]
    if saved_files:
        newest = max(saved_files,
                     key=lambda f: os.path.getmtime(
                         os.path.join(BASE_DIR, "results", f)))
        bgr = cv2.imread(os.path.join(BASE_DIR, "results", newest))
        check("保存的 JPG 颜色通道正确（BGR[2]=255）",
              bgr is not None and int(bgr[20, 20, 2]) > 200,
              "got %s" % (bgr[20, 20].tolist() if bgr is not None else None))

    win.clear_results()
    check("clear_results 清空表格", win.results_table.rowCount() == 0)
    check("clear_results 重置计数", "目标数: 0" in win.count_label.text())

    win.close()


def test_status_bar(app):
    section("8. 状态栏动态时间戳")

    import main as M
    win = M.MainWindow(username="tester")

    win.update_status("测试状态")
    msg = win.status_bar.currentMessage()
    check("状态栏包含状态文本", "测试状态" in msg, msg)
    check("状态栏包含最后更新时间", "最后更新" in msg, msg)

    win.close()


# =====================================================================
def main():
    print("=" * 64)
    print("YOLOv12 道路坑洼识别检测系统 —— 自动化测试")
    print("=" * 64)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 替换模态弹窗，避免离屏测试阻塞
    DIALOG_CALLS = patch_modal_dialogs()

    tests = [
        test_login_register,
        test_ui_build,
        test_param_linkage,
        test_image_detection,
        test_video_detection,
        test_thread_stop,
        test_table_and_display,
        test_status_bar,
    ]

    for t in tests:
        try:
            t(app)
        except Exception as e:  # noqa: BLE001
            import traceback
            FAIL.append((t.__name__, str(e)))
            print("  [ERROR] %s: %s" % (t.__name__, e))
            traceback.print_exc()

    # 确保没有残留的检测线程，避免解释器退出时崩溃
    import main as M
    try:
        for w in app.topLevelWidgets():
            if isinstance(w, M.MainWindow):
                w.stop_detection()
    except Exception:
        pass

    section("测试结果汇总")
    print("通过: %d" % len(PASS))
    print("失败: %d" % len(FAIL))
    if FAIL:
        print("\n失败详情:")
        for name, detail in FAIL:
            print("  - %s: %s" % (name, detail))
        return 1
    print("\n所有测试通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
