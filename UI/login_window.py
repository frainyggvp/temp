import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QLineEdit, QFormLayout, QMessageBox, QWidget
)
from PyQt6.QtGui import QIcon, QPixmap, QFont, QPainter, QBrush
from PyQt6.QtCore import Qt
from config_ui import APP_ICON_ICO, APP_ICON_PNG, APP_LOGO
from config_db import get_connection

from UI.style_config import (
    COLOR_MAIN_BG, COLOR_EXTRA_BG,
    COLOR_ACCENT, COLOR_TEXT,
    FONT_FAMILY, COLOR_TEXT_LIGHT
)


def make_circle_pixmap(pixmap, size):
    """Преобразует исходный QPixmap в круглое изображение заданного размера."""
    if pixmap.isNull():
        return QPixmap()

    src_w = pixmap.width()
    src_h = pixmap.height()
    crop_size = min(src_w, src_h)
    crop_x = (src_w - crop_size) // 2
    crop_y = (src_h - crop_size) // 2

    cropped = pixmap.copy(crop_x, crop_y, crop_size, crop_size)
    scaled = cropped.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation)

    circle_pixmap = QPixmap(size, size)
    circle_pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(circle_pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QBrush(scaled))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(0, 0, size, size)
    painter.end()
    return circle_pixmap


def apply_button_style(button, is_primary=False):
    """Единый стиль для кнопок."""
    if is_primary:
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT};
                color: {COLOR_TEXT_LIGHT};
                border: none;
                border-radius: 12px;
                padding: 10px 20px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #0000cc;
            }}
            QPushButton:pressed {{
                background-color: #000099;
            }}
        """)
    else:
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_EXTRA_BG};
                color: {COLOR_TEXT};
                border: 2px solid {COLOR_ACCENT};
                border-radius: 12px;
                padding: 10px 20px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #e6f2ff;
                border: 2px solid #0000cc;
            }}
            QPushButton:pressed {{
                background-color: #cce6ff;
            }}
        """)


# === ОКНО ВВОДА ЛОГИНА/ПАРОЛЯ ===
class LoginFormDialog(QDialog):
    """Модальное окно ввода логина и пароля (вызывается из LoginDialog)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_data = None
        self.setWindowTitle("Авторизация — ЧитайКнигу")
        self.setFixedSize(480, 500)  # чуть увеличил для воздуха
        self.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setFont(QFont(FONT_FAMILY, 10))

        if os.path.exists(APP_ICON_ICO):
            self.setWindowIcon(QIcon(APP_ICON_ICO))
        elif os.path.exists(APP_ICON_PNG):
            self.setWindowIcon(QIcon(APP_ICON_PNG))

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 30, 40, 30)

        # Логотип
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if os.path.exists(APP_LOGO):
            pix = QPixmap(APP_LOGO)
            if not pix.isNull():
                circle_pix = make_circle_pixmap(pix, 90)
                logo_label.setPixmap(circle_pix)
        else:
            logo_label.setText("🏢")
            logo_label.setFont(QFont(FONT_FAMILY, 45))
            logo_label.setStyleSheet(f"color: {COLOR_ACCENT};")
        main_layout.addWidget(logo_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # Заголовок
        title = QLabel("Вход в систему")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont(FONT_FAMILY, 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COLOR_ACCENT}; margin-top: 5px; margin-bottom: 10px;")
        main_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        # Форма ввода
        form_container = QWidget()
        form_container.setStyleSheet(f"""
            QWidget {{
                background-color: {COLOR_EXTRA_BG};
                border-radius: 16px;
            }}
        """)
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(15)
        form_layout.setContentsMargins(25, 25, 25, 25)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        label_style = f"color: {COLOR_TEXT}; font-weight: bold; font-size: 11pt;"
        field_style = f"""
            QLineEdit {{
                background-color: {COLOR_MAIN_BG};
                color: {COLOR_TEXT};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 10pt;
                min-width: 220px;
            }}
            QLineEdit:focus {{
                border: 2px solid {COLOR_ACCENT};
            }}
        """

        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("email@example.com")
        self.login_edit.setMinimumHeight(38)
        self.login_edit.setStyleSheet(field_style)

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("••••••••")
        self.password_edit.setMinimumHeight(38)
        self.password_edit.setStyleSheet(field_style)
        self.password_edit.returnPressed.connect(self.login)

        login_label = QLabel("Логин:")
        login_label.setStyleSheet(label_style)
        password_label = QLabel("Пароль:")
        password_label.setStyleSheet(label_style)

        form_layout.addRow(login_label, self.login_edit)
        form_layout.addRow(password_label, self.password_edit)

        main_layout.addWidget(form_container, alignment=Qt.AlignmentFlag.AlignCenter)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(25)

        btn_ok = QPushButton("Войти")
        btn_ok.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ok.setMinimumHeight(42)
        btn_ok.setMinimumWidth(130)
        apply_button_style(btn_ok, is_primary=True)
        btn_ok.clicked.connect(self.login)

        btn_cancel = QPushButton("Отмена")
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setMinimumHeight(42)
        btn_cancel.setMinimumWidth(130)
        apply_button_style(btn_cancel, is_primary=False)
        btn_cancel.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(btn_ok)
        btn_layout.addWidget(btn_cancel)
        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        self.login_edit.setFocus()

    def login(self):
        login = self.login_edit.text().strip()
        password = self.password_edit.text()

        if not login:
            QMessageBox.warning(self, "Предупреждение", "Введите логин (email).")
            self.login_edit.setFocus()
            return
        if not password:
            QMessageBox.warning(self, "Предупреждение", "Введите пароль.")
            self.password_edit.setFocus()
            return

        try:
            conn = get_connection()
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT id, full_name, role_id, password FROM users WHERE login = ?",
                    (login,)
                )
                user = cur.fetchone()
                if not user:
                    QMessageBox.critical(self, "Ошибка", f"Пользователь «{login}» не найден.")
                    return
                if user['password'] != password:
                    QMessageBox.critical(self, "Ошибка", "Неверный пароль.")
                    self.password_edit.clear()
                    self.password_edit.setFocus()
                    return
                cur.execute("SELECT name FROM roles WHERE id = ?", (user['role_id'],))
                role = cur.fetchone()
                self.user_data = {
                    'id': user['id'],
                    'full_name': user['full_name'],
                    'role_name': role['name'] if role else 'Гость'
                }
                self.accept()
            finally:
                conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось подключиться к базе данных:\n{e}")


# === СТАРТОВОЕ ОКНО (ВОЙТИ / ГОСТЬ) ===
class LoginDialog(QDialog):
    """Стартовое окно: выбор между «Войти» и «Гость»."""

    def __init__(self):
        super().__init__()
        self.user_data = None

        self.setWindowTitle("ЧитайКнигу — Вход")
        self.setFixedSize(600, 480)  # чуть шире и выше
        self.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setFont(QFont(FONT_FAMILY, 10))

        if os.path.exists(APP_ICON_ICO):
            self.setWindowIcon(QIcon(APP_ICON_ICO))
        elif os.path.exists(APP_ICON_PNG):
            self.setWindowIcon(QIcon(APP_ICON_PNG))

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(25)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if os.path.exists(APP_LOGO):
            pix = QPixmap(APP_LOGO)
            if not pix.isNull():
                circle_pix = make_circle_pixmap(pix, 110)
                logo_label.setPixmap(circle_pix)
        else:
            logo_label.setText("🏢")
            logo_label.setFont(QFont(FONT_FAMILY, 55))
            logo_label.setStyleSheet(f"color: {COLOR_ACCENT};")
        main_layout.addWidget(logo_label, alignment=Qt.AlignmentFlag.AlignCenter)

        welcome_label = QLabel("Добро пожаловать!")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_label.setFont(QFont(FONT_FAMILY, 22, QFont.Weight.Bold))
        welcome_label.setStyleSheet(f"color: {COLOR_ACCENT}; margin-top: 10px; margin-bottom: 5px;")
        main_layout.addWidget(welcome_label, alignment=Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Выберите способ входа")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont(FONT_FAMILY, 13))
        subtitle.setStyleSheet(f"color: {COLOR_TEXT}; margin-bottom: 20px;")
        main_layout.addWidget(subtitle, alignment=Qt.AlignmentFlag.AlignCenter)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(40)

        btn_login = QPushButton("🔐  Войти")
        btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_login.setMinimumHeight(70)
        btn_login.setMinimumWidth(200)
        apply_button_style(btn_login, is_primary=True)
        btn_login.clicked.connect(self.open_login_form)

        btn_guest = QPushButton("👤  Гость")
        btn_guest.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_guest.setMinimumHeight(70)
        btn_guest.setMinimumWidth(200)
        apply_button_style(btn_guest, is_primary=False)
        btn_guest.clicked.connect(self.guest_click)

        btn_layout.addStretch()
        btn_layout.addWidget(btn_login)
        btn_layout.addWidget(btn_guest)
        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        main_layout.addStretch()

    def open_login_form(self):
        dlg = LoginFormDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.user_data = dlg.user_data
            self.accept()

    def guest_click(self):
        self.user_data = {
            'id': None,
            'full_name': 'Гость',
            'role_name': 'Гость'
        }
        self.accept()