# -*- coding: utf-8 -*-
"""
LoginWindow.py
======================================================================
基于深度学习 YOLOv12 的道路坑洼识别检测系统 —— 登录 / 注册界面

功能：
  * 用户名 + 密码登录验证
  * 新用户注册（密码长度至少 6 位，两次密码需一致）
  * 账户信息本地存储（accounts.json），使用 SHA-256 加盐哈希存储密码
  * 科幻风深色主题，与主界面风格保持一致

界面布局（对照原版设计）：
    ┌──────────────────┬────────────────────────┐
    │  ◈  LOGO 区块    │  用户名                │
    │  YOLOv12         │  密码                  │
    │  道路坑洼检测     │  确认密码              │
    │  POTHOLE DETECT  │  [登录] [注册]          │
    └──────────────────┴────────────────────────┘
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
        self.setFixedSize(QSize(600, 400))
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
        """左侧品牌区：Logo + 系统名称。"""
        panel = QFrame()
        panel.setObjectName("brand_panel")
        panel.setFixedWidth(230)

        lay = QVBoxLayout(panel)
        lay.setContentsMargins(26, 30, 26, 26)
        lay.setSpacing(9)

        logo = QLabel("◈", panel)
        logo.setObjectName("logo")
        lay.addWidget(logo)

        name = QLabel("YOLOv12", panel)
        name.setObjectName("brand_title")
        lay.addWidget(name)

        desc = QLabel("道路坑洼\n识别检测系统", panel)
        desc.setObjectName("brand_desc")
        lay.addWidget(desc)

        lay.addStretch(1)

        en = QLabel("POTHOLE DETECTION", panel)
        en.setObjectName("brand_en")
        lay.addWidget(en)

        return panel

    # -----------------------------------------------------------------
    def _build_form_panel(self):
        """右侧表单区。"""
        panel = QFrame()
        panel.setObjectName("form_panel")

        lay = QVBoxLayout(panel)
        lay.setContentsMargins(30, 26, 30, 22)
        lay.setSpacing(9)

        title = QLabel("用户登录 / 注册")
        title.setObjectName("form_title")
        lay.addWidget(title)

        sub = QLabel("请登录后进入道路坑洼识别检测系统")
        sub.setObjectName("hint")
        lay.addWidget(sub)

        lay.addSpacing(8)

        lay.addWidget(self._label("用户名"))
        self.username_input = QLineEdit()
        self.username_input.setObjectName("input")
        self.username_input.setPlaceholderText("请输入用户名")
        self.username_input.setMinimumHeight(36)
        lay.addWidget(self.username_input)

        lay.addWidget(self._label("密码"))
        self.password_input = QLineEdit()
        self.password_input.setObjectName("input")
        self.password_input.setPlaceholderText("请输入密码（至少6位）")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(36)
        lay.addWidget(self.password_input)

        lay.addWidget(self._label("确认密码（注册时填写）"))
        self.confirm_input = QLineEdit()
        self.confirm_input.setObjectName("input")
        self.confirm_input.setPlaceholderText("再次输入密码")
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setMinimumHeight(36)
        lay.addWidget(self.confirm_input)

        self.show_password = QCheckBox("显示密码")
        self.show_password.setObjectName("check")
        self.show_password.stateChanged.connect(self._toggle_password)
        lay.addWidget(self.show_password)

        lay.addSpacing(4)

        # 按钮行
        row = QHBoxLayout()
        row.setSpacing(10)

        self.login_btn = QPushButton("登 录")
        self.login_btn.setObjectName("primary_btn")
        self.login_btn.setMinimumHeight(38)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.handle_login)

        self.register_btn = QPushButton("注 册")
        self.register_btn.setObjectName("secondary_btn")
        self.register_btn.setMinimumHeight(38)
        self.register_btn.setCursor(Qt.PointingHandCursor)
        self.register_btn.clicked.connect(self.handle_register)

        row.addWidget(self.login_btn, 1)
        row.addWidget(self.register_btn, 1)
        lay.addLayout(row)

        self.hint_label = QLabel("")
        self.hint_label.setObjectName("hint")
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
        # 清空密码框，方便直接登录
        self.password_input.clear()
        self.confirm_input.clear()
        self.username_input.setFocus()

    # -----------------------------------------------------------------
    # 样式
    # -----------------------------------------------------------------
    def _apply_style(self):
        self.setStyleSheet("""
        QDialog { background-color: #000018; }

        /* ---------- 左侧品牌区 ---------- */
        #brand_panel {
            background-color: #000030;
            border-right: 1px solid #00c0f0;
        }
        #logo { color: #00c0f0; font-size: 46px; }
        #brand_title {
            color: #ffffff; font-size: 22px; font-weight: bold;
            letter-spacing: 2px;
        }
        #brand_desc {
            color: #c8d8e8; font-size: 15px; line-height: 150%;
        }
        #brand_en {
            color: #00c0f0; font-size: 10px; letter-spacing: 2px;
        }
        #vdivider { background-color: #00c0f0; border: none; }

        /* ---------- 右侧表单区 ---------- */
        #form_panel { background-color: #000018; }
        #form_title {
            color: #ffffff; font-size: 17px; font-weight: bold;
            letter-spacing: 1px;
        }
        #field_label { color: #7890a8; font-size: 12px; letter-spacing: 1px; }
        #hint { color: #7890a8; font-size: 12px; }
        #check { color: #7890a8; font-size: 12px; }

        #input {
            background-color: #000030;
            border: 1px solid #0078a8;
            border-radius: 6px;
            padding: 7px 12px;
            color: #c8d8e8;
            selection-background-color: #00c0f0;
            selection-color: #000018;
        }
        #input:focus { border-color: #00c0f0; }

        #primary_btn {
            background-color: #00c0f0;
            color: #000018;
            border: 1px solid #00c0f0;
            border-radius: 6px;
            font-size: 14px; font-weight: bold; letter-spacing: 3px;
        }
        #primary_btn:hover { background-color: #ffffff; border-color: #ffffff; }
        #primary_btn:pressed { background-color: #0078a8; color: #ffffff; }

        #secondary_btn {
            background-color: transparent;
            color: #00c0f0;
            border: 1px solid #00c0f0;
            border-radius: 6px;
            font-size: 14px; font-weight: bold; letter-spacing: 3px;
        }
        #secondary_btn:hover {
            background-color: rgba(0, 192, 240, 0.14);
            color: #ffffff;
        }
        #secondary_btn:pressed { background-color: #00c0f0; color: #000018; }
        """)


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)
    win = LoginWindow()
    if win.exec_() == QDialog.Accepted:
        print("登录成功，用户：", win.logged_in_user)
    else:
        print("已取消登录")
