# -*- coding: utf-8 -*-
import sys
import os

from PySide6.QtWidgets import QApplication

from database import DatabaseManager
from login_window import LoginWindow
from main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'library.db')
    db = DatabaseManager(db_path)
    db.init_db()

    current_user = {'user': None}

    def on_login_success(user):
        current_user['user'] = user
        login_window.close()
        main_win = MainWindow(db, user)
        main_win.show()

    login_window = LoginWindow(db)
    login_window.login_success.connect(on_login_success)
    login_window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
