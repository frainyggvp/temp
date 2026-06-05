import os
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QIcon, QPalette
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QComboBox, QLineEdit, QDateEdit, QFormLayout,
    QScrollArea, QFrame, QWidget, QGridLayout
)
from config_ui import APP_ICON_ICO, APP_ICON_PNG
from config_db import get_connection

from UI.style_config import (
    WHITE, BLUE, BLACK,
    GRAY_LIGHT, GRAY_BORDER, GRAY_BUTTON, FONT
)

BTN_BLUE = f"""
    QPushButton {{
        background-color: {BLUE};
        color: {WHITE};
        border: none;
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: bold;
        font-family: {FONT};
        min-height: 36px;
    }}
    QPushButton:hover {{ background-color: #0000CC; }}
"""

BTN_WHITE = f"""
    QPushButton {{
        background-color: {WHITE};
        color: {BLACK};
        border: 1px solid {BLUE};
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: bold;
        font-family: {FONT};
        min-height: 36px;
    }}
    QPushButton:hover {{ background-color: {GRAY_LIGHT}; }}
"""

BTN_GRAY = f"""
    QPushButton {{
        background-color: {GRAY_BUTTON};
        color: {BLACK};
        border: none;
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: bold;
        font-family: {FONT};
        min-height: 36px;
    }}
    QPushButton:hover {{ background-color: #CCCCCC; }}
"""


class OrdersDialog(QDialog):
    def __init__(self, user_data, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.selected_order_id = None
        self.setWindowTitle("Заказы — ЧитайКнигу")
        self.resize(1100, 750)
        self.setStyleSheet(f"QDialog {{ background-color: {WHITE}; }}")
        self.setFont(QFont(FONT, 10))

        if os.path.exists(APP_ICON_ICO):
            self.setWindowIcon(QIcon(APP_ICON_ICO))
        elif os.path.exists(APP_ICON_PNG):
            self.setWindowIcon(QIcon(APP_ICON_PNG))

        root = QVBoxLayout(self)
        root.setContentsMargins(25, 25, 25, 25)
        root.setSpacing(15)

        header = QHBoxLayout()
        title = QLabel("Заказы")
        title.setFont(QFont(FONT, 20, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {BLUE};")
        header.addWidget(title)
        header.addStretch()

        user_info = QHBoxLayout()
        user_info.setSpacing(10)
        self.user_label = QLabel(user_data['full_name'])
        self.user_label.setFont(QFont(FONT, 11, QFont.Weight.Bold))
        self.user_label.setStyleSheet(f"color: {BLACK};")
        self.role_label = QLabel(f"({user_data['role_name']})")
        self.role_label.setFont(QFont(FONT, 10))
        self.role_label.setStyleSheet("color: #555555;")
        user_info.addWidget(self.user_label)
        user_info.addWidget(self.role_label)

        btn_logout = QPushButton("Выход")
        btn_logout.setFont(QFont(FONT, 10, QFont.Weight.Bold))
        btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_logout.setFixedHeight(36)
        btn_logout.setStyleSheet(f"""
            QPushButton {{
                background-color: {BLUE};
                color: {WHITE};
                border: none;
                border-radius: 8px;
                padding: 6px 20px;
            }}
            QPushButton:hover {{ background-color: #0000cc; }}
        """)
        btn_logout.clicked.connect(self.logout)

        header.addLayout(user_info)
        header.addWidget(btn_logout)
        root.addLayout(header)

        # ========== КНОПКИ ДЛЯ АДМИНИСТРАТОРА ==========
        admin_buttons = QHBoxLayout()
        admin_buttons.setSpacing(15)
        self.btn_add = QPushButton("➕ Добавить заказ")
        self.btn_add.setStyleSheet(BTN_BLUE)
        self.btn_edit = QPushButton("✏️ Редактировать")
        self.btn_edit.setStyleSheet(BTN_WHITE)
        self.btn_delete = QPushButton("🗑️ Удалить")
        self.btn_delete.setStyleSheet(BTN_WHITE)

        self.btn_add.clicked.connect(self.add_order)
        self.btn_edit.clicked.connect(self.edit_order)
        self.btn_delete.clicked.connect(self.delete_order)

        admin_buttons.addWidget(self.btn_add)
        admin_buttons.addWidget(self.btn_edit)
        admin_buttons.addWidget(self.btn_delete)
        admin_buttons.addStretch()
        root.addLayout(admin_buttons)

        # ========== ОБЛАСТЬ КАРТОЧЕК ==========
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        self.cards_container = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setSpacing(16)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.addStretch()
        self.scroll_area.setWidget(self.cards_container)
        root.addWidget(self.scroll_area)

        is_admin = self.user_data['role_name'] == "Администратор"
        self.btn_add.setVisible(is_admin)
        self.btn_edit.setVisible(is_admin)
        self.btn_delete.setVisible(is_admin)

        self.load_orders()

    def logout(self):
        """Возврат к окну входа."""
        self.close()
        from UI.login_window import LoginDialog
        dlg = LoginDialog()
        if dlg.exec():
            from UI.products_window import ProductsWindow
            self.next_window = ProductsWindow(dlg.user_data)
            self.next_window.show()

    def load_orders(self):
        self.selected_order_id = None
        while self.cards_layout.count() > 1:
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT o.id, o.order_number, o.status, o.order_date,
                       o.delivery_date, o.pickup_code, pp.address
                FROM orders o
                LEFT JOIN pickup_points pp ON pp.id = o.pickup_point_id
                ORDER BY o.order_number
            """)
            rows = [dict(row) for row in cur.fetchall()]
            for idx, order in enumerate(reversed(rows)):
                card = self.create_order_card(order)
                self.cards_layout.insertWidget(idx, card)
        finally:
            conn.close()

    def create_order_card(self, order):
        """Карточка заказа с улучшенным дизайном (плоский стиль, тень)."""
        card = QFrame()
        card.setFrameShape(QFrame.Shape.NoFrame)
        card.setStyleSheet("""
            QFrame {
                background: #FFFFFF;
                border: 1px solid #DADADA;
                border-radius: 12px;
            }
            QFrame:hover {
                border: 1px solid #0000FF;
                background-color: #FCFCFF;
            }
        """)
        card_layout = QHBoxLayout(card)
        card_layout.setSpacing(0)
        card_layout.setContentsMargins(16, 16, 16, 16)

        info_block = QFrame()
        info_block.setStyleSheet("background: transparent; border: none;")
        info_layout = QVBoxLayout(info_block)
        info_layout.setSpacing(8)
        info_layout.setContentsMargins(0, 0, 0, 0)

        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT p.article, p.name, oi.quantity
                FROM order_items oi
                JOIN products p ON p.id = oi.product_id
                WHERE oi.order_id = ?
            """, (order["id"],))
            items = cur.fetchall()
            
            # ИСПРАВЛЕНО: более информативное отображение товаров
            articles_text = "\n".join([f"📚 {r['article']} - {r['name']} ({r['quantity']} шт.)" for r in items])
        finally:
            conn.close()

        # Заголовок раздела товаров
        lbl_products_title = QLabel("Товары в заказе")
        lbl_products_title.setFont(QFont(FONT, 10, QFont.Weight.Bold))
        lbl_products_title.setStyleSheet(f"color: {BLACK};")
        info_layout.addWidget(lbl_products_title)

        lbl_articles = QLabel(articles_text if articles_text else "—")
        lbl_articles.setFont(QFont(FONT, 11))
        lbl_articles.setStyleSheet(f"color: {BLACK};")
        lbl_articles.setWordWrap(True)
        info_layout.addWidget(lbl_articles)

        info_layout.addSpacing(10)

        lbl_status_title = QLabel("Статус заказа")
        lbl_status_title.setFont(QFont(FONT, 10, QFont.Weight.Bold))
        lbl_status_title.setStyleSheet(f"color: {BLACK};")
        info_layout.addWidget(lbl_status_title)

        status_map = {'new': 'Новый', 'completed': 'Завершён', 'cancelled': 'Отменён'}
        status_text = status_map.get(order["status"], order["status"])
        lbl_status = QLabel(status_text)
        lbl_status.setFont(QFont(FONT, 11))
        lbl_status.setStyleSheet(f"color: {BLACK};")
        info_layout.addWidget(lbl_status)

        info_layout.addSpacing(10)

        lbl_address_title = QLabel("Адрес пункта выдачи")
        lbl_address_title.setFont(QFont(FONT, 10, QFont.Weight.Bold))
        lbl_address_title.setStyleSheet(f"color: {BLACK};")
        info_layout.addWidget(lbl_address_title)

        lbl_address = QLabel(order["address"] if order["address"] else "—")
        lbl_address.setFont(QFont(FONT, 11))
        lbl_address.setStyleSheet(f"color: {BLACK};")
        lbl_address.setWordWrap(True)
        info_layout.addWidget(lbl_address)

        info_layout.addSpacing(10)

        lbl_date_title = QLabel("Дата заказа")
        lbl_date_title.setFont(QFont(FONT, 10, QFont.Weight.Bold))
        lbl_date_title.setStyleSheet(f"color: {BLACK};")
        info_layout.addWidget(lbl_date_title)

        lbl_date = QLabel(str(order["order_date"]) if order["order_date"] else "—")
        lbl_date.setFont(QFont(FONT, 11))
        lbl_date.setStyleSheet(f"color: {BLACK};")
        info_layout.addWidget(lbl_date)

        info_layout.addStretch()
        card_layout.addWidget(info_block, stretch=3)

        delivery_block = QFrame()
        delivery_block.setStyleSheet("""
            QFrame {
                background: transparent;
                border: none;
                border-left: 1px solid #DADADA;
            }
        """)
        delivery_layout = QVBoxLayout(delivery_block)
        delivery_layout.setSpacing(8)
        delivery_layout.setContentsMargins(10, 0, 10, 0)

        delivery_layout.addStretch()
        lbl_delivery_title = QLabel("Дата доставки")
        lbl_delivery_title.setFont(QFont(FONT, 10, QFont.Weight.Bold))
        lbl_delivery_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_delivery_title.setStyleSheet(f"color: {BLACK};")
        delivery_layout.addWidget(lbl_delivery_title)

        lbl_delivery = QLabel(str(order["delivery_date"]) if order["delivery_date"] else "—")
        lbl_delivery.setFont(QFont(FONT, 16, QFont.Weight.Bold))
        lbl_delivery.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_delivery.setStyleSheet(f"color: {BLACK};")
        delivery_layout.addWidget(lbl_delivery)
        delivery_layout.addStretch()

        card_layout.addWidget(delivery_block, stretch=1)

        card.order_id = order["id"]

        def select_card(event, oid=order["id"]):
            for i in range(self.cards_layout.count()):
                w = self.cards_layout.itemAt(i).widget()
                if w and hasattr(w, "order_id"):
                    w.setStyleSheet("""
                        QFrame {
                            background: #FFFFFF;
                            border: 1px solid #DADADA;
                            border-radius: 12px;
                        }
                        QFrame:hover {
                            border: 1px solid #0000FF;
                            background-color: #FCFCFF;
                        }
                    """)
            card.setStyleSheet("""
                QFrame {
                    background: #FFFFFF;
                    border: 2px solid #0000FF;
                    border-radius: 12px;
                }
                QFrame:hover {
                    border: 2px solid #0000FF;
                }
            """)
            self.selected_order_id = oid

        card.mousePressEvent = lambda e, oid=order["id"]: select_card(e, oid)

        def double_click_handler(event, oid=order["id"]):
            if self.user_data['role_name'] == "Администратор":
                self.edit_order_by_id(oid)

        card.mouseDoubleClickEvent = double_click_handler
        return card

    def current_order_id(self):
        return self.selected_order_id

    def add_order(self):
        if self.user_data['role_name'] != "Администратор":
            return
        dlg = OrderFormDialog(None, self.user_data)
        if dlg.exec():
            self.load_orders()

    def edit_order(self):
        if self.user_data['role_name'] != "Администратор":
            return
        oid = self.current_order_id()
        if not oid:
            QMessageBox.warning(self, "Внимание", "Выберите заказ для редактирования.\nКликните по карточке.")
            return
        self.edit_order_by_id(oid)

    def edit_order_by_id(self, order_id):
        dlg = OrderFormDialog(order_id, self.user_data)
        if dlg.exec():
            self.load_orders()

    def delete_order(self):
        if self.user_data['role_name'] != "Администратор":
            return
        oid = self.current_order_id()
        if not oid:
            QMessageBox.warning(self, "Внимание", "Выберите заказ для удаления.\nКликните по карточке.")
            return
        if QMessageBox.question(self, "Подтверждение", "Удалить выбранный заказ?\nДанное действие нельзя отменить.") \
                != QMessageBox.StandardButton.Yes:
            return
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM orders WHERE id=?", (oid,))
            conn.commit()
            QMessageBox.information(self, "Успех", "Заказ удалён.")
            self.load_orders()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось удалить заказ:\n{e}")
        finally:
            conn.close()

class OrderFormDialog(QDialog):
    def __init__(self, order_id, user_data):
        super().__init__()
        self.order_id = order_id
        self.user_data = user_data
        self.setWindowTitle("Добавление заказа" if not order_id else "Редактирование заказа")
        self.setMinimumWidth(700)
        self.setMinimumHeight(500)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {WHITE};
            }}
            QLabel {{
                color: {BLACK};
            }}
            QLineEdit, QComboBox, QDateEdit {{
                color: {BLACK};
                background-color: {WHITE};
                border: 1px solid {GRAY_BORDER};
                border-radius: 6px;
                padding: 6px 10px;
                font-family: {FONT};
                font-size: 10pt;
                min-height: 28px;
            }}
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {{
                border: 1px solid {BLUE};
            }}
        """)
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.black)
        palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.black)
        self.setPalette(palette)
        self.setFont(QFont(FONT, 10))

        if os.path.exists(APP_ICON_ICO):
            self.setWindowIcon(QIcon(APP_ICON_ICO))
        elif os.path.exists(APP_ICON_PNG):
            self.setWindowIcon(QIcon(APP_ICON_PNG))

        root = QVBoxLayout(self)
        root.setContentsMargins(30, 30, 30, 30)
        root.setSpacing(20)

        title = QLabel("Добавление заказа" if not order_id else "Редактирование заказа")
        title.setFont(QFont(FONT, 16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {BLUE};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        form_widget = QWidget()
        grid = QGridLayout(form_widget)
        grid.setSpacing(12)
        grid.setContentsMargins(20, 10, 20, 10)

        row = 0
        lbl_articles = QLabel("Артикул заказа:")
        lbl_articles.setStyleSheet(f"color: {BLACK}; font-weight: bold;")
        self.articles_edit = QLineEdit()
        self.articles_edit.setPlaceholderText("A112T4, 2, G843H5, 1")
        grid.addWidget(lbl_articles, row, 0)
        grid.addWidget(self.articles_edit, row, 1)
        row += 1

        lbl_status = QLabel("Статус заказа:")
        lbl_status.setStyleSheet(f"color: {BLACK}; font-weight: bold;")
        self.status_combo = QComboBox()
        self.status_combo.addItem("Новый", "new")
        self.status_combo.addItem("Завершён", "completed")
        self.status_combo.addItem("Отменён", "cancelled")
        grid.addWidget(lbl_status, row, 0)
        grid.addWidget(self.status_combo, row, 1)
        row += 1

        lbl_pickup = QLabel("Адрес пункта выдачи:")
        lbl_pickup.setStyleSheet(f"color: {BLACK}; font-weight: bold;")
        self.pickup_combo = QComboBox()
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT id, address FROM pickup_points ORDER BY id")
            for r in cur.fetchall():
                self.pickup_combo.addItem(r['address'], r['id'])
        finally:
            conn.close()
        grid.addWidget(lbl_pickup, row, 0)
        grid.addWidget(self.pickup_combo, row, 1)
        row += 1

        lbl_order_date = QLabel("Дата заказа:")
        lbl_order_date.setStyleSheet(f"color: {BLACK}; font-weight: bold;")
        self.order_date_edit = QDateEdit()
        self.order_date_edit.setCalendarPopup(True)
        self.order_date_edit.setDisplayFormat("yyyy-MM-dd")
        grid.addWidget(lbl_order_date, row, 0)
        grid.addWidget(self.order_date_edit, row, 1)
        row += 1

        lbl_delivery = QLabel("Дата доставки:")
        lbl_delivery.setStyleSheet(f"color: {BLACK}; font-weight: bold;")
        self.delivery_date_edit = QDateEdit()
        self.delivery_date_edit.setCalendarPopup(True)
        self.delivery_date_edit.setDisplayFormat("yyyy-MM-dd")
        grid.addWidget(lbl_delivery, row, 0)
        grid.addWidget(self.delivery_date_edit, row, 1)
        row += 1

        root.addWidget(form_widget)

        hint = QLabel("💡 Формат артикулов: <b>артикул, количество</b> через запятую.\nПример: A112T4, 2, G843H5, 1")
        hint.setFont(QFont(FONT, 9))
        hint.setStyleSheet(f"color: {BLACK};")
        hint.setWordWrap(True)
        root.addWidget(hint)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        btn_layout.addStretch()
        btn_save = QPushButton("Сохранить")
        btn_save.setStyleSheet(BTN_BLUE)
        btn_save.clicked.connect(self.save_click)
        btn_back = QPushButton("Назад")
        btn_back.setStyleSheet(BTN_GRAY)
        btn_back.clicked.connect(self.reject)
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_back)
        root.addLayout(btn_layout)

        if self.order_id:
            self.load_order()
        else:
            today = QDate.currentDate()
            self.order_date_edit.setDate(today)
            self.delivery_date_edit.setDate(today.addDays(7))

    def _make_label(self, text, style):
        lbl = QLabel(text)
        lbl.setStyleSheet(style)
        return lbl

    def load_order(self):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT o.id, o.order_number, o.status, o.order_date,
                       o.delivery_date, o.pickup_point_id
                FROM orders o WHERE o.id = ?
            """, (self.order_id,))
            row = dict(cur.fetchone())
            cur2 = conn.cursor()
            cur2.execute("""
                SELECT p.article, oi.quantity
                FROM order_items oi
                JOIN products p ON p.id = oi.product_id
                WHERE oi.order_id = ?
            """, (self.order_id,))
            articles = [f"{r['article']}, {r['quantity']}" for r in cur2.fetchall()]
            self.articles_edit.setText(", ".join(articles))
            idx = self.status_combo.findData(row["status"])
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            idx = self.pickup_combo.findData(row["pickup_point_id"])
            if idx >= 0:
                self.pickup_combo.setCurrentIndex(idx)
            if row["order_date"]:
                dt = QDate.fromString(row["order_date"], "yyyy-MM-dd")
                if dt.isValid():
                    self.order_date_edit.setDate(dt)
            if row["delivery_date"]:
                dt = QDate.fromString(row["delivery_date"], "yyyy-MM-dd")
                if dt.isValid():
                    self.delivery_date_edit.setDate(dt)
        finally:
            conn.close()

    def save_click(self):
        articles_text = self.articles_edit.text().strip()
        if not articles_text:
            QMessageBox.warning(self, "Внимание", "Поле «Артикул заказа» не заполнено.\nПример: A112T4, 2, G843H5, 1")
            self.articles_edit.setFocus()
            return
        tokens = [x.strip() for x in articles_text.split(",") if x.strip()]
        if len(tokens) < 2 or len(tokens) % 2 != 0:
            QMessageBox.critical(self, "Ошибка", "Артикулы задаются парами: артикул, количество.\nПример: A112T4, 2, G843H5, 1")
            return
        pairs = []
        for i in range(0, len(tokens), 2):
            try:
                qty = int(tokens[i + 1])
                if qty <= 0:
                    raise ValueError
                pairs.append((tokens[i], qty))
            except ValueError:
                QMessageBox.critical(self, "Ошибка", f"Неверное количество для артикула «{tokens[i]}»: «{tokens[i+1]}».\nКоличество должно быть целым положительным числом.")
                return
        conn = get_connection()
        try:
            cur = conn.cursor()
            if self.order_id:
                cur.execute("""
                    UPDATE orders
                    SET status=?, order_date=?, delivery_date=?, pickup_point_id=?
                    WHERE id=?
                """, (self.status_combo.currentData(),
                      self.order_date_edit.date().toString("yyyy-MM-dd"),
                      self.delivery_date_edit.date().toString("yyyy-MM-dd"),
                      self.pickup_combo.currentData(),
                      self.order_id))
                order_id = self.order_id
                cur.execute("DELETE FROM order_items WHERE order_id=?", (order_id,))
            else:
                cur.execute("SELECT COALESCE(MAX(order_number), 0) + 1 FROM orders")
                order_number = cur.fetchone()[0]
                cur.execute("SELECT COALESCE(MAX(pickup_code), 900) + 1 FROM orders")
                pickup_code = cur.fetchone()[0]
                cur.execute("""
                    INSERT INTO orders (order_number, status, order_date, delivery_date, pickup_point_id, pickup_code)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (order_number, self.status_combo.currentData(),
                      self.order_date_edit.date().toString("yyyy-MM-dd"),
                      self.delivery_date_edit.date().toString("yyyy-MM-dd"),
                      self.pickup_combo.currentData(), pickup_code))
                order_id = cur.lastrowid
            for article, qty in pairs:
                cur.execute("SELECT id FROM products WHERE article=?", (article,))
                product_row = cur.fetchone()
                if not product_row:
                    QMessageBox.critical(self, "Ошибка", f"Артикул «{article}» не найден в базе товаров.")
                    return
                cur.execute("INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                            (order_id, product_row['id'], qty))
            conn.commit()
            QMessageBox.information(self, "Успех", "Заказ успешно сохранён.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось сохранить заказ:\n{e}\n\nПроверьте корректность данных.")
        finally:
            conn.close()