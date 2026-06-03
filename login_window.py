# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QLabel, QLineEdit, QPushButton,
                                QVBoxLayout, QHBoxLayout, QMessageBox, QComboBox)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont, QIcon


class LoginWindow(QWidget):
    login_success = Signal(object)

    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.setWindowTitle('智能图书管理系统 - 登录')
        self.setFixedSize(400, 300)
        self.setStyleSheet('background-color: #f0f4f8;')
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)

        title = QLabel('智能图书管理系统')
        title.setFont(QFont('Microsoft YaHei', 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet('color: #2c3e50; margin-bottom: 10px;')
        layout.addWidget(title)

        subtitle = QLabel('图书管理与借阅平台')
        subtitle.setFont(QFont('Microsoft YaHei', 10))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet('color: #7f8c8d; margin-bottom: 16px;')
        layout.addWidget(subtitle)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(8)

        user_layout = QHBoxLayout()
        user_label = QLabel('用户名:')
        user_label.setFixedWidth(60)
        user_label.setFont(QFont('Microsoft YaHei', 10))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('请输入用户名')
        self.username_input.setFont(QFont('Microsoft YaHei', 10))
        self.username_input.setStyleSheet('padding: 6px; border: 1px solid #bdc3c7; border-radius: 4px;')
        user_layout.addWidget(user_label)
        user_layout.addWidget(self.username_input)
        form_layout.addLayout(user_layout)

        pwd_layout = QHBoxLayout()
        pwd_label = QLabel('密  码:')
        pwd_label.setFixedWidth(60)
        pwd_label.setFont(QFont('Microsoft YaHei', 10))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('请输入密码')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFont(QFont('Microsoft YaHei', 10))
        self.password_input.setStyleSheet('padding: 6px; border: 1px solid #bdc3c7; border-radius: 4px;')
        self.password_input.returnPressed.connect(self._do_login)
        pwd_layout.addWidget(pwd_label)
        pwd_layout.addWidget(self.password_input)
        form_layout.addLayout(pwd_layout)

        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        btn_layout.setAlignment(Qt.AlignCenter)
        self.login_btn = QPushButton('登 录')
        self.login_btn.setFixedSize(160, 36)
        self.login_btn.setFont(QFont('Microsoft YaHei', 11, QFont.Bold))
        self.login_btn.setStyleSheet('''
            QPushButton {
                background-color: #3498db; color: white; border: none;
                border-radius: 4px; padding: 8px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #2471a3;
            }
        ''')
        self.login_btn.clicked.connect(self._do_login)
        btn_layout.addWidget(self.login_btn)
        layout.addLayout(btn_layout)

        hint = QLabel('默认账号: admin/admin123 (管理员) | user/user123 (普通用户)')
        hint.setFont(QFont('Microsoft YaHei', 8))
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet('color: #95a5a6; margin-top: 8px;')
        layout.addWidget(hint)

        self.setLayout(layout)

    def _do_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            QMessageBox.warning(self, '提示', '请输入用户名和密码')
            return
        user = self.db.authenticate(username, password)
        if user:
            self.login_success.emit(user)
        else:
            QMessageBox.critical(self, '登录失败', '用户名或密码错误')
            self.password_input.clear()
            self.password_input.setFocus()
