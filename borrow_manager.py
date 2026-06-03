# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                                QTableWidget, QTableWidgetItem, QHeaderView,
                                QComboBox, QLabel, QMessageBox, QGroupBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class BorrowManagerWidget(QWidget):
    borrow_changed = Signal()

    def __init__(self, db_manager, current_user):
        super().__init__()
        self.db = db_manager
        self.current_user = current_user
        self._init_ui()
        self.refresh_all()

    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        borrow_group = QGroupBox('借书操作')
        borrow_group.setFont(QFont('Microsoft YaHei', 11, QFont.Bold))
        borrow_group.setStyleSheet('QGroupBox {border: 1px solid #ddd; border-radius: 6px; margin-top: 10px; padding-top: 16px;}')
        borrow_layout = QVBoxLayout()

        row1 = QHBoxLayout()
        row1.addWidget(QLabel('选择借阅人:'))
        self.user_combo = QComboBox()
        self.user_combo.setMinimumWidth(180)
        self.user_combo.setFont(QFont('Microsoft YaHei', 10))
        row1.addWidget(self.user_combo)
        row1.addWidget(QLabel('选择图书:'))
        self.book_combo = QComboBox()
        self.book_combo.setMinimumWidth(250)
        self.book_combo.setFont(QFont('Microsoft YaHei', 10))
        row1.addWidget(self.book_combo)
        borrow_btn = QPushButton('确认借阅')
        borrow_btn.setFont(QFont('Microsoft YaHei', 10))
        borrow_btn.setStyleSheet('''
            QPushButton {background-color: #3498db; color: white; border: none; border-radius: 4px; padding: 8px 16px;}
            QPushButton:hover {background-color: #2980b9;}
        ''')
        borrow_btn.clicked.connect(self._borrow)
        row1.addWidget(borrow_btn)
        row1.addStretch()
        borrow_layout.addLayout(row1)

        borrow_group.setLayout(borrow_layout)
        layout.addWidget(borrow_group)

        return_group = QGroupBox('还书操作')
        return_group.setFont(QFont('Microsoft YaHei', 11, QFont.Bold))
        return_group.setStyleSheet('QGroupBox {border: 1px solid #ddd; border-radius: 6px; margin-top: 10px; padding-top: 16px;}')
        return_layout = QVBoxLayout()

        row2 = QHBoxLayout()
        row2.addWidget(QLabel('筛选状态:'))
        self.status_filter = QComboBox()
        self.status_filter.addItems(['全部', '借出中', '已逾期', '已归还'])
        self.status_filter.setFont(QFont('Microsoft YaHei', 10))
        self.status_filter.currentIndexChanged.connect(self._filter_changed)
        row2.addWidget(self.status_filter)
        row2.addStretch()
        return_btn = QPushButton('归还选中')
        return_btn.setFont(QFont('Microsoft YaHei', 10))
        return_btn.setStyleSheet('''
            QPushButton {background-color: #27ae60; color: white; border: none; border-radius: 4px; padding: 8px 16px;}
            QPushButton:hover {background-color: #219a52;}
        ''')
        return_btn.clicked.connect(self._return_book)
        row2.addWidget(return_btn)
        return_layout.addLayout(row2)

        self.record_table = QTableWidget()
        self.record_table.setColumnCount(8)
        self.record_table.setHorizontalHeaderLabels(['记录ID', '借阅人', '书名', '借阅日期', '应还日期', '归还日期', '状态', '图书ID'])
        self.record_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.record_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.record_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.record_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.record_table.setAlternatingRowColors(True)
        self.record_table.setFont(QFont('Microsoft YaHei', 9))
        self.record_table.setStyleSheet('''
            QTableWidget {border: 1px solid #ddd; gridline-color: #eee;}
            QTableWidget::item {padding: 4px;}
            QHeaderView::section {background-color: #ecf0f1; padding: 6px; font-weight: bold; border: none; border-bottom: 2px solid #bdc3c7;}
        ''')
        self.record_table.setColumnHidden(0, True)
        self.record_table.setColumnHidden(7, True)
        return_layout.addWidget(self.record_table)

        return_group.setLayout(return_layout)
        layout.addWidget(return_group)

        self.setLayout(layout)

    def refresh_all(self):
        self._refresh_users()
        self._refresh_books()
        self._refresh_records()

    def _refresh_users(self):
        self.user_combo.clear()
        users = self.db.get_all_users()
        if self.current_user.role == 'user':
            self.user_combo.addItem(f'{self.current_user.real_name} ({self.current_user.student_id})', self.current_user.id)
            self.user_combo.setEnabled(False)
        else:
            for u in users:
                self.user_combo.addItem(f'{u.real_name} ({u.student_id})', u.id)

    def _refresh_books(self):
        self.book_combo.clear()
        books = self.db.get_all_books()
        for b in books:
            if b.stock > 0:
                self.book_combo.addItem(f'{b.title} - {b.author} (库存:{b.stock})', b.id)

    def _refresh_records(self):
        filter_map = {'全部': 'all', '借出中': 'borrowed', '已逾期': 'overdue', '已归还': 'returned'}
        status = filter_map[self.status_filter.currentText()]
        if self.current_user.role == 'admin':
            records = self.db.get_borrow_records(status)
        else:
            records = self.db.get_user_borrow_records(self.current_user.id)
            if status != 'all':
                records = [r for r in records if r.status == status]
        self._populate_records(records)

    def _populate_records(self, records):
        self.record_table.setRowCount(len(records))
        for row, r in enumerate(records):
            self.record_table.setItem(row, 0, QTableWidgetItem(str(r.id)))
            self.record_table.setItem(row, 1, QTableWidgetItem(r.user_name if r.user_name else str(r.user_id)))
            self.record_table.setItem(row, 2, QTableWidgetItem(r.book_title))
            self.record_table.setItem(row, 3, QTableWidgetItem(r.borrow_date))
            self.record_table.setItem(row, 4, QTableWidgetItem(r.due_date))
            self.record_table.setItem(row, 5, QTableWidgetItem(r.return_date if r.return_date else '-'))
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
            self.record_table.setItem(row, 6, status_item)
            self.record_table.setItem(row, 7, QTableWidgetItem(str(r.book_id)))

    def _borrow(self):
        if self.user_combo.count() == 0 or self.book_combo.count() == 0:
            QMessageBox.warning(self, '提示', '没有可用的用户或图书')
            return
        user_id = self.user_combo.currentData()
        book_id = self.book_combo.currentData()
        success, msg = self.db.borrow_book(user_id, book_id)
        if success:
            QMessageBox.information(self, '成功', msg)
            self.refresh_all()
            self.borrow_changed.emit()
        else:
            QMessageBox.warning(self, '失败', msg)

    def _return_book(self):
        row = self.record_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, '提示', '请先选择要归还的借阅记录')
            return
        status = self.record_table.item(row, 6).text()
        if status in ('已归还',):
            QMessageBox.warning(self, '提示', '该书已归还')
            return
        record_id = int(self.record_table.item(row, 0).text())
        success, msg = self.db.return_book(record_id)
        if success:
            QMessageBox.information(self, '成功', msg)
            self.refresh_all()
            self.borrow_changed.emit()
        else:
            QMessageBox.warning(self, '失败', msg)

    def _filter_changed(self):
        self._refresh_records()
