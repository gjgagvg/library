# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QMainWindow, QTabWidget, QStatusBar, QLabel,
                                QMessageBox, QWidget, QVBoxLayout)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QAction
from book_manager import BookManagerWidget
from borrow_manager import BorrowManagerWidget
from statistics import StatisticsWidget


class MainWindow(QMainWindow):
    def __init__(self, db_manager, user):
        super().__init__()
        self.db = db_manager
        self.user = user
        self.setWindowTitle('智能图书管理系统')
        self.resize(1050, 720)
        self.setMinimumSize(900, 600)
        self.setStyleSheet('background-color: #f5f6fa;')
        self._init_ui()
        self._init_menu()

    def _init_ui(self):
        central = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(8, 8, 8, 8)

        self.tabs = QTabWidget()
        self.tabs.setFont(QFont('Microsoft YaHei', 10))
        self.tabs.setStyleSheet('''
            QTabWidget::pane {border: 1px solid #ddd; border-radius: 4px; background: white;}
            QTabBar::tab {padding: 8px 20px; margin-right: 2px; border: 1px solid #ddd; border-bottom: none; border-radius: 4px 4px 0 0; background: #ecf0f1;}
            QTabBar::tab:selected {background: white; font-weight: bold; border-bottom: 2px solid #3498db;}
        ''')

        self.book_widget = BookManagerWidget(self.db, is_admin=(self.user.role == 'admin'))
        self.tabs.addTab(self.book_widget, '图书管理')

        self.borrow_widget = BorrowManagerWidget(self.db, self.user)
        self.tabs.addTab(self.borrow_widget, '借阅管理')
        self.borrow_widget.borrow_changed.connect(self.book_widget.refresh_table)

        self.stats_widget = StatisticsWidget(self.db, self.user)
        self.tabs.addTab(self.stats_widget, '统计查询')

        layout.addWidget(self.tabs)
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.status_bar = QStatusBar()
        self.status_bar.setFont(QFont('Microsoft YaHei', 9))
        role_text = '管理员' if self.user.role == 'admin' else '普通用户'
        self.status_bar.showMessage(f'当前用户: {self.user.real_name} | 角色: {role_text} | 学号: {self.user.student_id}')
        self.setStatusBar(self.status_bar)

    def _init_menu(self):
        menu_bar = self.menuBar()
        menu_bar.setFont(QFont('Microsoft YaHei', 9))

        file_menu = menu_bar.addMenu('文件')
        refresh_action = QAction('刷新所有数据', self)
        refresh_action.triggered.connect(self._refresh_all)
        file_menu.addAction(refresh_action)
        file_menu.addSeparator()
        exit_action = QAction('退出系统', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = menu_bar.addMenu('帮助')
        about_action = QAction('关于', self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _refresh_all(self):
        self.book_widget.refresh_table()
        self.borrow_widget.refresh_all()
        self.stats_widget.refresh_all()

    def _show_about(self):
        QMessageBox.about(self, '关于', '智能图书管理系统 v1.0\n\n基于 PySide6 + SQLite 开发\n用于图书管理与借阅\n\nPython课程期末大作业')
