import sys
from init_db import create_tables
from import_data import main_import_data
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont, QIcon
from config_ui import APP_ICON_ICO, APP_ICON_PNG
from UI.login_window import LoginDialog
from UI.products_window import ProductsWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Calibri", 10))

    # Установка иконки приложения
    if __import__('os').path.exists(APP_ICON_ICO):
        app.setWindowIcon(QIcon(APP_ICON_ICO))
    elif __import__('os').path.exists(APP_ICON_PNG):
        app.setWindowIcon(QIcon(APP_ICON_PNG))

    login = LoginDialog()
    if not login.exec():
        sys.exit(0)

    window = ProductsWindow(login.user_data)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    create_tables()
    main_import_data()
    main()