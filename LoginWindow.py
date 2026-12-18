# -*- coding: utf-8 -*-
"""
LoginWindow.py
======================================================================
基于深度学习 YOLOv12 的道路坑洼识别检测系统 —— 登录 / 注册界面
风格：现代浅色极简风（Fluent / macOS 质感 · 登录注册分离 · 加大加粗版）
======================================================================
"""

import os
import json
import hashlib
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QDialog, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QMessageBox, QCheckBox,
    QSizePolicy,
)

from app_paths import accounts_path as _accounts_path

# ---------------------------------------------------------------------
# 账户存储
# ---------------------------------------------------------------------
ACCOUNTS_FILE = _accounts_path()
SALT = "yolov12_pothole_system"   # 密码加盐


def _hash_password(password, salt=SALT):
    """SHA-256 加盐哈希。"""
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def load_accounts():
    """读取 accounts.json，返回 {username: password_hash}。"""
    if not os.path.exists(ACCOUNTS_FILE):
        return {}
    try:
        with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_accounts(accounts):
    """写入 accounts.json。"""
    with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
        json.dump(accounts, f, ensure_ascii=False, indent=2)


class LoginWindow(QDialog):
    """登录 / 注册分离式对话框。"""

    def __init__(self, parent=None):
        super(LoginWindow, self).__init__(parent)
        self.setWindowTitle("用户登录 - YOLOv12 道路坑洼识别检测系统")
        self.setFixedSize(QSize(860, 630))
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setFont(QFont("Microsoft YaHei", 11))

        self.accounts = load_accounts()
        self.logged_in_user = None
        self.mode = "login"

        self._build_ui()
        self._apply_style()
        self.switch_mode("login")

    # -----------------------------------------------------------------
    # 界面构建
    # -----------------------------------------------------------------
    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_left_panel())

        line = QFrame()
        line.setObjectName("vdivider")
        line.setFixedWidth(1)
        root.addWidget(line)

        root.addWidget(self._build_form_panel(), 1)

    # -----------------------------------------------------------------
    def _build_left_panel(self):
        """左侧品牌展示卡片。"""
        panel = QFrame()
        panel.setObjectName("brand_panel")
        panel.setFixedWidth(330)

        lay = QVBoxLayout(panel)
        lay.setContentsMargins(26, 36, 26, 30)
        lay.setSpacing(12)

        # 应用图标徽章
        logo_box = QLabel("◈", panel)
        logo_box.setObjectName("logo_badge")
        logo_box.setFixedSize(62, 62)
        logo_box.setAlignment(Qt.AlignCenter)
        lay.addWidget(logo_box)

        lay.addSpacing(6)

        name = QLabel("YOLOv12", panel)
        name.setObjectName("brand_title")
        lay.addWidget(name)

        desc = QLabel("道路坑洼\n识别检测系统", panel)
        desc.setObjectName("brand_desc")
        lay.addWidget(desc)

        lay.addSpacing(14)

        # 特性卡片
        feat_box = QFrame(panel)
        feat_box.setObjectName("feature_card")
        flay = QVBoxLayout(feat_box)
        flay.setContentsMargins(16, 14, 16, 14)
        flay.setSpacing(10)

        for text in ("✓  图片 / 视频 / 摄像头检测",
                     "✓  双画面实时对比分析",
                     "✓  置信度与 IoU 动态调节"):
            lb = QLabel(text, feat_box)
            lb.setObjectName("brand_feature")
            flay.addWidget(lb)
        lay.addWidget(feat_box)

        lay.addStretch(1)

        en = QLabel("POTHOLE DETECTION SYSTEM")
        en.setObjectName("brand_en")
        lay.addWidget(en)

        return panel

    # -----------------------------------------------------------------
    def _build_form_panel(self):
        """右侧表单区（登录 / 注册分离视图）。"""
        panel = QFrame()
        panel.setObjectName("form_panel")

        lay = QVBoxLayout(panel)
        lay.setContentsMargins(42, 26, 42, 22)
        lay.setSpacing(10)

        # ---- 顶部胶囊分段切换器 ----
        seg_bar = QFrame(panel)
        seg_bar.setObjectName("seg_bar")
        seg_bar.setFixedHeight(48)
        seg_lay = QHBoxLayout(seg_bar)
        seg_lay.setContentsMargins(4, 4, 4, 4)
        seg_lay.setSpacing(4)

        self.tab_login = QPushButton("账号登录")
        self.tab_login.setObjectName("seg_btn")
        self.tab_login.setCheckable(True)
        self.tab_login.setCursor(Qt.PointingHandCursor)
        self.tab_login.clicked.connect(lambda: self.switch_mode("login"))

        self.tab_register = QPushButton("新用户注册")
        self.tab_register.setObjectName("seg_btn")
        self.tab_register.setCheckable(True)
        self.tab_register.setCursor(Qt.PointingHandCursor)
        self.tab_register.clicked.connect(lambda: self.switch_mode("register"))

        seg_lay.addWidget(self.tab_login, 1)
        seg_lay.addWidget(self.tab_register, 1)
        lay.addWidget(seg_bar)

        lay.addSpacing(4)

        # ---- 动态标题区 ----
        self.form_title = QLabel("欢迎回来")
        self.form_title.setObjectName("form_title")
        lay.addWidget(self.form_title)

        self.form_subtitle = QLabel("请输入您的账号和密码以进入系统")
        self.form_subtitle.setObjectName("hint")
        lay.addWidget(self.form_subtitle)

        lay.addSpacing(4)

        # ---- 用户名 ----
        self.username_input = QLineEdit()
        self.username_input.setObjectName("input")
        self.username_input.setPlaceholderText("请输入用户名")
        self.username_input.setFixedHeight(46)
        self.username_input.returnPressed.connect(self.password_input_focus)
        lay.addWidget(self._make_field_group("用户名", self.username_input))

        # ---- 密码 ----
        self.password_input = QLineEdit()
        self.password_input.setObjectName("input")
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(46)
        self.password_input.returnPressed.connect(self._on_password_enter)
        lay.addWidget(self._make_field_group("密码", self.password_input))

        # ---- 确认密码（仅注册模式显示，固定最小高度防止被挤压裁切） ----
        self.confirm_input = QLineEdit()
        self.confirm_input.setObjectName("input")
        self.confirm_input.setPlaceholderText("请再次输入密码（至少 6 位）")
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setFixedHeight(46)
        self.confirm_input.returnPressed.connect(self.handle_register)
        self.confirm_container = self._make_field_group("确认密码", self.confirm_input)
        lay.addWidget(self.confirm_container)

        # ---- 显示密码 ----
        self.show_password = QCheckBox("显示密码")
        self.show_password.setObjectName("check")
        self.show_password.setFixedHeight(26)
        self.show_password.stateChanged.connect(self._toggle_password)
        lay.addWidget(self.show_password)

        lay.addSpacing(4)

        # ---- 主操作按钮（按模式切换显示） ----
        self.login_btn = QPushButton("登  录")
        self.login_btn.setObjectName("primary_btn")
        self.login_btn.setFixedHeight(48)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.handle_login)
        lay.addWidget(self.login_btn)

        self.register_btn = QPushButton("注 册 账 号")
        self.register_btn.setObjectName("primary_btn")
        self.register_btn.setFixedHeight(48)
        self.register_btn.setCursor(Qt.PointingHandCursor)
        self.register_btn.clicked.connect(self.handle_register)
        lay.addWidget(self.register_btn)

        # ---- 状态提示 ----
        self.hint_label = QLabel("")
        self.hint_label.setObjectName("status_hint")
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setWordWrap(True)
        self.hint_label.setMinimumHeight(24)
        lay.addWidget(self.hint_label)

        lay.addStretch(1)

        # ---- 底部快捷切换栏 ----
        footer = QHBoxLayout()
        footer.setSpacing(6)
        footer.addStretch(1)

        self.switch_tip = QLabel("还没有账号？")
        self.switch_tip.setObjectName("footer_tip")
        footer.addWidget(self.switch_tip)

        self.switch_link = QPushButton("立即注册 →")
        self.switch_link.setObjectName("link_btn")
        self.switch_link.setCursor(Qt.PointingHandCursor)
        self.switch_link.clicked.connect(self._toggle_mode)
        footer.addWidget(self.switch_link)

        footer.addStretch(1)
        lay.addLayout(footer)

        return panel

    @staticmethod
    def _make_field_group(label_text, line_edit):
        """打包「标签 + 输入框」，锁定高度避免被布局压缩。"""
        box = QWidget()
        box.setObjectName("transparent_box")
        box.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        v = QVBoxLayout(box)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        lb = QLabel(label_text)
        lb.setObjectName("field_label")
        lb.setFixedHeight(24)
        v.addWidget(lb)
        v.addWidget(line_edit)

        box.setFixedHeight(78)
        return box

    # -----------------------------------------------------------------
    # 模式切换与交互辅助
    # -----------------------------------------------------------------
    def switch_mode(self, mode, clear_hint=True):
        """在登录视图与注册视图之间切换。"""
        self.mode = mode
        is_login = (mode == "login")

        self.tab_login.setChecked(is_login)
        self.tab_register.setChecked(not is_login)

        self.confirm_container.setVisible(not is_login)
        self.login_btn.setVisible(is_login)
        self.register_btn.setVisible(not is_login)

        if is_login:
            self.setWindowTitle("用户登录 - YOLOv12 道路坑洼识别检测系统")
            self.form_title.setText("欢迎回来")
            self.form_subtitle.setText("请输入您的账号和密码以进入系统")
            self.username_input.setPlaceholderText("请输入用户名")
            self.password_input.setPlaceholderText("请输入密码")
            self.switch_tip.setText("还没有账号？")
            self.switch_link.setText("立即注册 →")
        else:
            self.setWindowTitle("新用户注册 - YOLOv12 道路坑洼识别检测系统")
            self.form_title.setText("创建新账号")
            self.form_subtitle.setText("注册本地账号后即可使用全部检测功能")
            self.username_input.setPlaceholderText("设置用户名（至少 2 位）")
            self.password_input.setPlaceholderText("设置密码（至少 6 位）")
            self.switch_tip.setText("已有账号？")
            self.switch_link.setText("← 返回登录")

        if clear_hint:
            self._set_hint("", "info")

    def _toggle_mode(self):
        next_mode = "register" if self.mode == "login" else "login"
        self.password_input.clear()
        self.confirm_input.clear()
        self.switch_mode(next_mode)
        self.username_input.setFocus()

    def _set_hint(self, text, kind="info"):
        colors = {
            "info": "#2563EB",
            "success": "#059669",
            "error": "#DC2626",
        }
        self.hint_label.setStyleSheet(
            f"color: {colors.get(kind, '#2563EB')}; "
            f"font-family: 'Microsoft YaHei'; font-size: 15px; "
            f"font-weight: bold; background: transparent;"
        )
        self.hint_label.setText(text)

    def _toggle_password(self, state):
        mode = QLineEdit.Normal if state else QLineEdit.Password
        self.password_input.setEchoMode(mode)
        self.confirm_input.setEchoMode(mode)

    def password_input_focus(self):
        self.password_input.setFocus()

    def _on_password_enter(self):
        if self.mode == "login":
            self.handle_login()
        else:
            self.confirm_input.setFocus()

    # -----------------------------------------------------------------
    # 核心逻辑
    # -----------------------------------------------------------------
    def handle_login(self):
        """登录验证：用户名存在且密码匹配则通过。"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            self._set_hint("请填写用户名和密码", "error")
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return

        stored = self.accounts.get(username)
        if stored is None:
            self._set_hint("该用户不存在，请先注册", "error")
            QMessageBox.warning(self, "错误", "用户名或密码错误！")
            return

        if stored == _hash_password(password):
            self.logged_in_user = username
            self._set_hint("登录成功，正在进入系统...", "success")
            self.accept()
        else:
            self._set_hint("密码错误，请检查后重试", "error")
            QMessageBox.warning(self, "错误", "用户名或密码错误！")

    def handle_register(self):
        """注册：用户名唯一性校验 + 密码长度≥6 + 两次密码一致。"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        confirm = self.confirm_input.text().strip()

        if not username or not password:
            self._set_hint("请填写用户名和密码", "error")
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return

        if len(username) < 2:
            self._set_hint("用户名长度至少为 2 位", "error")
            QMessageBox.warning(self, "警告", "用户名长度至少为2位！")
            return

        if len(password) < 6:
            self._set_hint("密码长度至少为 6 位", "error")
            QMessageBox.warning(self, "警告", "密码长度至少为6位！")
            return

        if password != confirm:
            self._set_hint("两次输入的密码不一致", "error")
            QMessageBox.warning(self, "警告", "两次输入的密码不一致！")
            return

        if username in self.accounts:
            self._set_hint("该用户名已被占用，请更换", "error")
            QMessageBox.warning(self, "警告", "该用户名已存在，请更换！")
            return

        self.accounts[username] = _hash_password(password)
        try:
            save_accounts(self.accounts)
        except OSError as e:
            QMessageBox.critical(self, "错误", f"账户保存失败: {e}")
            return

        QMessageBox.information(self, "成功", f"用户 '{username}' 注册成功！")
        self.password_input.clear()
        self.confirm_input.clear()
        self.switch_mode("login", clear_hint=False)
        self._set_hint(f"账号 '{username}' 注册成功，请输入密码登录", "success")
        self.password_input.setFocus()

    # -----------------------------------------------------------------
    # 样式（微软雅黑加粗 · 浅色极简 · 避免 PyQt5 数值字重回退宋体）
    # -----------------------------------------------------------------
    def _apply_style(self):
        self.setStyleSheet("""
        QDialog, QWidget, QLabel, QLineEdit, QPushButton, QCheckBox {
            font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
        }
        QDialog {
            background-color: #FFFFFF;
        }
        QLabel, #transparent_box {
            background-color: transparent;
        }

        /* ---------- 左侧品牌区 ---------- */
        #brand_panel {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #EFF6FF, stop:1 #DBEAFE
            );
        }
        #logo_badge {
            background-color: #FFFFFF;
            color: #2563EB;
            font-size: 34px;
            font-weight: bold;
            border: 1px solid #BFDBFE;
            border-radius: 16px;
        }
        #brand_title {
            color: #0F172A;
            font-size: 30px;
            font-weight: bold;
            letter-spacing: 1px;
        }
        #brand_desc {
            color: #1E293B;
            font-size: 21px;
            font-weight: bold;
            line-height: 150%;
        }
        #feature_card {
            background-color: rgba(255, 255, 255, 0.80);
            border: 1px solid #BFDBFE;
            border-radius: 12px;
        }
        #brand_feature {
            color: #1E293B;
            font-size: 15px;
            font-weight: bold;
        }
        #brand_en {
            color: #2563EB;
            font-size: 13px;
            font-weight: bold;
            letter-spacing: 1px;
        }
        #vdivider {
            background-color: #E2E8F0;
            border: none;
        }

        /* ---------- 右侧表单区 ---------- */
        #form_panel {
            background-color: #FFFFFF;
        }

        /* 胶囊分段切换栏 */
        #seg_bar {
            background-color: #F1F5F9;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
        }
        #seg_btn {
            background-color: transparent;
            color: #64748B;
            border: none;
            border-radius: 7px;
            font-size: 16px;
            font-weight: bold;
            padding: 6px 12px;
        }
        #seg_btn:hover {
            color: #0F172A;
        }
        #seg_btn:checked {
            background-color: #FFFFFF;
            color: #2563EB;
            border: 1px solid #E2E8F0;
        }

        #form_title {
            color: #0F172A;
            font-size: 26px;
            font-weight: bold;
        }
        #field_label {
            color: #1E293B;
            font-size: 16px;
            font-weight: bold;
        }
        #hint {
            color: #475569;
            font-size: 15px;
            font-weight: bold;
        }
        #check {
            color: #334155;
            font-size: 15px;
            font-weight: bold;
            spacing: 8px;
        }
        #check::indicator {
            width: 18px;
            height: 18px;
        }

        #input {
            background-color: #F8FAFC;
            border: 1.5px solid #CBD5E1;
            border-radius: 8px;
            padding: 0px 14px;
            color: #0F172A;
            font-size: 16px;
            font-weight: bold;
            selection-background-color: #BFDBFE;
            selection-color: #0F172A;
        }
        #input:hover {
            border-color: #94A3B8;
            background-color: #FFFFFF;
        }
        #input:focus {
            border: 2px solid #2563EB;
            background-color: #FFFFFF;
        }

        #primary_btn {
            background-color: #2563EB;
            color: #FFFFFF;
            border: 1px solid #2563EB;
            border-radius: 8px;
            font-size: 18px;
            font-weight: bold;
            letter-spacing: 3px;
        }
        #primary_btn:hover {
            background-color: #1D4ED8;
            border-color: #1D4ED8;
        }
        #primary_btn:pressed {
            background-color: #1E40AF;
        }

        #footer_tip {
            color: #475569;
            font-size: 15px;
            font-weight: bold;
        }
        #link_btn {
            background-color: transparent;
            color: #2563EB;
            border: none;
            font-size: 15px;
            font-weight: bold;
            padding: 2px 4px;
        }
        #link_btn:hover {
            color: #1D4ED8;
            text-decoration: underline;
        }

        QMessageBox {
            background-color: #FFFFFF;
        }
        QMessageBox QLabel {
            font-family: "Microsoft YaHei";
            font-size: 15px;
            font-weight: bold;
        }
        QMessageBox QPushButton {
            background-color: #2563EB;
            color: #FFFFFF;
            border: none;
            border-radius: 6px;
            padding: 8px 22px;
            min-width: 80px;
            font-family: "Microsoft YaHei";
            font-size: 15px;
            font-weight: bold;
        }
        QMessageBox QPushButton:hover {
            background-color: #1D4ED8;
        }
        """)


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication

    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    win = LoginWindow()
    if win.exec_() == QDialog.Accepted:
        print("登录成功，用户：", win.logged_in_user)
    else:
        print("已取消登录")