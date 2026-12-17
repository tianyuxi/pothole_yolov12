# -*- coding: utf-8 -*-
"""
UiMain.py
======================================================================
基于深度学习 YOLOv12 的道路坑洼识别检测系统 —— 主界面 UI 定义文件

按 Qt Designer 生成的 `UiMain` 类结构编写，
只负责「界面构建 + 样式」，不包含任何业务逻辑。
业务逻辑全部位于 main.py 的 `MainWindow` 类中。

界面布局（对照原版设计）：
    ┌───────────────────────────────────────────────────────┐
    │  ◈ 标题栏                                            │
    ├───────────────────────────────────────────────────────┤
    │  [模型下拉]  [置信度滑块][数值]  [IoU滑块][数值]      │  ← 顶部工具条
    ├───────────────────────────┬───────────────────────────┤
    │                           │                           │
    │      原始画面 ORIGINAL     │    检测结果 DETECTION      │  ← 双画面
    │                           │                           │
    ├───────────────────────────┴───────────────────────────┤
    │  [图片][视频][摄像头][停止][保存]                      │  ← 操作按钮行
    ├───────────────────────────────────────────────────────┤
    │  检测结果明细表格                                        │  ← 结果表格
    └───────────────────────────────────────────────────────┘
    │  状态栏                                               │
======================================================================
"""

from PyQt5.QtCore import Qt, QSize
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QSlider, QDoubleSpinBox, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QHBoxLayout,
    QVBoxLayout, QGridLayout, QSizePolicy, QStatusBar,
)

# ---------------------------------------------------------------------
# 全局配色
# ---------------------------------------------------------------------
COLORS = {
    "bg": "#000018",           # 主背景（深海军蓝）
    "panel": "#000030",        # 面板背景
    "panel_light": "#0a0a3a",  # 次级面板
    "border": "#00c0f0",       # 主边框 / 强调色（青）
    "border_soft": "#0078a8",  # 次要边框
    "text": "#c8d8e8",         # 正文
    "text_dim": "#7890a8",     # 次要文字
    "accent": "#00c0f0",       # 青色
    "accent2": "#7b61ff",      # 紫色
    "success": "#30d890",      # 绿色
    "warning": "#d29922",      # 黄色
    "danger": "#f85149",       # 红色
}


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lighten_color(color, amount=10):
    """将十六进制颜色按百分比提亮，用于 hover 效果。"""
    r, g, b = _hex_to_rgb(color)
    r = min(255, int(r + (255 - r) * amount / 100))
    g = min(255, int(g + (255 - g) * amount / 100))
    b = min(255, int(b + (255 - b) * amount / 100))
    return "#%02x%02x%02x" % (r, g, b)


def create_button(text, color=COLORS["border"]):
    """生成科幻风按钮样式表（带发光边框 + hover 辉光）。"""
    hover = lighten_color(color, 20)
    return """
    QPushButton {{
        border: 1px solid {color};
        color: {color};
        border-radius: 6px;
        background-color: transparent;
        padding: 8px 18px;
        font-size: 14px;
        font-weight: bold;
        letter-spacing: 1px;
    }}
    QPushButton:hover {{
        background-color: {hover};
        color: #ffffff;
        border: 1px solid {color};
    }}
    QPushButton:pressed {{
        background-color: {color};
        color: #0d1117;
    }}
    QPushButton:disabled {{
        border: 1px solid #30363d;
        color: #484f58;
        background-color: transparent;
    }}
    """.format(color=color, hover=hover)


class UiMainWindow(object):
    """主窗口界面构建类（等价于 Qt Designer 导出的 UiMain）。"""

    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1280, 860)
        MainWindow.setMinimumSize(QSize(1060, 720))

        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        MainWindow.setCentralWidget(self.centralwidget)

        # ---------------- 根布局 ----------------
        root = QVBoxLayout(self.centralwidget)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_titlebar(MainWindow))

        body = QVBoxLayout()
        body.setContentsMargins(10, 8, 10, 6)
        body.setSpacing(8)
        root.addLayout(body, 1)

        body.addWidget(self._build_toolbar())
        body.addWidget(self._build_views(), 1)
        body.addWidget(self._build_actions())
        body.addWidget(self._build_table(), 1)

        # ---------------- 状态栏 ----------------
        self.status_bar = QStatusBar(MainWindow)
        self.status_bar.setObjectName("status_bar")
        self.status_bar.setSizeGripEnabled(False)
        MainWindow.setStatusBar(self.status_bar)

        self.retranslateUi(MainWindow)

    # -----------------------------------------------------------------
    # 标题栏
    # -----------------------------------------------------------------
    def _build_titlebar(self, MainWindow):
        frame = QFrame(MainWindow)
        frame.setObjectName("titlebar")
        frame.setFixedHeight(46)

        lay = QHBoxLayout(frame)
        lay.setContentsMargins(14, 5, 8, 5)
        lay.setSpacing(10)

        logo = QLabel("◈", frame)
        logo.setObjectName("logo")
        lay.addWidget(logo)

        title = QLabel("YOLOv12 道路坑洼识别检测系统", frame)
        title.setObjectName("title")
        lay.addWidget(title)

        sub = QLabel("POTHOLE DETECTION SYSTEM", frame)
        sub.setObjectName("subtitle")
        lay.addWidget(sub)

        lay.addStretch(1)

        self.fps_label = QLabel("", frame)
        self.fps_label.setObjectName("fps_label")
        lay.addWidget(self.fps_label)

        self.user_label = QLabel("", frame)
        self.user_label.setObjectName("user_label")
        lay.addWidget(self.user_label)

        self.min_btn = QPushButton("─", frame)
        self.max_btn = QPushButton("☐", frame)
        self.close_btn = QPushButton("✕", frame)
        for b in (self.min_btn, self.max_btn, self.close_btn):
            b.setObjectName("window_btn")
            b.setFixedSize(34, 28)
            lay.addWidget(b)

        self.close_btn.setObjectName("close_btn")
        return frame

    # -----------------------------------------------------------------
    # 顶部工具条：模型 + 置信度 + IoU
    # -----------------------------------------------------------------
    def _build_toolbar(self):
        panel = QFrame()
        panel.setObjectName("panel")
        lay = QHBoxLayout(panel)
        lay.setContentsMargins(14, 10, 14, 12)
        lay.setSpacing(14)

        # ---- 模型 ----
        lay.addWidget(self._field_label("模型"))
        self.model_combo = QComboBox()
        self.model_combo.setObjectName("combo")
        self.model_combo.setMinimumWidth(140)
        for name in ("yolo12n", "yolo12s", "yolo12m",
                     "yolo12b", "yolo12l", "yolo12x"):
            self.model_combo.addItem(name)
        lay.addWidget(self.model_combo)

        self.model_desc = QLabel("轻量化模型，速度快")
        self.model_desc.setObjectName("hint")
        self.model_desc.setMinimumWidth(150)
        lay.addWidget(self.model_desc)

        # 分隔线
        sep = QFrame()
        sep.setObjectName("vline")
        sep.setFixedWidth(1)
        lay.addWidget(sep)

        # ---- 置信度 ----
        self.confidence_label = self._field_label("置信度")
        lay.addWidget(self.confidence_label)

        self.confidence_slider = QSlider(Qt.Horizontal)
        self.confidence_slider.setObjectName("slider")
        self.confidence_slider.setRange(1, 100)
        self.confidence_slider.setValue(25)
        self.confidence_slider.setSingleStep(1)
        self.confidence_slider.setMinimumWidth(180)
        lay.addWidget(self.confidence_slider)

        self.confidence_spinbox = QDoubleSpinBox()
        self.confidence_spinbox.setObjectName("spinbox")
        self.confidence_spinbox.setRange(0.01, 1.00)
        self.confidence_spinbox.setSingleStep(0.01)
        self.confidence_spinbox.setDecimals(2)
        self.confidence_spinbox.setValue(0.25)
        self.confidence_spinbox.setFixedWidth(72)
        lay.addWidget(self.confidence_spinbox)

        # ---- IoU ----
        self.iou_label = self._field_label("IoU")
        lay.addWidget(self.iou_label)

        self.iou_slider = QSlider(Qt.Horizontal)
        self.iou_slider.setObjectName("slider")
        self.iou_slider.setRange(1, 100)
        self.iou_slider.setValue(70)
        self.iou_slider.setSingleStep(1)
        self.iou_slider.setMinimumWidth(180)
        lay.addWidget(self.iou_slider)

        self.iou_spinbox = QDoubleSpinBox()
        self.iou_spinbox.setObjectName("spinbox")
        self.iou_spinbox.setRange(0.01, 1.00)
        self.iou_spinbox.setSingleStep(0.01)
        self.iou_spinbox.setDecimals(2)
        self.iou_spinbox.setValue(0.70)
        self.iou_spinbox.setFixedWidth(72)
        lay.addWidget(self.iou_spinbox)

        lay.addStretch(1)
        return panel

    @staticmethod
    def _field_label(text):
        lb = QLabel(text)
        lb.setObjectName("field_label")
        return lb

    # -----------------------------------------------------------------
    # 双画面显示区
    # -----------------------------------------------------------------
    def _build_views(self):
        container = QWidget()
        container.setObjectName("views_container")
        grid = QGridLayout(container)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(10)

        # --- 原始画面 ---
        left_box = QFrame()
        left_box.setObjectName("view_box")
        lv = QVBoxLayout(left_box)
        lv.setContentsMargins(12, 9, 12, 11)
        lv.setSpacing(7)

        cap = QLabel("原始画面  ORIGINAL")
        cap.setObjectName("view_caption")
        lv.addWidget(cap)

        self.original_image_label = QLabel("等待检测画面...")
        self.original_image_label.setObjectName("image_label")
        self.original_image_label.setAlignment(Qt.AlignCenter)
        self.original_image_label.setMinimumSize(QSize(380, 260))
        self.original_image_label.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding)
        lv.addWidget(self.original_image_label, 1)
        grid.addWidget(left_box, 0, 0)

        # --- 检测结果 ---
        right_box = QFrame()
        right_box.setObjectName("view_box")
        rv = QVBoxLayout(right_box)
        rv.setContentsMargins(12, 9, 12, 11)
        rv.setSpacing(7)

        cap2 = QLabel("检测结果  DETECTION")
        cap2.setObjectName("view_caption")
        rv.addWidget(cap2)

        self.result_image_label = QLabel("等待检测画面...")
        self.result_image_label.setObjectName("image_label")
        self.result_image_label.setAlignment(Qt.AlignCenter)
        self.result_image_label.setMinimumSize(QSize(380, 260))
        self.result_image_label.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding)
        rv.addWidget(self.result_image_label, 1)
        grid.addWidget(right_box, 0, 1)

        return container

    # -----------------------------------------------------------------
    # 操作按钮行
    # -----------------------------------------------------------------
    def _build_actions(self):
        panel = QFrame()
        panel.setObjectName("panel")
        lay = QHBoxLayout(panel)
        lay.setContentsMargins(14, 10, 14, 11)
        lay.setSpacing(10)

        self.image_btn = QPushButton("🖼  图片检测")
        self.video_btn = QPushButton("🎬  视频检测")
        self.camera_btn = QPushButton("📷  摄像头检测")
        self.stop_btn = QPushButton("⏹  停止检测")
        self.save_btn = QPushButton("💾  保存结果")

        self.image_btn.setObjectName("btn_purple")
        self.video_btn.setObjectName("btn_cyan")
        self.camera_btn.setObjectName("btn_purple2")
        self.stop_btn.setObjectName("btn_danger")
        self.save_btn.setObjectName("btn_success")

        for b in (self.image_btn, self.video_btn, self.camera_btn,
                  self.stop_btn, self.save_btn):
            b.setMinimumHeight(38)
            b.setMinimumWidth(120)
            b.setCursor(Qt.PointingHandCursor)
            lay.addWidget(b)

        lay.addStretch(1)

        self.result_info = QLabel("本次检测未发现目标")
        self.result_info.setObjectName("result_info")
        self.result_info.setAlignment(Qt.AlignVCenter)
        lay.addWidget(self.result_info)

        return panel

    # -----------------------------------------------------------------
    # 检测结果表格
    # -----------------------------------------------------------------
    def _build_table(self):
        panel = QFrame()
        panel.setObjectName("panel")
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(14, 10, 14, 12)
        lay.setSpacing(9)

        head = QHBoxLayout()
        title = QLabel("检测结果明细")
        title.setObjectName("panel_title")
        head.addWidget(title)

        self.count_label = QLabel("目标数: 0")
        self.count_label.setObjectName("fps_label")
        head.addWidget(self.count_label)

        self.clear_btn = QPushButton("清空")
        self.clear_btn.setObjectName("btn_small")
        self.clear_btn.setFixedSize(64, 25)
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        head.addWidget(self.clear_btn)
        head.addStretch(1)
        lay.addLayout(head)

        self.results_table = QTableWidget(0, 4)
        self.results_table.setObjectName("table")
        self.results_table.setHorizontalHeaderLabels(
            ["序号", "类别", "置信度", "坐标 (x, y)"])
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.results_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.results_table.setAlternatingRowColors(True)
        hh = self.results_table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.Stretch)
        lay.addWidget(self.results_table, 1)

        return panel

    # -----------------------------------------------------------------
    # 文本
    # -----------------------------------------------------------------
    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle("YOLOv12 道路坑洼识别检测系统")

    # -----------------------------------------------------------------
    # 样式表
    # -----------------------------------------------------------------
    @staticmethod
    def build_stylesheet():
        c = COLORS
        return f"""
        /* ---------- 基础 ---------- */
        QWidget {{
            background-color: {c['bg']};
            color: {c['text']};
            font-family: "Microsoft YaHei", "微软雅黑", "Segoe UI", sans-serif;
            font-size: 13px;
        }}
        QMainWindow {{ background-color: {c['bg']}; }}

        /* ---------- 标题栏 ---------- */
        #titlebar {{
            background-color: {c['panel']};
            border-bottom: 1px solid {c['border_soft']};
        }}
        #logo {{ color: {c['accent']}; font-size: 22px; }}
        #title {{
            color: #ffffff; font-size: 16px; font-weight: bold;
            letter-spacing: 1px;
        }}
        #subtitle {{
            color: {c['accent']}; font-size: 11px; letter-spacing: 2px;
            background-color: rgba(0, 212, 255, 0.08);
            border: 1px solid {c['border_soft']};
            border-radius: 3px; padding: 3px 8px;
        }}
        #user_label {{ color: {c['success']}; font-size: 12px; }}
        #window_btn {{
            background-color: transparent; border: 1px solid {c['border_soft']};
            color: {c['text_dim']}; border-radius: 4px; font-size: 14px;
        }}
        #window_btn:hover {{
            background-color: {c['border_soft']}; color: #ffffff;
        }}
        #close_btn {{
            background-color: transparent; border: 1px solid {c['danger']};
            color: {c['danger']}; border-radius: 4px; font-size: 14px;
        }}
        #close_btn:hover {{ background-color: {c['danger']}; color: #ffffff; }}

        /* ---------- 面板 ---------- */
        #panel {{
            background-color: {c['panel']};
            border: 1px solid {c['border_soft']};
            border-radius: 8px;
        }}
        #panel_title {{
            color: {c['accent']}; font-size: 14px; font-weight: bold;
            letter-spacing: 1px;
        }}
        #field_label {{
            color: {c['text_dim']}; font-size: 12px; letter-spacing: 1px;
        }}
        #hint {{ color: {c['text_dim']}; font-size: 11px; }}
        #vline {{ background-color: {c['border_soft']}; border: none; }}
        #result_info {{
            color: {c['text_dim']}; font-size: 12px;
            border: 1px dashed {c['border_soft']}; border-radius: 5px;
            padding: 6px 12px; background-color: {c['panel_light']};
        }}
        #fps_label {{
            color: {c['success']}; font-size: 12px;
            border: 1px solid {c['border_soft']}; border-radius: 3px;
            padding: 2px 8px;
        }}

        /* ---------- 下拉框 ---------- */
        #combo {{
            background-color: {c['panel_light']};
            border: 1px solid {c['border_soft']};
            border-radius: 5px; padding: 6px 10px; color: {c['text']};
        }}
        #combo:hover {{ border-color: {c['accent']}; }}
        #combo QAbstractItemView {{
            background-color: {c['panel']};
            border: 1px solid {c['border_soft']};
            selection-background-color: {c['border_soft']};
            color: {c['text']};
        }}

        /* ---------- 数字框 ---------- */
        #spinbox {{
            background-color: {c['panel_light']};
            border: 1px solid {c['border_soft']};
            border-radius: 5px; padding: 4px 6px; color: {c['accent']};
        }}
        #spinbox:focus {{ border-color: {c['accent']}; }}

        /* ---------- 滑块 ---------- */
        #slider::groove:horizontal {{
            height: 4px; background: {c['panel_light']};
            border: 1px solid {c['border_soft']}; border-radius: 2px;
        }}
        #slider::sub-page:horizontal {{
            background: {c['accent']}; border-radius: 2px;
        }}
        #slider::handle:horizontal {{
            background: {c['accent']}; width: 14px; height: 14px;
            margin: -6px 0; border-radius: 7px;
            border: 2px solid {c['panel']};
        }}
        #slider::handle:horizontal:hover {{
            background: #ffffff; box-shadow: 0 0 8px {c['accent']};
        }}

        /* ---------- 画面框 ---------- */
        #view_box {{
            background-color: {c['panel_light']};
            border: 1px solid {c['border_soft']}; border-radius: 6px;
        }}
        #view_caption {{
            color: {c['text_dim']}; font-size: 11px; letter-spacing: 1px;
        }}
        #image_label {{
            background-color: #000000;
            border: 1px solid #16165a; border-radius: 4px;
            color: {c['text_dim']}; font-size: 13px;
        }}

        /* ---------- 表格 ---------- */
        #table {{
            background-color: {c['panel_light']};
            border: 1px solid {c['border_soft']};
            gridline-color: #21262d;
            color: {c['text']};
        }}
        #table QTableWidgetItem {{
            padding: 4px; border-bottom: 1px solid #16165a;
        }}
        #table QTableWidgetItem:selected {{
            background-color: {c['border_soft']}; color: #ffffff;
        }}
        QHeaderView::section {{
            background-color: {c['panel']};
            color: {c['accent']}; padding: 7px;
            border: none; border-right: 1px solid #16165a;
            border-bottom: 1px solid {c['border_soft']};
            font-weight: bold;
        }}
        QTableCornerButton::section {{
            background-color: {c['panel']}; border: none;
        }}

        /* ---------- 状态栏 ---------- */
        #status_bar {{
            background-color: {c['panel']};
            color: {c['text_dim']};
            border-top: 1px solid {c['border_soft']};
        }}
        #status_bar::item {{ border: none; }}

        /* ---------- 滚动条 ---------- */
        QScrollBar:vertical {{
            background: {c['panel']}; width: 10px; margin: 0;
        }}
        QScrollBar::handle:vertical {{
            background: {c['border_soft']}; border-radius: 5px; min-height: 24px;
        }}
        QScrollBar::handle:vertical:hover {{ background: {c['accent']}; }}
        QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
        QScrollBar:horizontal {{
            background: {c['panel']}; height: 10px; margin: 0;
        }}
        QScrollBar::handle:horizontal {{
            background: {c['border_soft']}; border-radius: 5px; min-width: 24px;
        }}
        """
