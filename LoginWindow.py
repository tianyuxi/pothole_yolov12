# -*- coding: utf-8 -*-
"""
LoginWindow.py
======================================================================
基于深度学习 YOLOv12 的道路坑洼识别检测系统 —— 登录 / 注册界面
风格：现代浅色极简风（Fluent / macOS 质感 · 舒适大字号版）
======================================================================
"""

import os
import json
import hashlib
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtWidgets import (
    QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QMessageBox, QCheckBox,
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
    """登录 / 注册对话框。"""

    def __init__(self, parent=None):
        super(LoginWindow, self).__init__(parent)
        self.setWindowTitle("用户登录 - YOLOv12 道路坑洼识别检测系统")
        self.setFixedSize(QSize(740, 510))
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

        self.accounts = load_accounts()
        self.logged_in_user = None

        self._build_ui()
        self._apply_style()

    # -----------------------------------------------------------------
    # 界面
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
        """左侧品牌区：淡雾蓝极简卡片。"""
        panel = QFrame()
        panel.setObjectName("brand_panel")
        panel.setFixedWidth(268)

        lay = QVBoxLayout(panel)
        lay.setContentsMargins(30, 38, 28, 32)
        lay.setSpacing(12)

        logo = QLabel("◈", panel)
        logo.setObjectName("logo")
        lay.addWidget(logo)

        name = QLabel("YOLOv12", panel)
        name.setObjectName("brand_title")
        lay.addWidget(name)

        desc = QLabel("道路坑洼\n识别检测系统", panel)
        desc.setObjectName("brand_desc")
        lay.addWidget(desc)

        lay.addSpacing(8)

        feature = QLabel("• 图片 / 视频 / 实时检测\n• 参数动态调节与对比")
        feature.setObjectName("brand_feature")
        lay.addWidget(feature)

        lay.addStretch(1)

        en = QLabel("POTHOLE DETECTION")
        en.setObjectName("brand_en")
        lay.addWidget(en)

        return panel

    # -----------------------------------------------------------------
    def _build_form_panel(self):
        """右侧表单区。"""
        panel = QFrame()
        panel.setObjectName("form_panel")

        lay = QVBoxLayout(panel)
        lay.setContentsMargins(38, 34, 38, 28)
        lay.setSpacing(10)

        title = QLabel("欢迎使用")
        title.setObjectName("form_title")
        lay.addWidget(title)

        sub = QLabel("请登录账号，或直接输入信息完成新用户注册")
        sub.setObjectName("hint")
        lay.addWidget(sub)

        lay.addSpacing(8)

        lay.addWidget(self._label("用户名"))
        self.username_input = QLineEdit()
        self.username_input.setObjectName("input")
        self.username_input.setPlaceholderText("请输入用户名（至少 2 位）")
        self.username_input.setFixedHeight(44)
        lay.addWidget(self.username_input)

        lay.addWidget(self._label("密码"))
        self.password_input = QLineEdit()
        self.password_input.setObjectName("input")
        self.password_input.setPlaceholderText("请输入密码（至少 6 位）")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(44)
        lay.addWidget(self.password_input)

        lay.addWidget(self._label("确认密码（注册时填写）"))
        self.confirm_input = QLineEdit()
        self.confirm_input.setObjectName("input")
        self.confirm_input.setPlaceholderText("再次输入密码")
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setFixedHeight(44)
        lay.addWidget(self.confirm_input)

        self.show_password = QCheckBox("显示密码")
        self.show_password.setObjectName("check")
        self.show_password.stateChanged.connect(self._toggle_password)
        lay.addWidget(self.show_password)

        lay.addSpacing(6)

        # 按钮行
        row = QHBoxLayout()
        row.setSpacing(12)

        self.login_btn = QPushButton("登 录")
        self.login_btn.setObjectName("primary_btn")
        self.login_btn.setFixedHeight(44)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.handle_login)

        self.register_btn = QPushButton("注 册")
        self.register_btn.setObjectName("secondary_btn")
        self.register_btn.setFixedHeight(44)
        self.register_btn.setCursor(Qt.PointingHandCursor)
        self.register_btn.clicked.connect(self.handle_register)

        row.addWidget(self.login_btn, 1)
        row.addWidget(self.register_btn, 1)
        lay.addLayout(row)

        self.hint_label = QLabel("")
        self.hint_label.setObjectName("status_hint")
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setWordWrap(True)
        lay.addWidget(self.hint_label)

        lay.addStretch(1)
        return panel

    @staticmethod
    def _label(text):
        lb = QLabel(text)
        lb.setObjectName("field_label")
        return lb

    def _toggle_password(self, state):
        mode = QLineEdit.Normal if state else QLineEdit.Password
        self.password_input.setEchoMode(mode)
        self.confirm_input.setEchoMode(mode)

    # -----------------------------------------------------------------
    # 核心逻辑
    # -----------------------------------------------------------------
    def handle_login(self):
        """登录验证：用户名存在且密码匹配则通过。"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return

        stored = self.accounts.get(username)
        if stored is None:
            self.hint_label.setText("该用户不存在，请先注册")
            QMessageBox.warning(self, "错误", "用户名或密码错误！")
            return

        if stored == _hash_password(password):
            self.logged_in_user = username
            self.hint_label.setText("登录成功，欢迎您！")
            self.accept()
        else:
            self.hint_label.setText("密码错误，请重新输入")
            QMessageBox.warning(self, "错误", "用户名或密码错误！")

    def handle_register(self):
        """注册：用户名唯一性校验 + 密码长度≥6 + 两次密码一致。"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        confirm = self.confirm_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
            return

        if len(username) < 2:
            QMessageBox.warning(self, "警告", "用户名长度至少为2位！")
            return

        if len(password) < 6:
            QMessageBox.warning(self, "警告", "密码长度至少为6位！")
            return

        if password != confirm:
            QMessageBox.warning(self, "警告", "两次输入的密码不一致！")
            return

        if username in self.accounts:
            QMessageBox.warning(self, "警告", "该用户名已存在，请更换！")
            return

        self.accounts[username] = _hash_password(password)
        try:
            save_accounts(self.accounts)
        except OSError as e:
            QMessageBox.critical(self, "错误", f"账户保存失败: {e}")
            return

        self.hint_label.setText("注册成功，请点击登录")
        QMessageBox.information(self, "成功", f"用户 '{username}' 注册成功！")
        self.password_input.clear()
        self.confirm_input.clear()
        self.username_input.setFocus()

    # -----------------------------------------------------------------
    # 样式（Fluent / macOS 浅色极简 · 大字号）
    # -----------------------------------------------------------------
    def _apply_style(self):
        self.setStyleSheet("""
        QDialog {
            background-color: #FFFFFF;
            font-family: "Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI", sans-serif;
            font-size: 15px;
        }
        QLabel {
            background-color: transparent;
        }

        /* ---------- 左侧品牌区 ---------- */
        #brand_panel {
            background: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #EFF6FF, stop:1 #DBEAFE
            );
        }
        #logo {
            color: #2563EB;
            font-size: 46px;
            font-weight: bold;
        }
        #brand_title {
            color: #0F172A;
            font-size: 26px;
            font-weight: 700;
            letter-spacing: 1px;
        }
        #brand_desc {
            color: #334155;
            font-size: 18px;
            font-weight: 500;
            line-height: 150%;
        }
        #brand_feature {
            color: #475569;
            font-size: 14px;
            line-height: 175%;
        }
        #brand_en {
            color: #2563EB;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1.5px;
        }
        #vdivider {
            background-color: #E2E8F0;
            border: none;
        }

        /* ---------- 右侧表单区 ---------- */
        #form_panel {
            background-color: #FFFFFF;
        }
        #form_title {
            color: #0F172A;
            font-size: 24px;
            font-weight: 700;
        }
        #field_label {
            color: #334155;
            font-size: 14px;
            font-weight: 600;
        }
        #hint {
            color: #64748B;
            font-size: 14px;
        }
        #status_hint {
            color: #2563EB;
            font-size: 14px;
            padding-top: 4px;
        }
        #check {
            color: #64748B;
            font-size: 14px;
            spacing: 8px;
        }
        #check::indicator {
            width: 16px;
            height: 16px;
        }

        #input {
            background-color: #F8FAFC;
            border: 1px solid #CBD5E1;
            border-radius: 8px;
            padding: 8px 14px;
            color: #0F172A;
            font-size: 15px;
            selection-background-color: #BFDBFE;
            selection-color: #0F172A;
        }
        #input:hover {
            border-color: #94A3B8;
            background-color: #FFFFFF;
        }
        #input:focus {
            border: 1.5px solid #2563EB;
            background-color: #FFFFFF;
        }

        #primary_btn {
            background-color: #2563EB;
            color: #FFFFFF;
            border: 1px solid #2563EB;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            letter-spacing: 2px;
        }
        #primary_btn:hover {
            background-color: #1D4ED8;
            border-color: #1D4ED8;
        }
        #primary_btn:pressed {
            background-color: #1E40AF;
        }

        #secondary_btn {
            background-color: #FFFFFF;
            color: #334155;
            border: 1px solid #CBD5E1;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            letter-spacing: 2px;
        }
        #secondary_btn:hover {
            background-color: #F8FAFC;
            color: #2563EB;
            border-color: #2563EB;
        }
        #secondary_btn:pressed {
            background-color: #EFF6FF;
        }

        QMessageBox {
            background-color: #FFFFFF;
            font-size: 15px;
        }
        QMessageBox QLabel {
            font-size: 15px;
        }
        QMessageBox QPushButton {
            background-color: #2563EB;
            color: #FFFFFF;
            border: none;
            border-radius: 6px;
            padding: 7px 20px;
            min-width: 76px;
            font-size: 14px;
            font-weight: 600;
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