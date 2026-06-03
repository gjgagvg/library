# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                                QTableWidget, QTableWidgetItem, QHeaderView,
                                QLineEdit, QComboBox, QLabel, QMessageBox,
                                QDialog, QFormLayout, QFileDialog, QGroupBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap
from models import Book
import os


class BookDialog(QDialog):
    def __init__(self, parent=None, book=None):
        super().__init__(parent)
        self.book = book
        self.cover_path = book.cover_path if book else ''
        is_edit = book is not None
        self.setWindowTitle('编辑图书' if is_edit else '新增图书')
        self.setFixedSize(420, 460)
        self.setStyleSheet('background-color: #ffffff;')
        self._init_ui(is_edit)

    def _init_ui(self, is_edit):
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(8)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText('请输入书名')
        self.title_input.setFont(QFont('Microsoft YaHei', 10))
        self.title_input.setStyleSheet('padding: 5px; border: 1px solid #ddd; border-radius: 3px;')
        form.addRow('书名:', self.title_input)

        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText('请输入作者')
        self.author_input.setFont(QFont('Microsoft YaHei', 10))
        self.author_input.setStyleSheet('padding: 5px; border: 1px solid #ddd; border-radius: 3px;')
        form.addRow('作者:', self.author_input)

        self.publisher_input = QLineEdit()
        self.publisher_input.setPlaceholderText('请输入出版社')
        self.publisher_input.setFont(QFont('Microsoft YaHei', 10))
        self.publisher_input.setStyleSheet('padding: 5px; border: 1px solid #ddd; border-radius: 3px;')
        form.addRow('出版社:', self.publisher_input)

        self.pub_date_input = QLineEdit()
        self.pub_date_input.setPlaceholderText('如 2023-01-15')
        self.pub_date_input.setFont(QFont('Microsoft YaHei', 10))
        self.pub_date_input.setStyleSheet('padding: 5px; border: 1px solid #ddd; border-radius: 3px;')
        form.addRow('出版日期:', self.pub_date_input)

        self.isbn_input = QLineEdit()
        self.isbn_input.setPlaceholderText('请输入ISBN')
        self.isbn_input.setFont(QFont('Microsoft YaHei', 10))
        self.isbn_input.setStyleSheet('padding: 5px; border: 1px solid #ddd; border-radius: 3px;')
        form.addRow('ISBN:', self.isbn_input)

        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText('如 文学、计算机、历史')
        self.category_input.setFont(QFont('Microsoft YaHei', 10))
        self.category_input.setStyleSheet('padding: 5px; border: 1px solid #ddd; border-radius: 3px;')
        form.addRow('分类:', self.category_input)

        self.total_input = QLineEdit()
        self.total_input.setPlaceholderText('请输入总数量')
        self.total_input.setFont(QFont('Microsoft YaHei', 10))
        self.total_input.setStyleSheet('padding: 5px; border: 1px solid #ddd; border-radius: 3px;')
        form.addRow('总数量:', self.total_input)

        cover_layout = QHBoxLayout()
        self.cover_label = QLabel('未选择')
        self.cover_label.setStyleSheet('color: #999; font-size: 11px;')
        cover_btn = QPushButton('选择封面')
        cover_btn.setFont(QFont('Microsoft YaHei', 9))
        cover_btn.setStyleSheet('padding: 4px 10px;')
        cover_btn.clicked.connect(self._select_cover)
        cover_layout.addWidget(self.cover_label)
        cover_layout.addWidget(cover_btn)
        form.addRow('封面:', cover_layout)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        btn_layout.setAlignment(Qt.AlignCenter)
        save_btn = QPushButton('保存')
        save_btn.setFixedSize(100, 32)
        save_btn.setFont(QFont('Microsoft YaHei', 10))
        save_btn.setStyleSheet('''
            QPushButton {background-color: #27ae60; color: white; border: none; border-radius: 3px;}
            QPushButton:hover {background-color: #219a52;}
        ''')
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton('取消')
        cancel_btn.setFixedSize(100, 32)
        cancel_btn.setFont(QFont('Microsoft YaHei', 10))
        cancel_btn.setStyleSheet('''
            QPushButton {background-color: #95a5a6; color: white; border: none; border-radius: 3px;}
            QPushButton:hover {background-color: #7f8c8d;}
        ''')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        if is_edit and self.book:
            self.title_input.setText(self.book.title)
            self.author_input.setText(self.book.author)
            self.publisher_input.setText(self.book.publisher)
            self.pub_date_input.setText(self.book.pub_date)
            self.isbn_input.setText(self.book.isbn)
            self.category_input.setText(self.book.category)
            self.total_input.setText(str(self.book.total))
            if self.book.cover_path:
                self.cover_label.setText(os.path.basename(self.book.cover_path))

        self.setLayout(layout)

    def _select_cover(self):
        path, _ = QFileDialog.getOpenFileName(self, '选择封面图片', '',
            'Images (*.png *.jpg *.jpeg *.bmp *.gif)')
        if path:
            self.cover_path = path
            self.cover_label.setText(os.path.basename(path))

    def _save(self):
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, '提示', '请输入书名')
            return
        try:
            total = int(self.total_input.text().strip() or '0')
        except ValueError:
            QMessageBox.warning(self, '提示', '总数量请输入数字')
            return
        self.result_book = Book(
            book_id=self.book.id if self.book else None,
            title=title,
            author=self.author_input.text().strip(),
            publisher=self.publisher_input.text().strip(),
            pub_date=self.pub_date_input.text().strip(),
            isbn=self.isbn_input.text().strip(),
            category=self.category_input.text().strip(),
            stock=total if not self.book else (self.book.stock + (total - self.book.total)),
            total=total,
            cover_path=self.cover_path
        )
        self.accept()


class BookManagerWidget(QWidget):
    book_changed = Signal()

    def __init__(self, db_manager, is_admin=True):
        super().__init__()
        self.db = db_manager
        self.is_admin = is_admin
        self._init_ui()
        self.refresh_table()

    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(8)

        search_layout = QHBoxLayout()
        search_label = QLabel('搜索:')
        search_label.setFont(QFont('Microsoft YaHei', 10))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('输入关键词搜索...')
        self.search_input.setFont(QFont('Microsoft YaHei', 10))
        self.search_input.setStyleSheet('padding: 6px; border: 1px solid #bdc3c7; border-radius: 4px;')
        self.search_input.returnPressed.connect(self._search)
        self.search_by = QComboBox()
        self.search_by.addItems(['书名', '作者', 'ISBN', '分类'])
        self.search_by.setFont(QFont('Microsoft YaHei', 10))
        search_btn = QPushButton('搜索')
        search_btn.setFont(QFont('Microsoft YaHei', 10))
        search_btn.setStyleSheet('''
            QPushButton {background-color: #3498db; color: white; border: none; border-radius: 4px; padding: 6px 14px;}
            QPushButton:hover {background-color: #2980b9;}
        ''')
        search_btn.clicked.connect(self._search)
        refresh_btn = QPushButton('刷新')
        refresh_btn.setFont(QFont('Microsoft YaHei', 10))
        refresh_btn.setStyleSheet('''
            QPushButton {background-color: #95a5a6; color: white; border: none; border-radius: 4px; padding: 6px 14px;}
            QPushButton:hover {background-color: #7f8c8d;}
        ''')
        refresh_btn.clicked.connect(self.refresh_table)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_by)
        search_layout.addWidget(search_btn)
        search_layout.addWidget(refresh_btn)
        layout.addLayout(search_layout)

        if self.is_admin:
            btn_layout = QHBoxLayout()
            add_btn = QPushButton('+ 新增图书')
            add_btn.setFont(QFont('Microsoft YaHei', 10))
            add_btn.setStyleSheet('''
                QPushButton {background-color: #27ae60; color: white; border: none; border-radius: 4px; padding: 6px 14px;}
                QPushButton:hover {background-color: #219a52;}
            ''')
            add_btn.clicked.connect(self._add_book)
            edit_btn = QPushButton('编辑选中')
            edit_btn.setFont(QFont('Microsoft YaHei', 10))
            edit_btn.setStyleSheet('''
                QPushButton {background-color: #f39c12; color: white; border: none; border-radius: 4px; padding: 6px 14px;}
                QPushButton:hover {background-color: #d68910;}
            ''')
            edit_btn.clicked.connect(self._edit_book)
            del_btn = QPushButton('删除选中')
            del_btn.setFont(QFont('Microsoft YaHei', 10))
            del_btn.setStyleSheet('''
                QPushButton {background-color: #e74c3c; color: white; border: none; border-radius: 4px; padding: 6px 14px;}
                QPushButton:hover {background-color: #c0392b;}
            ''')
            del_btn.clicked.connect(self._delete_book)
            btn_layout.addWidget(add_btn)
            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(del_btn)
            btn_layout.addStretch()
            layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(['ID', '书名', '作者', '出版社', '出版日期', 'ISBN', '分类', '库存'])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setFont(QFont('Microsoft YaHei', 9))
        self.table.setStyleSheet('''
            QTableWidget {border: 1px solid #ddd; gridline-color: #eee;}
            QTableWidget::item {padding: 4px;}
            QHeaderView::section {background-color: #ecf0f1; padding: 6px; font-weight: bold; border: none; border-bottom: 2px solid #bdc3c7;}
        ''')
        self.table.setColumnHidden(0, True)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def refresh_table(self):
        keyword = self.search_input.text().strip()
        if keyword:
            mapping = {'书名': 'title', '作者': 'author', 'ISBN': 'isbn', '分类': 'category'}
            books = self.db.search_books(keyword, mapping[self.search_by.currentText()])
        else:
            books = self.db.get_all_books()
        self._populate_table(books)

    def _search(self):
        self.refresh_table()

    def _populate_table(self, books):
        self.table.setRowCount(len(books))
        for row, book in enumerate(books):
            self.table.setItem(row, 0, QTableWidgetItem(str(book.id)))
            self.table.setItem(row, 1, QTableWidgetItem(book.title))
            self.table.setItem(row, 2, QTableWidgetItem(book.author if book.author else '-'))
            self.table.setItem(row, 3, QTableWidgetItem(book.publisher if book.publisher else '-'))
            self.table.setItem(row, 4, QTableWidgetItem(book.pub_date if book.pub_date else '-'))
            self.table.setItem(row, 5, QTableWidgetItem(book.isbn if book.isbn else '-'))
            self.table.setItem(row, 6, QTableWidgetItem(book.category if book.category else '-'))
            stock_item = QTableWidgetItem(str(book.stock))
            if book.stock <= 3:
                stock_item.setForeground(Qt.red)
            self.table.setItem(row, 7, stock_item)

    def _add_book(self):
        dialog = BookDialog(self)
        if dialog.exec() == QDialog.Accepted:
            book = dialog.result_book
            if self.db.add_book(book):
                QMessageBox.information(self, '成功', '图书添加成功')
                self.refresh_table()
                self.book_changed.emit()
            else:
                QMessageBox.warning(self, '失败', '添加失败，ISBN可能重复')

    def _edit_book(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, '提示', '请先选择要编辑的图书')
            return
        book_id = int(self.table.item(row, 0).text())
        book = self.db.get_book_by_id(book_id)
        if not book:
            return
        dialog = BookDialog(self, book)
        if dialog.exec() == QDialog.Accepted:
            self.db.update_book(dialog.result_book)
            QMessageBox.information(self, '成功', '图书更新成功')
            self.refresh_table()
            self.book_changed.emit()

    def _delete_book(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, '提示', '请先选择要删除的图书')
            return
        book_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(self, '确认删除', '确定要删除该图书吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_book(book_id)
            QMessageBox.information(self, '成功', '图书已删除')
            self.refresh_table()
            self.book_changed.emit()
