# -*- coding: utf-8 -*-
"""
main.py
======================================================================
基于深度学习 YOLOv12 的道路坑洼识别检测系统 —— 主程序

核心功能：
  * 用户登录 / 注册（LoginWindow.py）
  * 三种检测模式：图片检测 / 视频检测 / 摄像头实时检测
  * 双画面对比：原始画面 vs 检测结果画面
  * 结果表格：类别 / 置信度 / 坐标(x, y)
  * 参数实时调节：置信度阈值、IoU 阈值（滑块 ↔ 数值框双向联动）
  * 多线程检测架构（QThread），保证界面不卡顿
  * 检测结果保存（图片 / 视频）到 results 目录
  * 无边框窗口设计，可拖动 / 缩放
======================================================================
"""

import os
import sys
import time
import shutil
import cv2
import numpy as np

from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPoint
from PyQt5.QtGui import QImage, QPixmap, QCursor
from PyQt5.QtWidgets import (
    QApplication, QMessageBox, QFileDialog, QLabel, QTableWidgetItem,
    QDialog, QMainWindow,
)

from ultralytics import YOLO

from UiMain import UiMainWindow, create_button, COLORS
from LoginWindow import LoginWindow
from app_paths import (BASE_DIR, RESULT_DIR, user_weights_dir,
                       bundled_weights_dir)

# BASE_DIR / RESULT_DIR 来自 app_paths：
#   源码运行 -> 项目根目录 / results
#   exe 运行 -> exe 所在目录 / data / results（可写，不会被清理）

# 可选模型（对应 ultralytics 的 yolo12 系列权重）
MODEL_CHOICES = [
    ("yolo12n", "Nano —— 轻量化模型，速度最快，适合嵌入式设备与移动端部署"),
    ("yolo12s", "Small —— 小模型，速度与精度平衡，适合实时任务"),
    ("yolo12m", "Medium —— 中等模型，兼顾速度与精度"),
    ("yolo12b", "Base —— 基础版本，适合大部分常规应用场景"),
    ("yolo12l", "Large —— 大模型，适合对精度要求较高的场景"),
    ("yolo12x", "XLarge —— 超大模型，精度最高但推理开销最大"),
]

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff")
VIDEO_EXTS = (".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".m4v")


# =====================================================================
# 检测线程
# =====================================================================
class DetectionThread(QThread):
    """独立检测线程，避免阻塞 UI。

    信号：
        frame_received(np.ndarray, np.ndarray, list)
            原始帧(RGB) / 检测帧(RGB) / 检测结果列表
        finished_signal()
            线程任务完成
    """

    frame_received = pyqtSignal(np.ndarray, np.ndarray, list)
    finished_signal = pyqtSignal()

    def __init__(self, model, source, conf, iou, parent=None):
        super().__init__(parent)
        self.model = model
        self.source = source
        self.conf = conf
        self.iou = iou
        self.running = True
        self.video_writer = None      # 由主窗口注入，用于保存结果视频
        self.fps = 0.0
        self.frame_count = 0
        self._last_time = time.time()

    # -----------------------------------------------------------------
    def run(self):
        try:
            if isinstance(self.source, int) or \
                    (isinstance(self.source, str) and
                     self.source.lower().endswith(VIDEO_EXTS)):
                self._run_stream()
            else:
                self._run_image()
        except Exception as e:  # noqa: BLE001
            print(f"Detection error: {e}")
            self.error_message = str(e)
        finally:
            self.finished_signal.emit()

    # -----------------------------------------------------------------
    def _detect(self, frame):
        """执行一次推理，返回 (标注帧, 检测结果列表)。"""
        results = self.model(frame, conf=self.conf, iou=self.iou)
        annotated_frame = results[0].plot()

        detections = []
        for result in results:
            if result.boxes is None:
                continue
            for box in result.boxes:
                class_id = int(box.cls)
                class_name = self.model.names[class_id]
                confidence = float(box.conf)
                x, y, w, h = box.xywh[0].tolist()
                detections.append((class_name, confidence, x, y, w, h))
        return annotated_frame, detections

    # -----------------------------------------------------------------
    def _run_stream(self):
        """视频文件 / 摄像头流检测。"""
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            raise RuntimeError(f"无法打开视频源: {self.source}")

        # 若由主窗口创建了 VideoWriter，则写入结果视频
        writer = self.video_writer
        frame_interval = 1.0 / 30.0

        while self.running and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            original_frame = frame.copy()
            annotated_frame, detections = self._detect(frame)

            if writer is not None:
                try:
                    writer.write(annotated_frame)
                except Exception:  # noqa: BLE001
                    pass

            self.frame_received.emit(
                cv2.cvtColor(original_frame, cv2.COLOR_BGR2RGB),
                cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB),
                detections,
            )

            # 帧率统计
            self.frame_count += 1
            now = time.time()
            if now - self._last_time >= 1.0:
                self.fps = self.frame_count / (now - self._last_time)
                self.frame_count = 0
                self._last_time = now

            # 控制帧率（约 30fps）
            elapsed = time.time() - now
            if elapsed < frame_interval:
                time.sleep(frame_interval - elapsed)

        cap.release()

    # -----------------------------------------------------------------
    def _run_image(self):
        """单张图片检测。"""
        frame = cv2.imread(self.source)
        if frame is None:
            raise RuntimeError(f"无法读取图片: {self.source}")

        original_frame = frame.copy()
        annotated_frame, detections = self._detect(frame)

        self.frame_received.emit(
            cv2.cvtColor(original_frame, cv2.COLOR_BGR2RGB),
            cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB),
            detections,
        )

    # -----------------------------------------------------------------
    def stop(self):
        """请求线程停止。"""
        self.running = False


# =====================================================================
# 主窗口
# =====================================================================
class MainWindow(QMainWindow, UiMainWindow):
    """主窗口：承接 UiMain 的界面，并实现全部业务逻辑。"""

    def __init__(self, username="guest"):
        QMainWindow.__init__(self)
        UiMainWindow.__init__(self)

        self.username = username

        # ---- 模型与运行状态 ----
        self.model = None
        self.model_name = None
        self.detection_thread = None
        self.current_image = None          # 原始图 RGB
        self.current_result = None         # 检测图 RGB
        self.last_detection_result = None  # 最近一次检测结果（供保存）
        self.video_writer = None
        self.is_camera_running = False
        self.is_video_running = False
        self.is_running = False

        self._build_window()
        self._apply_styles()
        self._connect_signals()
        self._load_model()

    # -----------------------------------------------------------------
    # 窗口构建（无边框 + 可拖动）
    # -----------------------------------------------------------------
    def _build_window(self):
        self.setupUi(self)

        # 自定义标题栏的无边框窗口
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)

        # 应用全局样式表
        self.setStyleSheet(self.build_stylesheet())

        # 记录标题栏位置以便拖动
        self._drag_offset = None

    def _apply_styles(self):
        """套用按钮层级配色（在 setupUi 之后调用）。"""
        self.image_btn.setStyleSheet(
            create_button("🖼  图片检测", COLORS["accent"], variant="primary"))
        self.video_btn.setStyleSheet(
            create_button("🎬  视频检测", COLORS["accent"], variant="secondary"))
        self.camera_btn.setStyleSheet(
            create_button("📷  摄像头检测", COLORS["accent"], variant="secondary"))
        self.stop_btn.setStyleSheet(
            create_button("⏹  停止检测", COLORS["danger"], variant="danger"))
        self.save_btn.setStyleSheet(
            create_button("💾  保存结果", COLORS["success"], variant="success"))
        self.clear_btn.setStyleSheet(
            create_button("清空列表", COLORS["text_dim"], variant="ghost"))

    # -----------------------------------------------------------------
    # 信号连接
    # -----------------------------------------------------------------
    def _connect_signals(self):
        # 按钮
        self.image_btn.clicked.connect(self.detect_image)
        self.video_btn.clicked.connect(self.detect_video)
        self.camera_btn.clicked.connect(self.detect_camera)
        self.stop_btn.clicked.connect(self.stop_detection)
        self.save_btn.clicked.connect(self.save_result)
        self.clear_btn.clicked.connect(self.clear_results)

        # 参数联动
        self.confidence_slider.valueChanged.connect(self.update_confidence)
        self.iou_slider.valueChanged.connect(self.update_iou)
        self.confidence_spinbox.valueChanged.connect(self.update_confidence_spin)
        self.iou_spinbox.valueChanged.connect(self.update_iou_spin)

        # 模型下拉
        self.model_combo.currentTextChanged.connect(self.on_model_changed)

        # 窗口控制（修复原 close_btn 误连 closeEvent 的问题）
        self.min_btn.clicked.connect(self.showMinimized)
        self.max_btn.clicked.connect(self.toggle_maximize)
        self.close_btn.clicked.connect(self.close)

        # 整条标题栏支持拖动与双击最大化
        self.titlebar.mousePressEvent = self.mouse_press_event
        self.titlebar.mouseMoveEvent = self.mouse_move_event
        self.titlebar.mouseDoubleClickEvent = lambda e: self.toggle_maximize()

        self.user_label.setText("👤 %s" % self.username)
        self.fps_label.setVisible(False)

    # -----------------------------------------------------------------
    # 参数联动
    # -----------------------------------------------------------------
    def update_confidence(self, value):
        """滑块 → 数值框。"""
        confidence = value / 100.0
        self.confidence_spinbox.setValue(confidence)
        self.confidence_label.setText("置信度阈值: %.2f" % confidence)

    def update_iou(self, value):
        """滑块 → 数值框。"""
        iou = value / 100.0
        self.iou_spinbox.setValue(iou)
        self.iou_label.setText("IoU 阈值: %.2f" % iou)

    def update_confidence_spin(self, value):
        """数值框 → 滑块。"""
        self.confidence_slider.setValue(int(value * 100))
        self.confidence_label.setText("置信度阈值: %.2f" % value)

    def update_iou_spin(self, value):
        """数值框 → 滑块。"""
        self.iou_slider.setValue(int(value * 100))
        self.iou_label.setText("IoU 阈值: %.2f" % value)

    # -----------------------------------------------------------------
    # 模型
    # -----------------------------------------------------------------
    def _load_model(self, model_name=None):
        """加载 YOLOv12 权重。

        查找顺序（打包后同样适用）：
          1. exe 同级 data/weights/<name>.pt  —— 用户自放的权重（优先级最高）
          2. 随 exe 内置 weights/<name>.pt    —— 打包时打进去的
          3. ultralytics 自动下载
        """
        name = model_name or self.model_combo.currentText()
        try:
            candidates = [
                os.path.join(user_weights_dir(), f"{name}.pt"),
                os.path.join(bundled_weights_dir(), f"{name}.pt"),
                os.path.join(BASE_DIR, "weights", f"{name}.pt"),
                f"{name}.pt",
            ]
            path = next((p for p in candidates if os.path.exists(p)),
                        f"{name}.pt")

            self.model = YOLO(path)
            self.model_name = name
            self.update_status("模型 %s 加载成功" % name)
            self.model_desc.setText(
                dict(MODEL_CHOICES).get(name, ""))
        except Exception as e:  # noqa: BLE001
            self.model = None
            QMessageBox.critical(self, "错误", f"模型加载失败: {e}")
            self.update_status("模型加载失败")
            self._set_buttons_enabled(False)

    def on_model_changed(self, name):
        if self.is_running:
            QMessageBox.information(self, "提示", "请先停止当前检测任务再切换模型")
            return
        self._load_model(name)

    # -----------------------------------------------------------------
    # 检测：图片
    # -----------------------------------------------------------------
    def detect_image(self):
        if self._check_busy():
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "",
            "图片文件 (*.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff)")
        if not file_path:
            return

        self.clear_results()
        self.current_image = cv2.imread(file_path)
        if self.current_image is None:
            QMessageBox.critical(self, "错误", "无法读取所选图片！")
            return
        self.current_image = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2RGB)
        self.display_image(self.original_image_label, self.current_image)

        conf = self.confidence_spinbox.value()
        iou = self.iou_spinbox.value()
        self._start_thread(file_path, conf, iou)
        self.update_status("正在检测图片: %s" % os.path.basename(file_path))

    # -----------------------------------------------------------------
    # 检测：视频
    # -----------------------------------------------------------------
    def detect_video(self):
        if self._check_busy():
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择视频", "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv *.m4v)")
        if not file_path:
            return

        self.clear_results()
        self.is_video_running = True

        # 初始化视频写入器，保存检测结果视频
        cap = cv2.VideoCapture(file_path)
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        cap.release()

        if fps <= 0 or fps != fps:      # NaN 或非法值
            fps = 25.0
        if frame_width <= 0 or frame_height <= 0:
            frame_width, frame_height = 1280, 720

        timestamp = time.strftime("%Y%m%d_%H%M%S")
        save_path = os.path.join(RESULT_DIR, f"result_{timestamp}.mp4")
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        self.video_writer = cv2.VideoWriter(
            save_path, fourcc, fps, (frame_width, frame_height))

        conf = self.confidence_spinbox.value()
        iou = self.iou_spinbox.value()
        self._start_thread(file_path, conf, iou)
        self.update_status("正在检测视频: %s（结果保存至 %s）"
                           % (os.path.basename(file_path),
                              os.path.relpath(save_path, BASE_DIR)))

    # -----------------------------------------------------------------
    # 检测：摄像头
    # -----------------------------------------------------------------
    def detect_camera(self):
        if self._check_busy():
            return
        self.clear_results()
        self.is_camera_running = True

        conf = self.confidence_spinbox.value()
        iou = self.iou_spinbox.value()
        self._start_thread(0, conf, iou)   # 默认摄像头 0
        self.update_status("正在从摄像头检测...")

    # -----------------------------------------------------------------
    # 线程管理
    # -----------------------------------------------------------------
    def _check_busy(self):
        if self.detection_thread and self.detection_thread.isRunning():
            QMessageBox.warning(self, "警告", "请先停止当前检测任务")
            return True
        return False

    def _start_thread(self, source, conf, iou):
        self.detection_thread = DetectionThread(self.model, source, conf, iou)
        self.detection_thread.video_writer = self.video_writer
        self.detection_thread.frame_received.connect(self.on_frame_received)
        self.detection_thread.finished_signal.connect(self.on_detection_finished)
        self.detection_thread.start()
        self.is_running = True
        self._set_buttons_enabled(True)

    def stop_detection(self):
        """停止当前检测任务。"""
        if self.detection_thread and self.detection_thread.isRunning():
            self.detection_thread.stop()
            self.detection_thread.wait(3000)
            self.update_status("检测已停止")
        self.is_running = False
        self.is_camera_running = False
        self.is_video_running = False
        self._set_buttons_enabled(False)
        self._release_writer()

    def _release_writer(self):
        if self.video_writer is not None:
            try:
                self.video_writer.release()
            except Exception:  # noqa: BLE001
                pass
            self.video_writer = None

    def _set_buttons_enabled(self, running):
        """切换按钮可用状态。

        running=True  表示检测进行中：禁用「启动类」按钮，启用「停止」按钮。
        running=False 表示空闲：启用「启动类」按钮，禁用「停止」按钮。
        """
        self.image_btn.setEnabled(not running)
        self.video_btn.setEnabled(not running)
        self.camera_btn.setEnabled(not running)
        self.model_combo.setEnabled(not running)
        self.stop_btn.setEnabled(running)
        self.save_btn.setEnabled(not running)

    # -----------------------------------------------------------------
    # 线程回调
    # -----------------------------------------------------------------
    def on_frame_received(self, original_frame, result_frame, detections):
        """收到检测帧 → 更新双画面 + 表格。"""
        self.current_image = original_frame
        self.current_result = result_frame
        self.last_detection_result = detections

        self.display_image(self.original_image_label, original_frame)
        self.display_image(self.result_image_label, result_frame)

        self._fill_table(detections)

        # 摄像头/视频显示帧率
        if self.detection_thread and self.is_running:
            fps = getattr(self.detection_thread, "fps", 0)
            if fps > 0:
                self.fps_label.setText("FPS: %.1f" % fps)
            else:
                self.fps_label.setText("目标数: %d" % len(detections))

    def _fill_table(self, detections):
        """填充检测结果表格（类别 / 置信度 / 坐标）。"""
        self.results_table.setRowCount(0)
        for idx, det in enumerate(detections):
            class_name, confidence, x, y = det[0], det[1], det[2], det[3]
            row = self.results_table.rowCount()
            self.results_table.insertRow(row)
            items = [
                str(idx + 1),
                str(class_name),
                "%.2f" % confidence,
                "(%.1f, %.1f)" % (x, y),
            ]
            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                if col in (0, 2):
                    item.setTextAlignment(Qt.AlignCenter)
                else:
                    item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.results_table.setItem(row, col, item)
        self.count_label.setText("目标数: %d" % len(detections))
        if detections:
            self.result_info.setText(
                "检测到 %d 个目标，类别：%s"
                % (len(detections),
                   ", ".join(sorted({d[0] for d in detections}))))
        else:
            self.result_info.setText("本次检测未发现目标")

    def on_detection_finished(self):
        """检测线程结束。"""
        self.is_running = False
        self.is_camera_running = False
        self.is_video_running = False
        self._set_buttons_enabled(False)
        self._release_writer()
        self.update_status("检测完成")
        self.fps_label.setText("")

    # -----------------------------------------------------------------
    # 显示
    # -----------------------------------------------------------------
    def display_image(self, label, image):
        """将 numpy 图像显示到 QLabel（自适应缩放）。

        输入为 RGB（与检测线程 emit 的格式一致），内部转为 QImage 后
        按比例缩放并居中显示。
        """
        if image is None or getattr(label, "pixmap", None) is None:
            return
        if image.size == 0:
            return

        h, w = image.shape[:2]
        if image.ndim == 3 and image.shape[2] == 3:
            # 输入已是 RGB，直接按 RGB888 解释缓冲区
            bytes_per_line = image.strides[0]
            q_img = QImage(image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        elif image.ndim == 3 and image.shape[2] == 4:
            bytes_per_line = image.strides[0]
            q_img = QImage(image.data, w, h, bytes_per_line, QImage.Format_ARGB32)
        else:
            q_img = QImage(image.data, w, h, image.strides[0],
                           QImage.Format_Grayscale8)

        # copy() 让 QImage 拥有自己的数据，避免 numpy 缓冲区被回收后花屏
        pixmap = QPixmap.fromImage(q_img.copy())
        label.setPixmap(pixmap.scaled(label.size(), Qt.KeepAspectRatio,
                                      Qt.SmoothTransformation))

    # -----------------------------------------------------------------
    # 结果表格
    # -----------------------------------------------------------------
    def add_detection_result(self, class_name, confidence, x, y):
        """追加一行检测结果。"""
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)
        items = [
            str(row + 1),
            str(class_name),
            "%.2f" % confidence,
            "(%.1f, %.1f)" % (x, y),
        ]
        for col, text in enumerate(items):
            item = QTableWidgetItem(text)
            if col in (0, 2):
                item.setTextAlignment(Qt.AlignCenter)
            else:
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            self.results_table.setItem(row, col, item)

    def clear_results(self):
        """清空表格与画面。"""
        self.results_table.setRowCount(0)
        self.count_label.setText("目标数: 0")
        self.result_info.setText("本次检测未发现目标")
        self.last_detection_result = None
        self.current_image = None
        self.current_result = None
        for label in (self.original_image_label, self.result_image_label):
            label.clear()
            label.setText("等待检测画面...")

    # -----------------------------------------------------------------
    # 保存结果
    # -----------------------------------------------------------------
    def save_result(self):
        """保存当前检测结果图像到 results 目录。"""
        if self.current_result is None:
            QMessageBox.warning(self, "警告", "当前没有可保存的检测结果！")
            return
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        save_path = os.path.join(RESULT_DIR, f"detect_{timestamp}.jpg")
        try:
            bgr = cv2.cvtColor(self.current_result, cv2.COLOR_RGB2BGR)
            cv2.imwrite(save_path, bgr)
        except Exception as e:  # noqa: BLE001
            QMessageBox.critical(self, "错误", f"保存失败: {e}")
            return
        self.update_status("结果已保存: %s" % os.path.relpath(save_path, BASE_DIR))
        QMessageBox.information(self, "成功",
                                f"检测结果已保存至:\n{save_path}")

    # -----------------------------------------------------------------
    # 状态栏
    # -----------------------------------------------------------------
    def update_status(self, message):
        """更新状态栏（带实时时间戳）。"""
        self.status_bar.showMessage(
            "状态: %s | 最后更新: %s"
            % (message, time.strftime("%Y-%m-%d %H:%M:%S")))

    # -----------------------------------------------------------------
    # 窗口行为
    # -----------------------------------------------------------------
    def mouse_press_event(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_offset = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouse_move_event(self, event):
        if self._drag_offset is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_offset)
            event.accept()

    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
            self.max_btn.setText("☐")
        else:
            self.showMaximized()
            self.max_btn.setText("❐")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # 画面随窗口自适应
        for label in (self.original_image_label, self.result_image_label):
            if label.pixmap() is not None:
                self.display_image(label, self.current_image
                                   if label is self.original_image_label
                                   else self.current_result)

    def closeEvent(self, event):
        """关闭窗口时停止检测线程并释放资源。"""
        try:
            self.stop_detection()
        except Exception:  # noqa: BLE001
            pass
        super().closeEvent(event)


# =====================================================================
# 程序入口
# =====================================================================
def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 登录 / 注册
    login = LoginWindow()
    if login.exec_() != QDialog.Accepted:
        print("已取消登录，程序退出。")
        sys.exit(0)

    window = MainWindow(username=login.logged_in_user or "guest")
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
