# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                                QTableWidget, QTableWidgetItem, QHeaderView,
                                QComboBox, QLabel, QGroupBox, QMessageBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from utils import export_to_csv
import os


class StatisticsWidget(QWidget):
    def __init__(self, db_manager, current_user):
        super().__init__()
        self.db = db_manager
        self.current_user = current_user
        self._init_ui()
        self.refresh_all()

    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        rank_group = QGroupBox('借阅排行榜')
        rank_group.setFont(QFont('Microsoft YaHei', 11, QFont.Bold))
        rank_group.setStyleSheet('QGroupBox {border: 1px solid #ddd; border-radius: 6px; margin-top: 10px; padding-top: 16px;}')
        rank_layout = QVBoxLayout()

        rank_btn_layout = QHBoxLayout()
        rank_btn_layout.addStretch()
        export_rank_btn = QPushButton('导出CSV')
        export_rank_btn.setFont(QFont('Microsoft YaHei', 9))
        export_rank_btn.setStyleSheet('''
            QPushButton {background-color: #8e44ad; color: white; border: none; border-radius: 3px; padding: 4px 10px;}
            QPushButton:hover {background-color: #7d3c98;}
        ''')
        export_rank_btn.clicked.connect(self._export_rank)
        rank_btn_layout.addWidget(export_rank_btn)
        rank_layout.addLayout(rank_btn_layout)

        self.rank_table = QTableWidget()
        self.rank_table.setColumnCount(5)
        self.rank_table.setHorizontalHeaderLabels(['排名', '书名', '作者', 'ISBN', '借阅次数'])
        self.rank_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.rank_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.rank_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.rank_table.setAlternatingRowColors(True)
        self.rank_table.setFont(QFont('Microsoft YaHei', 9))
        self.rank_table.setStyleSheet('''
            QTableWidget {border: 1px solid #ddd; gridline-color: #eee;}
            QTableWidget::item {padding: 4px;}
            QHeaderView::section {background-color: #ecf0f1; padding: 6px; font-weight: bold; border: none; border-bottom: 2px solid #bdc3c7;}
        ''')
        rank_layout.addWidget(self.rank_table)
        rank_group.setLayout(rank_layout)
        layout.addWidget(rank_group)

        warn_group = QGroupBox('库存不足提醒（库存 <= 3）')
        warn_group.setFont(QFont('Microsoft YaHei', 11, QFont.Bold))
        warn_group.setStyleSheet('QGroupBox {border: 1px solid #ddd; border-radius: 6px; margin-top: 10px; padding-top: 16px;}')
        warn_layout = QVBoxLayout()

        self.warn_table = QTableWidget()
        self.warn_table.setColumnCount(5)
        self.warn_table.setHorizontalHeaderLabels(['图书ID', '书名', '作者', 'ISBN', '当前库存'])
        self.warn_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.warn_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.warn_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.warn_table.setAlternatingRowColors(True)
        self.warn_table.setFont(QFont('Microsoft YaHei', 9))
        self.warn_table.setStyleSheet('''
            QTableWidget {border: 1px solid #ddd; gridline-color: #eee;}
            QTableWidget::item {padding: 4px;}
            QHeaderView::section {background-color: #ecf0f1; padding: 6px; font-weight: bold; border: none; border-bottom: 2px solid #bdc3c7;}
        ''')
        warn_layout.addWidget(self.warn_table)
        warn_group.setLayout(warn_layout)
        layout.addWidget(warn_group)

        overdue_group = QGroupBox('逾期未还记录')
        overdue_group.setFont(QFont('Microsoft YaHei', 11, QFont.Bold))
        overdue_group.setStyleSheet('QGroupBox {border: 1px solid #ddd; border-radius: 6px; margin-top: 10px; padding-top: 16px;}')
        overdue_layout = QVBoxLayout()

        self.overdue_table = QTableWidget()
        self.overdue_table.setColumnCount(6)
        self.overdue_table.setHorizontalHeaderLabels(['记录ID', '借阅人', '书名', '借阅日期', '应还日期', '状态'])
        self.overdue_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.overdue_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.overdue_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.overdue_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.overdue_table.setAlternatingRowColors(True)
        self.overdue_table.setFont(QFont('Microsoft YaHei', 9))
        self.overdue_table.setStyleSheet('''
            QTableWidget {border: 1px solid #ddd; gridline-color: #eee;}
            QTableWidget::item {padding: 4px;}
            QHeaderView::section {background-color: #ecf0f1; padding: 6px; font-weight: bold; border: none; border-bottom: 2px solid #bdc3c7;}
        ''')
        overdue_layout.addWidget(self.overdue_table)
        overdue_group.setLayout(overdue_layout)
        layout.addWidget(overdue_group)

        if self.current_user.role == 'admin':
            history_group = QGroupBox('用户借阅历史查询')
            history_group.setFont(QFont('Microsoft YaHei', 11, QFont.Bold))
            history_group.setStyleSheet('QGroupBox {border: 1px solid #ddd; border-radius: 6px; margin-top: 10px; padding-top: 16px;}')
            history_layout = QVBoxLayout()

            history_row = QHBoxLayout()
            history_row.addWidget(QLabel('选择用户:'))
            self.history_user_combo = QComboBox()
            self.history_user_combo.setMinimumWidth(180)
            self.history_user_combo.setFont(QFont('Microsoft YaHei', 10))
            history_row.addWidget(self.history_user_combo)
            query_btn = QPushButton('查询')
            query_btn.setFont(QFont('Microsoft YaHei', 10))
            query_btn.setStyleSheet('''
                QPushButton {background-color: #3498db; color: white; border: none; border-radius: 4px; padding: 6px 14px;}
                QPushButton:hover {background-color: #2980b9;}
            ''')
            query_btn.clicked.connect(self._query_user_history)
            history_row.addWidget(query_btn)
            history_row.addStretch()
            history_layout.addLayout(history_row)

            self.history_table = QTableWidget()
            self.history_table.setColumnCount(7)
            self.history_table.setHorizontalHeaderLabels(['记录ID', '书名', '借阅日期', '应还日期', '归还日期', '状态', '图书ID'])
            self.history_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
            self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
            self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
            self.history_table.setAlternatingRowColors(True)
            self.history_table.setFont(QFont('Microsoft YaHei', 9))
            self.history_table.setStyleSheet('''
                QTableWidget {border: 1px solid #ddd; gridline-color: #eee;}
                QTableWidget::item {padding: 4px;}
                QHeaderView::section {background-color: #ecf0f1; padding: 6px; font-weight: bold; border: none; border-bottom: 2px solid #bdc3c7;}
            ''')
            self.history_table.setColumnHidden(0, True)
            self.history_table.setColumnHidden(6, True)
            history_layout.addWidget(self.history_table)

            history_group.setLayout(history_layout)
            layout.addWidget(history_group)

        self.setLayout(layout)

    def refresh_all(self):
        self._refresh_rank()
        self._refresh_warnings()
        self._refresh_overdue()
        if self.current_user.role == 'admin':
            self._refresh_user_combo()

    def _refresh_rank(self):
        rows = self.db.get_most_borrowed_books(10)
        self.rank_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            self.rank_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.rank_table.setItem(i, 1, QTableWidgetItem(row[1] if row[1] else '-'))
            self.rank_table.setItem(i, 2, QTableWidgetItem(row[2] if row[2] else '-'))
            self.rank_table.setItem(i, 3, QTableWidgetItem(row[3] if row[3] else '-'))
            self.rank_table.setItem(i, 4, QTableWidgetItem(str(row[5])))

    def _refresh_warnings(self):
        rows = self.db.get_low_stock_books()
        self.warn_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j in range(5):
                self.warn_table.setItem(i, j, QTableWidgetItem(str(row[j]) if row[j] else '-'))
            stock_item = self.warn_table.item(i, 4)
            if stock_item:
                stock_item.setForeground(Qt.red)

    def _refresh_overdue(self):
        records = self.db.get_overdue_borrows()
        self.overdue_table.setRowCount(len(records))
        for i, r in enumerate(records):
            self.overdue_table.setItem(i, 0, QTableWidgetItem(str(r.id)))
            self.overdue_table.setItem(i, 1, QTableWidgetItem(r.user_name))
            self.overdue_table.setItem(i, 2, QTableWidgetItem(r.book_title))
            self.overdue_table.setItem(i, 3, QTableWidgetItem(r.borrow_date))
            self.overdue_table.setItem(i, 4, QTableWidgetItem(r.due_date))
            status_item = QTableWidgetItem('已逾期')
            status_item.setForeground(Qt.red)
            self.overdue_table.setItem(i, 5, status_item)

    def _refresh_user_combo(self):
        self.history_user_combo.clear()
        users = self.db.get_all_users()
        for u in users:
            self.history_user_combo.addItem(f'{u.real_name} ({u.student_id})', u.id)

    def _query_user_history(self):
        if self.history_user_combo.count() == 0:
            return
        user_id = self.history_user_combo.currentData()
        records = self.db.get_user_borrow_history(user_id)
        self.history_table.setRowCount(len(records))
        for i, r in enumerate(records):
            self.history_table.setItem(i, 0, QTableWidgetItem(str(r.id)))
            self.history_table.setItem(i, 1, QTableWidgetItem(r.book_title))
            self.history_table.setItem(i, 2, QTableWidgetItem(r.borrow_date))
            self.history_table.setItem(i, 3, QTableWidgetItem(r.due_date))
            self.history_table.setItem(i, 4, QTableWidgetItem(r.return_date if r.return_date else '-'))
            status_item = QTableWidgetItem(r.status)
            if r.status == 'borrowed':
                status_item.setText('借出中')
                status_item.setForeground(Qt.blue)
            elif r.status == 'overdue':
                status_item.setText('已逾期')
                status_item.setForeground(Qt.red)
            elif r.status == 'returned':
                status_item.setText('已归还')
                status_item.setForeground(Qt.green)
            self.history_table.setItem(i, 5, status_item)
            self.history_table.setItem(i, 6, QTableWidgetItem(str(r.book_id)))

    def _export_rank(self):
        from PySide6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(self, '导出借阅排行', 'borrow_rank.csv', 'CSV (*.csv)')
        if not path:
            return
        data = []
        for row in range(self.rank_table.rowCount()):
            row_data = []
            for col in range(self.rank_table.columnCount()):
                item = self.rank_table.item(row, col)
                row_data.append(item.text() if item else '')
            data.append(row_data)
        if export_to_csv(data, ['排名', '书名', '作者', 'ISBN', '借阅次数'], path):
            QMessageBox.information(self, '成功', f'已导出到: {path}')
