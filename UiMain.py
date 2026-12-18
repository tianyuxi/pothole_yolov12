# -*- coding: utf-8 -*-
"""
UiMain.py
======================================================================
基于深度学习 YOLOv12 的道路坑洼识别检测系统 —— 主界面 UI 定义文件
风格：现代浅色极简风（Fluent / macOS 质感 · 加大加粗舒适版）

只负责「界面构建 + 样式」，不包含任何业务逻辑。
业务逻辑全部位于 main.py 的 `MainWindow` 类中。
======================================================================
"""

from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QSlider, QDoubleSpinBox, QComboBox,
    QTableWidget, QHeaderView, QFrame, QHBoxLayout,
    QVBoxLayout, QGridLayout, QSizePolicy, QStatusBar,
)

# ---------------------------------------------------------------------
# 全局配色（Fluent / macOS 浅色极简体系）
# ---------------------------------------------------------------------
COLORS = {
    "bg": "#F3F5F9",            # 画布背景（浅冷灰）
    "panel": "#FFFFFF",         # 卡片背景（纯白）
    "panel_light": "#F8FAFC",   # 次级浅灰表面（表头/输入框/斑马纹）
    "canvas_bg": "#F1F5F9",     # 图像等待区底色
    "border": "#E2E8F0",        # 卡片细边框
    "border_soft": "#CBD5E1",   # 控件默认边框 / 外框线
    "divider": "#E2E8F0",       # 分割线
    "text": "#0F172A",          # 主文字（深石板灰）
    "text_dim": "#475569",      # 次要文字（适当加深提升清晰度）
    "accent": "#2563EB",        # 主强调色（商务钴蓝）
    "accent_hover": "#1D4ED8",  # 主色悬停
    "accent_soft": "#EFF6FF",   # 浅蓝徽章底色
    "accent2": "#475569",       # 次级中性色
    "success": "#10B981",       # 成功绿
    "success_soft": "#ECFDF5",  # 浅绿底色
    "warning": "#F59E0B",       # 警示橙
    "danger": "#EF4444",        # 危险红
    "danger_soft": "#FEF2F2",   # 浅红底色
}


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lighten_color(color, amount=10):
    """将十六进制颜色按百分比提亮。"""
    r, g, b = _hex_to_rgb(color)
    r = min(255, int(r + (255 - r) * amount / 100))
    g = min(255, int(g + (255 - g) * amount / 100))
    b = min(255, int(b + (255 - b) * amount / 100))
    return "#%02x%02x%02x" % (r, g, b)


def darken_color(color, amount=12):
    """将十六进制颜色按百分比压暗，用于主按钮 hover/pressed。"""
    r, g, b = _hex_to_rgb(color)
    r = max(0, int(r * (100 - amount) / 100))
    g = max(0, int(g * (100 - amount) / 100))
    b = max(0, int(b * (100 - amount) / 100))
    return "#%02x%02x%02x" % (r, g, b)


def create_button(text, color=COLORS["accent"], variant="secondary"):
    """生成现代浅色极简风按钮样式表（微软雅黑 · 加大加粗）。"""
    if variant == "primary":
        hover = darken_color(color, 12)
        pressed = darken_color(color, 22)
        return f"""
        QPushButton {{
            font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
            background-color: {color};
            color: #FFFFFF;
            border: 1.5px solid {color};
            border-radius: 8px;
            padding: 0px 20px;
            font-size: 16px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {hover};
            border-color: {hover};
        }}
        QPushButton:pressed {{
            background-color: {pressed};
            border-color: {pressed};
        }}
        QPushButton:disabled {{
            background-color: #E2E8F0;
            border-color: #E2E8F0;
            color: #94A3B8;
        }}
        """

    if variant == "danger":
        return f"""
        QPushButton {{
            font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
            background-color: {COLORS['danger_soft']};
            color: {COLORS['danger']};
            border: 1.5px solid #FECACA;
            border-radius: 8px;
            padding: 0px 20px;
            font-size: 16px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {COLORS['danger']};
            color: #FFFFFF;
            border-color: {COLORS['danger']};
        }}
        QPushButton:pressed {{
            background-color: #DC2626;
            color: #FFFFFF;
            border-color: #DC2626;
        }}
        QPushButton:disabled {{
            background-color: #F8FAFC;
            border-color: #E2E8F0;
            color: #CBD5E1;
        }}
        """

    if variant == "success":
        return f"""
        QPushButton {{
            font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
            background-color: {COLORS['success_soft']};
            color: #059669;
            border: 1.5px solid #A7F3D0;
            border-radius: 8px;
            padding: 0px 20px;
            font-size: 16px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {COLORS['success']};
            color: #FFFFFF;
            border-color: {COLORS['success']};
        }}
        QPushButton:pressed {{
            background-color: #059669;
            color: #FFFFFF;
            border-color: #059669;
        }}
        QPushButton:disabled {{
            background-color: #F8FAFC;
            border-color: #E2E8F0;
            color: #CBD5E1;
        }}
        """

    if variant == "ghost":
        return f"""
        QPushButton {{
            font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
            background-color: #FFFFFF;
            color: {COLORS['text_dim']};
            border: 1.5px solid {COLORS['border_soft']};
            border-radius: 6px;
            padding: 0px 14px;
            font-size: 15px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: #F1F5F9;
            color: {COLORS['text']};
            border-color: #94A3B8;
        }}
        QPushButton:pressed {{
            background-color: #E2E8F0;
        }}
        """

    # 默认 secondary：白底细框，悬停柔蓝
    return f"""
    QPushButton {{
        font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
        background-color: #FFFFFF;
        color: {COLORS['text']};
        border: 1.5px solid {COLORS['border_soft']};
        border-radius: 8px;
        padding: 0px 20px;
        font-size: 16px;
        font-weight: bold;
    }}
    QPushButton:hover {{
        background-color: {COLORS['accent_soft']};
        color: {color};
        border-color: {color};
    }}
    QPushButton:pressed {{
        background-color: #DBEAFE;
        color: {COLORS['accent_hover']};
        border-color: {COLORS['accent_hover']};
    }}
    QPushButton:disabled {{
        background-color: #F8FAFC;
        border-color: #E2E8F0;
        color: #CBD5E1;
    }}
    """


class UiMainWindow(object):
    """主窗口界面构建类（等价于 Qt Designer 导出的 UiMain）。"""

    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1440, 940)
        MainWindow.setMinimumSize(QSize(1240, 800))
        MainWindow.setFont(QFont("Microsoft YaHei", 11))

        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        MainWindow.setCentralWidget(self.centralwidget)

        # ---------------- 根布局 ----------------
        root = QVBoxLayout(self.centralwidget)
        root.setContentsMargins(1, 1, 1, 1)
        root.setSpacing(0)

        self.titlebar = self._build_titlebar(MainWindow)
        root.addWidget(self.titlebar)

        body = QVBoxLayout()
        body.setContentsMargins(16, 14, 16, 12)
        body.setSpacing(12)
        root.addLayout(body, 1)

        body.addWidget(self._build_toolbar())
        body.addWidget(self._build_views(), 5)
        body.addWidget(self._build_actions())
        body.addWidget(self._build_table(), 3)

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
        frame.setFixedHeight(60)

        lay = QHBoxLayout(frame)
        lay.setContentsMargins(18, 0, 14, 0)
        lay.setSpacing(12)

        logo = QLabel("◈", frame)
        logo.setObjectName("logo")
        lay.addWidget(logo)

        title = QLabel("YOLOv12 道路坑洼识别检测系统", frame)
        title.setObjectName("title")
        lay.addWidget(title)

        sub = QLabel("POTHOLE DETECTION", frame)
        sub.setObjectName("subtitle")
        lay.addWidget(sub)

        lay.addStretch(1)

        self.fps_label = QLabel("", frame)
        self.fps_label.setObjectName("fps_label")
        lay.addWidget(self.fps_label)

        self.user_label = QLabel("", frame)
        self.user_label.setObjectName("user_label")
        lay.addWidget(self.user_label)

        sep = QFrame(frame)
        sep.setObjectName("vline")
        sep.setFixedSize(1, 22)
        lay.addWidget(sep)

        self.min_btn = QPushButton("─", frame)
        self.max_btn = QPushButton("☐", frame)
        self.close_btn = QPushButton("✕", frame)
        for b in (self.min_btn, self.max_btn, self.close_btn):
            b.setObjectName("window_btn")
            b.setFixedSize(38, 32)
            b.setCursor(Qt.PointingHandCursor)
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
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(12)

        # ---- 模型选择 ----
        lay.addWidget(self._field_label("检测模型"))
        self.model_combo = QComboBox()
        self.model_combo.setObjectName("combo")
        self.model_combo.setMinimumWidth(142)
        self.model_combo.setFixedHeight(40)
        for name in ("yolo12n", "yolo12s", "yolo12m",
                     "yolo12b", "yolo12l", "yolo12x"):
            self.model_combo.addItem(name)
        lay.addWidget(self.model_combo)

        self.model_desc = QLabel("轻量化模型，速度快")
        self.model_desc.setObjectName("hint")
        self.model_desc.setMinimumWidth(120)
        self.model_desc.setMaximumWidth(210)
        lay.addWidget(self.model_desc)

        sep1 = QFrame()
        sep1.setObjectName("vline")
        sep1.setFixedSize(1, 26)
        lay.addWidget(sep1)

        # ---- 置信度 ----
        self.confidence_label = self._field_label("置信度阈值: 0.25")
        self.confidence_label.setMinimumWidth(144)
        lay.addWidget(self.confidence_label)

        self.confidence_slider = QSlider(Qt.Horizontal)
        self.confidence_slider.setObjectName("slider")
        self.confidence_slider.setRange(1, 100)
        self.confidence_slider.setValue(25)
        self.confidence_slider.setSingleStep(1)
        self.confidence_slider.setMinimumWidth(100)
        lay.addWidget(self.confidence_slider, 1)

        self.confidence_spinbox = QDoubleSpinBox()
        self.confidence_spinbox.setObjectName("spinbox")
        self.confidence_spinbox.setRange(0.01, 1.00)
        self.confidence_spinbox.setSingleStep(0.01)
        self.confidence_spinbox.setDecimals(2)
        self.confidence_spinbox.setValue(0.25)
        self.confidence_spinbox.setFixedSize(92, 40)
        lay.addWidget(self.confidence_spinbox)

        sep2 = QFrame()
        sep2.setObjectName("vline")
        sep2.setFixedSize(1, 26)
        lay.addWidget(sep2)

        # ---- IoU ----
        self.iou_label = self._field_label("IoU 阈值: 0.70")
        self.iou_label.setMinimumWidth(126)
        lay.addWidget(self.iou_label)

        self.iou_slider = QSlider(Qt.Horizontal)
        self.iou_slider.setObjectName("slider")
        self.iou_slider.setRange(1, 100)
        self.iou_slider.setValue(70)
        self.iou_slider.setSingleStep(1)
        self.iou_slider.setMinimumWidth(100)
        lay.addWidget(self.iou_slider, 1)

        self.iou_spinbox = QDoubleSpinBox()
        self.iou_spinbox.setObjectName("spinbox")
        self.iou_spinbox.setRange(0.01, 1.00)
        self.iou_spinbox.setSingleStep(0.01)
        self.iou_spinbox.setDecimals(2)
        self.iou_spinbox.setValue(0.70)
        self.iou_spinbox.setFixedSize(92, 40)
        lay.addWidget(self.iou_spinbox)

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
        grid.setSpacing(12)

        left_box, self.original_image_label = self._create_view_card(
            "原始画面", "ORIGINAL", "#94A3B8"
        )
        grid.addWidget(left_box, 0, 0)

        right_box, self.result_image_label = self._create_view_card(
            "检测结果", "DETECTION", COLORS["accent"]
        )
        grid.addWidget(right_box, 0, 1)

        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        return container

    def _create_view_card(self, title_text, tag_text, dot_color):
        box = QFrame()
        box.setObjectName("view_box")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(14, 12, 14, 14)
        lay.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(8)

        dot = QLabel("●")
        dot.setStyleSheet(f"color: {dot_color}; font-size: 12px; background: transparent;")
        header.addWidget(dot)

        cap = QLabel(title_text)
        cap.setObjectName("view_caption")
        header.addWidget(cap)

        tag = QLabel(tag_text)
        tag.setObjectName("view_tag")
        header.addWidget(tag)
        header.addStretch(1)
        lay.addLayout(header)

        img_label = QLabel("等待加载检测画面...")
        img_label.setObjectName("image_label")
        img_label.setAlignment(Qt.AlignCenter)
        img_label.setMinimumSize(QSize(400, 280))
        img_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        lay.addWidget(img_label, 1)

        return box, img_label

    # -----------------------------------------------------------------
    # 操作按钮行
    # -----------------------------------------------------------------
    def _build_actions(self):
        panel = QFrame()
        panel.setObjectName("panel")
        lay = QHBoxLayout(panel)
        lay.setContentsMargins(16, 10, 16, 10)
        lay.setSpacing(10)

        self.image_btn = QPushButton("🖼  图片检测")
        self.video_btn = QPushButton("🎬  视频检测")
        self.camera_btn = QPushButton("📷  摄像头检测")
        self.stop_btn = QPushButton("⏹  停止检测")
        self.save_btn = QPushButton("💾  保存结果")

        self.image_btn.setObjectName("btn_primary")
        self.video_btn.setObjectName("btn_secondary")
        self.camera_btn.setObjectName("btn_secondary2")
        self.stop_btn.setObjectName("btn_danger")
        self.save_btn.setObjectName("btn_success")

        for b in (self.image_btn, self.video_btn, self.camera_btn,
                  self.stop_btn, self.save_btn):
            b.setFixedHeight(44)
            b.setMinimumWidth(146)
            b.setCursor(Qt.PointingHandCursor)

        lay.addWidget(self.image_btn)
        lay.addWidget(self.video_btn)
        lay.addWidget(self.camera_btn)

        sep = QFrame()
        sep.setObjectName("vline")
        sep.setFixedSize(1, 26)
        lay.addWidget(sep)

        lay.addWidget(self.stop_btn)
        lay.addWidget(self.save_btn)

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
        lay.setContentsMargins(16, 12, 16, 14)
        lay.setSpacing(10)

        head = QHBoxLayout()
        head.setSpacing(12)

        title = QLabel("检测结果明细")
        title.setObjectName("panel_title")
        head.addWidget(title)

        self.count_label = QLabel("目标数: 0")
        self.count_label.setObjectName("count_badge")
        head.addWidget(self.count_label)

        head.addStretch(1)

        self.clear_btn = QPushButton("清空列表")
        self.clear_btn.setObjectName("btn_small")
        self.clear_btn.setFixedHeight(34)
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        head.addWidget(self.clear_btn)
        lay.addLayout(head)

        self.results_table = QTableWidget(0, 4)
        self.results_table.setObjectName("table")
        self.results_table.setHorizontalHeaderLabels(
            ["序号", "类别", "置信度", "中心坐标 (x, y)"])
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.verticalHeader().setDefaultSectionSize(44)
        self.results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.results_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.results_table.setSelectionMode(QTableWidget.SingleSelection)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setShowGrid(False)
        self.results_table.setFocusPolicy(Qt.NoFocus)

        hh = self.results_table.horizontalHeader()
        hh.setHighlightSections(False)
        hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        hh.setFixedHeight(44)
        hh.setSectionResizeMode(0, QHeaderView.Fixed)
        self.results_table.setColumnWidth(0, 92)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.Fixed)
        self.results_table.setColumnWidth(2, 146)
        hh.setSectionResizeMode(3, QHeaderView.Stretch)

        lay.addWidget(self.results_table, 1)
        return panel

    # -----------------------------------------------------------------
    # 文本
    # -----------------------------------------------------------------
    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle("YOLOv12 道路坑洼识别检测系统")

    # -----------------------------------------------------------------
    # 全局样式表（微软雅黑加粗 · 浅色极简 · 防止数值字重回退宋体）
    # -----------------------------------------------------------------
    @staticmethod
    def build_stylesheet():
        c = COLORS
        return f"""
        /* ---------- 全局字体 ---------- */
        QWidget, QLabel, QPushButton, QComboBox, QDoubleSpinBox,
        QTableWidget, QHeaderView, QStatusBar {{
            font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
        }}
        QWidget {{
            background-color: {c['bg']};
            color: {c['text']};
            font-size: 15px;
        }}
        QMainWindow {{
            background-color: {c['border_soft']};
        }}
        #centralwidget {{
            background-color: {c['bg']};
            border: 1px solid {c['border_soft']};
        }}
        #views_container {{
            background-color: transparent;
        }}
        QLabel {{
            background-color: transparent;
        }}

        /* ---------- 标题栏 ---------- */
        #titlebar {{
            background-color: {c['panel']};
            border-bottom: 1px solid {c['border']};
        }}
        #logo {{
            color: {c['accent']};
            font-size: 26px;
            font-weight: bold;
        }}
        #title {{
            color: {c['text']};
            font-size: 20px;
            font-weight: bold;
        }}
        #subtitle {{
            color: {c['accent']};
            font-size: 13px;
            font-weight: bold;
            letter-spacing: 1px;
            background-color: {c['accent_soft']};
            border: 1px solid #BFDBFE;
            border-radius: 5px;
            padding: 3px 10px;
        }}
        #user_label {{
            color: {c['text']};
            font-size: 15px;
            font-weight: bold;
            padding: 4px 14px;
            background-color: {c['panel_light']};
            border: 1px solid {c['border_soft']};
            border-radius: 15px;
        }}
        #fps_label {{
            color: #059669;
            font-size: 15px;
            font-weight: bold;
            background-color: {c['success_soft']};
            border: 1px solid #A7F3D0;
            border-radius: 15px;
            padding: 4px 14px;
        }}
        #window_btn {{
            background-color: transparent;
            border: none;
            color: {c['text_dim']};
            border-radius: 6px;
            font-size: 16px;
            font-weight: bold;
        }}
        #window_btn:hover {{
            background-color: #F1F5F9;
            color: {c['text']};
        }}
        #close_btn {{
            background-color: transparent;
            border: none;
            color: {c['text_dim']};
            border-radius: 6px;
            font-size: 16px;
            font-weight: bold;
        }}
        #close_btn:hover {{
            background-color: {c['danger']};
            color: #FFFFFF;
        }}

        /* ---------- 卡片与面板 ---------- */
        #panel {{
            background-color: {c['panel']};
            border: 1px solid {c['border']};
            border-radius: 10px;
        }}
        #panel_title {{
            color: {c['text']};
            font-size: 17px;
            font-weight: bold;
        }}
        #count_badge {{
            color: {c['accent']};
            font-size: 15px;
            font-weight: bold;
            background-color: {c['accent_soft']};
            border: 1px solid #BFDBFE;
            border-radius: 13px;
            padding: 3px 14px;
        }}
        #field_label {{
            color: {c['text']};
            font-size: 15px;
            font-weight: bold;
        }}
        #hint {{
            color: {c['text_dim']};
            font-size: 14px;
            font-weight: bold;
        }}
        #vline {{
            background-color: {c['divider']};
            border: none;
        }}
        #result_info {{
            color: {c['text_dim']};
            font-size: 15px;
            font-weight: bold;
            background-color: {c['panel_light']};
            border: 1px solid {c['border']};
            border-radius: 16px;
            padding: 6px 16px;
        }}

        /* ---------- 下拉框 ---------- */
        #combo {{
            background-color: {c['panel_light']};
            border: 1.5px solid {c['border_soft']};
            border-radius: 7px;
            padding: 0px 12px;
            color: {c['text']};
            font-size: 15px;
            font-weight: bold;
        }}
        #combo:hover {{
            border-color: {c['accent']};
            background-color: #FFFFFF;
        }}
        #combo:focus {{
            border-color: {c['accent']};
        }}
        #combo::drop-down {{
            border: none;
            width: 28px;
        }}
        #combo QAbstractItemView {{
            background-color: #FFFFFF;
            border: 1px solid {c['border_soft']};
            border-radius: 6px;
            padding: 4px;
            font-size: 15px;
            font-weight: bold;
            selection-background-color: {c['accent_soft']};
            selection-color: {c['accent']};
            color: {c['text']};
            outline: 0;
        }}

        /* ---------- 数字框 ---------- */
        #spinbox {{
            background-color: {c['panel_light']};
            border: 1.5px solid {c['border_soft']};
            border-radius: 7px;
            padding: 0px 8px;
            color: {c['text']};
            font-size: 15px;
            font-weight: bold;
        }}
        #spinbox:hover {{
            border-color: {c['accent']};
            background-color: #FFFFFF;
        }}
        #spinbox:focus {{
            border-color: {c['accent']};
            background-color: #FFFFFF;
        }}

        /* ---------- 滑块 ---------- */
        #slider {{
            background: transparent;
        }}
        #slider::groove:horizontal {{
            height: 6px;
            background: #E2E8F0;
            border-radius: 3px;
        }}
        #slider::sub-page:horizontal {{
            background: {c['accent']};
            border-radius: 3px;
        }}
        #slider::handle:horizontal {{
            background: #FFFFFF;
            width: 18px;
            height: 18px;
            margin: -6px 0;
            border-radius: 9px;
            border: 2.5px solid {c['accent']};
        }}
        #slider::handle:horizontal:hover {{
            background: {c['accent_soft']};
            border: 2.5px solid {c['accent_hover']};
        }}

        /* ---------- 画面卡片 ---------- */
        #view_box {{
            background-color: {c['panel']};
            border: 1px solid {c['border']};
            border-radius: 10px;
        }}
        #view_caption {{
            color: {c['text']};
            font-size: 16px;
            font-weight: bold;
        }}
        #view_tag {{
            color: {c['text_dim']};
            font-size: 13px;
            font-weight: bold;
            letter-spacing: 1px;
            background-color: {c['panel_light']};
            border: 1px solid {c['border']};
            border-radius: 4px;
            padding: 2px 8px;
        }}
        #image_label {{
            background-color: {c['canvas_bg']};
            border: 1.5px dashed {c['border_soft']};
            border-radius: 8px;
            color: {c['text_dim']};
            font-size: 16px;
            font-weight: bold;
        }}

        /* ---------- 表格 ---------- */
        #table {{
            background-color: {c['panel']};
            alternate-background-color: {c['panel_light']};
            border: 1px solid {c['border']};
            border-radius: 8px;
            color: {c['text']};
            font-size: 16px;
            font-weight: bold;
            outline: 0;
        }}
        #table::item {{
            padding: 6px 12px;
            border-bottom: 1px solid #F1F5F9;
        }}
        #table::item:selected {{
            background-color: {c['accent_soft']};
            color: {c['accent_hover']};
        }}
        QHeaderView::section {{
            background-color: {c['panel_light']};
            color: {c['text_dim']};
            padding: 6px 12px;
            border: none;
            border-bottom: 1.5px solid {c['border']};
            font-size: 15px;
            font-weight: bold;
        }}
        QTableCornerButton::section {{
            background-color: {c['panel_light']};
            border: none;
        }}

        /* ---------- 状态栏 ---------- */
        #status_bar {{
            background-color: {c['panel']};
            color: {c['text_dim']};
            border-top: 1px solid {c['border']};
            font-size: 15px;
            font-weight: bold;
            padding: 4px 14px;
        }}
        #status_bar::item {{
            border: none;
        }}

        /* ---------- 弹窗兼容 ---------- */
        QMessageBox {{
            background-color: #FFFFFF;
        }}
        QMessageBox QLabel {{
            font-family: "Microsoft YaHei", sans-serif;
            font-size: 16px;
            font-weight: bold;
        }}
        QMessageBox QPushButton {{
            font-family: "Microsoft YaHei", sans-serif;
            background-color: {c['accent']};
            color: #FFFFFF;
            border: none;
            border-radius: 6px;
            padding: 8px 22px;
            min-width: 80px;
            font-size: 15px;
            font-weight: bold;
        }}
        QMessageBox QPushButton:hover {{
            background-color: {c['accent_hover']};
        }}

        /* ---------- 滚动条 ---------- */
        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            margin: 2px 0;
        }}
        QScrollBar::handle:vertical {{
            background: #CBD5E1;
            border-radius: 4px;
            min-height: 28px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: #94A3B8;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0;
        }}
        QScrollBar:horizontal {{
            background: transparent;
            height: 8px;
            margin: 0 2px;
        }}
        QScrollBar::handle:horizontal {{
            background: #CBD5E1;
            border-radius: 4px;
            min-width: 28px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background: #94A3B8;
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0;
        }}
        """