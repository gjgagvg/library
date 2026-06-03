# -*- coding: utf-8 -*-
import sqlite3
from datetime import datetime, timedelta
from models import User, Book, BorrowRecord

DB_PATH = 'library.db'
DEFAULT_BORROW_DAYS = 30
LOW_STOCK_THRESHOLD = 3


class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                real_name TEXT,
                student_id TEXT,
                phone TEXT
            )''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT,
                publisher TEXT,
                pub_date TEXT,
                isbn TEXT UNIQUE,
                category TEXT,
                stock INTEGER DEFAULT 0,
                total INTEGER DEFAULT 0,
                cover_path TEXT
            )''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS borrow_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                borrow_date TEXT NOT NULL,
                due_date TEXT NOT NULL,
                return_date TEXT,
                status TEXT DEFAULT 'borrowed',
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (book_id) REFERENCES books(id)
            )''')
        cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('admin',))
        if cursor.fetchone()[0] == 0:
            cursor.execute('''INSERT INTO users (username, password, role, real_name, student_id, phone)
                VALUES (?, ?, ?, ?, ?, ?)''',
                ('admin', 'admin123', 'admin', '管理员', '000000', '13800000000'))
        cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('user',))
        if cursor.fetchone()[0] == 0:
            cursor.execute('''INSERT INTO users (username, password, role, real_name, student_id, phone)
                VALUES (?, ?, ?, ?, ?, ?)''',
                ('user', 'user123', 'user', '测试用户', '2024001', '13900000001'))
        conn.commit()
        conn.close()

    def authenticate(self, username, password):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
        row = cursor.fetchone()
        conn.close()
        return User.from_row(row) if row else None

    def get_all_users(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users')
        rows = cursor.fetchall()
        conn.close()
        return [User.from_row(row) for row in rows]

    def add_user(self, user):
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute('''INSERT INTO users (username, password, role, real_name, student_id, phone)
                VALUES (?, ?, ?, ?, ?, ?)''',
                (user.username, user.password, user.role, user.real_name, user.student_id, user.phone))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def add_book(self, book):
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute('''INSERT INTO books (title, author, publisher, pub_date, isbn, category, stock, total, cover_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (book.title, book.author, book.publisher, book.pub_date, book.isbn, book.category, book.stock, book.total, book.cover_path))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def update_book(self, book):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''UPDATE books SET title=?, author=?, publisher=?, pub_date=?, isbn=?, category=?, stock=?, total=?, cover_path=? WHERE id=?''',
            (book.title, book.author, book.publisher, book.pub_date, book.isbn, book.category, book.stock, book.total, book.cover_path, book.id))
        conn.commit()
        conn.close()

    def delete_book(self, book_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM books WHERE id = ?', (book_id,))
        conn.commit()
        conn.close()

    def get_all_books(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM books ORDER BY id DESC')
        rows = cursor.fetchall()
        conn.close()
        return [Book.from_row(row) for row in rows]

    def search_books(self, keyword, search_by='title'):
        conn = self.connect()
        cursor = conn.cursor()
        if search_by == 'title':
            cursor.execute('SELECT * FROM books WHERE title LIKE ? ORDER BY id DESC', (f'%{keyword}%',))
        elif search_by == 'author':
            cursor.execute('SELECT * FROM books WHERE author LIKE ? ORDER BY id DESC', (f'%{keyword}%',))
        elif search_by == 'isbn':
            cursor.execute('SELECT * FROM books WHERE isbn LIKE ? ORDER BY id DESC', (f'%{keyword}%',))
        else:
            cursor.execute('SELECT * FROM books WHERE category LIKE ? ORDER BY id DESC', (f'%{keyword}%',))
        rows = cursor.fetchall()
        conn.close()
        return [Book.from_row(row) for row in rows]

    def get_book_by_id(self, book_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM books WHERE id = ?', (book_id,))
        row = cursor.fetchone()
        conn.close()
        return Book.from_row(row) if row else None

    def borrow_book(self, user_id, book_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT stock FROM books WHERE id = ?', (book_id,))
        row = cursor.fetchone()
        if not row or row[0] <= 0:
            conn.close()
            return False, '库存不足'
        borrow_date = datetime.now().strftime('%Y-%m-%d')
        due_date = (datetime.now() + timedelta(days=DEFAULT_BORROW_DAYS)).strftime('%Y-%m-%d')
        cursor.execute('''INSERT INTO borrow_records (user_id, book_id, borrow_date, due_date, status)
            VALUES (?, ?, ?, ?, 'borrowed')''', (user_id, book_id, borrow_date, due_date))
        cursor.execute('UPDATE books SET stock = stock - 1 WHERE id = ?', (book_id,))
        conn.commit()
        conn.close()
        return True, '借阅成功'

    def return_book(self, record_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT book_id, status FROM borrow_records WHERE id = ?', (record_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return False, '记录不存在'
        if row[1] == 'returned':
            conn.close()
            return False, '已归还'
        return_date = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''UPDATE borrow_records SET return_date = ?, status = 'returned' WHERE id = ?''', (return_date, record_id))
        cursor.execute('UPDATE books SET stock = stock + 1 WHERE id = ?', (row[0],))
        conn.commit()
        conn.close()
        return True, '归还成功'

    def get_borrow_records(self, status_filter='all'):
        conn = self.connect()
        cursor = conn.cursor()
        base = '''SELECT br.id, br.user_id, br.book_id, br.borrow_date, br.due_date, br.return_date, br.status,
                   b.title AS book_title, u.real_name AS user_name
            FROM borrow_records br
            JOIN books b ON br.book_id = b.id
            JOIN users u ON br.user_id = u.id'''
        if status_filter == 'borrowed':
            cursor.execute(base + ' WHERE br.status = ? ORDER BY br.id DESC', ('borrowed',))
        elif status_filter == 'overdue':
            cursor.execute(base + ' WHERE br.status = ? ORDER BY br.id DESC', ('overdue',))
        elif status_filter == 'returned':
            cursor.execute(base + ' WHERE br.status = ? ORDER BY br.id DESC', ('returned',))
        else:
            cursor.execute(base + ' ORDER BY br.id DESC')
        rows = cursor.fetchall()
        conn.close()
        return [BorrowRecord.from_row(row) for row in rows]

    def get_user_borrow_records(self, user_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''SELECT br.id, br.user_id, br.book_id, br.borrow_date, br.due_date, br.return_date, br.status,
                   b.title AS book_title
            FROM borrow_records br
            JOIN books b ON br.book_id = b.id
            WHERE br.user_id = ?
            ORDER BY br.id DESC''', (user_id,))
        rows = cursor.fetchall()
        conn.close()
        return [BorrowRecord.from_row(row) for row in rows]

    def update_overdue_status(self):
        conn = self.connect()
        cursor = conn.cursor()
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''UPDATE borrow_records SET status = 'overdue' WHERE status = 'borrowed' AND due_date < ?''', (today,))
        updated = cursor.rowcount
        conn.commit()
        conn.close()
        return updated

    def get_most_borrowed_books(self, limit=10):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''SELECT b.id, b.title, b.author, b.isbn, b.stock, COUNT(br.id) AS borrow_count
            FROM books b
            LEFT JOIN borrow_records br ON b.id = br.book_id
            GROUP BY b.id
            ORDER BY borrow_count DESC
            LIMIT ?''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_low_stock_books(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT id, title, author, isbn, stock FROM books WHERE stock <= ?', (LOW_STOCK_THRESHOLD,))
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_overdue_borrows(self):
        self.update_overdue_status()
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''SELECT br.id, br.user_id, br.book_id, br.borrow_date, br.due_date, br.return_date, br.status,
                   b.title AS book_title, u.real_name AS user_name
            FROM borrow_records br
            JOIN books b ON br.book_id = b.id
            JOIN users u ON br.user_id = u.id
            WHERE br.status = 'overdue'
            ORDER BY br.due_date''')
        rows = cursor.fetchall()
        conn.close()
        return [BorrowRecord.from_row(row) for row in rows]

    def get_user_borrow_history(self, query_user_id):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''SELECT br.id, br.user_id, br.book_id, br.borrow_date, br.due_date, br.return_date, br.status,
                   b.title AS book_title
            FROM borrow_records br JOIN books b ON br.book_id = b.id
            WHERE br.user_id = ? ORDER BY br.borrow_date DESC''', (query_user_id,))
        rows = cursor.fetchall()
        conn.close()
        return [BorrowRecord.from_row(row) for row in rows]

    def get_book_categories(self):
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT DISTINCT category FROM books WHERE category IS NOT NULL AND category != ""')
        rows = cursor.fetchall()
        conn.close()
        return [row[0] for row in rows]
