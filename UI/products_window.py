import os
from PyQt6.QtCore import Qt
from decimal import Decimal
from config_db import get_connection
from PyQt6.QtGui import (
    QFont, QPixmap,
    QIcon, QAction
)
from PyQt6.QtWidgets import (
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QPushButton,
    QMessageBox,
    QScrollArea,
    QComboBox,
    QLineEdit,
    QWidget,
    QFrame,
    QLabel,
    QMenu
)
from config_ui import (
    APP_ICON_ICO,
    APP_ICON_PNG,
    PICTURE_PNG,
    PHOTOS_DIR,
    APP_LOGO
)

from UI.style_config import (
    COLOR_MAIN_BG, COLOR_EXTRA_BG,
    COLOR_ACCENT, COLOR_TEXT,
    FONT_FAMILY, COLOR_TEXT_LIGHT,
    COLOR_DISCOUNT_HIGH_BG, COLOR_STOCK_ZERO_BG,
    COLOR_BORDER
)


class ProductsWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.products = []
        self.product_editor_opened = False

        self.setWindowTitle("Каталог товаров — ЧитайКнигу")
        self.resize(1200, 850)

        if os.path.exists(APP_ICON_ICO):
            self.setWindowIcon(QIcon(APP_ICON_ICO))
        elif os.path.exists(APP_ICON_PNG):
            self.setWindowIcon(QIcon(APP_ICON_PNG))

        self.setFont(QFont(FONT_FAMILY, 10))
        self.setStyleSheet(f"QMainWindow {{ background-color: {COLOR_MAIN_BG}; }}")

        central = QWidget()
        central.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        header = QHBoxLayout()
        brand_layout = QHBoxLayout()
        brand_layout.setSpacing(15)

        logo_label = QLabel()
        if os.path.exists(APP_LOGO):
            pix = QPixmap(APP_LOGO)
            if not pix.isNull():
                scaled = pix.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)
                logo_label.setPixmap(scaled)
        brand_layout.addWidget(logo_label)

        title = QLabel("ООО «ЧитайКнигу»")
        title.setFont(QFont(FONT_FAMILY, 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COLOR_ACCENT};")
        brand_layout.addWidget(title)
        header.addLayout(brand_layout)
        header.addStretch()

        right_layout = QHBoxLayout()
        right_layout.setSpacing(15)
        self.user_label = QLabel(user_data['full_name'])
        self.user_label.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        self.user_label.setStyleSheet(f"color: {COLOR_TEXT};")
        self.role_label = QLabel(f"({user_data['role_name']})")
        self.role_label.setFont(QFont(FONT_FAMILY, 10))
        self.role_label.setStyleSheet("color: #555555;")

        btn_orders = QPushButton("Заказы")
        btn_orders.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        btn_orders.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_orders.setFixedHeight(36)
        btn_orders.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_EXTRA_BG};
                color: {COLOR_TEXT};
                border: 1px solid {COLOR_ACCENT};
                border-radius: 6px;
                padding: 6px 20px;
            }}
            QPushButton:hover {{
                background-color: #cceeff;
            }}
        """)
        btn_orders.clicked.connect(self.open_orders)

        btn_logout = QPushButton("Выход")
        btn_logout.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_logout.setFixedHeight(36)
        btn_logout.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT};
                color: {COLOR_TEXT_LIGHT};
                border: none;
                border-radius: 6px;
                padding: 6px 20px;
            }}
            QPushButton:hover {{
                background-color: #0000cc;
            }}
        """)
        btn_logout.clicked.connect(self.logout)

        right_layout.addWidget(self.user_label)
        right_layout.addWidget(self.role_label)
        right_layout.addWidget(btn_orders)
        right_layout.addWidget(btn_logout)
        header.addLayout(right_layout)
        main_layout.addLayout(header)

        self.filter_wrap = QWidget()
        self.filter_wrap.setStyleSheet(f"""
            QWidget {{
                background-color: {COLOR_MAIN_BG};
                border-radius: 8px;
            }}
            QLabel {{
                color: {COLOR_TEXT};
                font-weight: bold;
                background: transparent;
            }}
            QLineEdit, QComboBox {{
                background-color: {COLOR_MAIN_BG};
                color: {COLOR_TEXT};
                border: 1px solid {COLOR_ACCENT};
                border-radius: 4px;
                padding: 5px;
            }}
        """)
        filter_layout = QHBoxLayout(self.filter_wrap)
        filter_layout.setContentsMargins(15, 10, 15, 10)
        filter_layout.setSpacing(15)

        filter_layout.addWidget(QLabel("Поиск:"))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Артикул, название, категория, производитель...")
        self.search_edit.setFont(QFont(FONT_FAMILY, 10))
        filter_layout.addWidget(self.search_edit)

        filter_layout.addWidget(QLabel("Скидка:"))
        self.disc_combo = QComboBox()
        self.disc_combo.addItems(["Все диапазоны", "0-12,99%", "13-16,99%", "17% и более"])
        self.disc_combo.setFont(QFont(FONT_FAMILY, 10))
        filter_layout.addWidget(self.disc_combo)

        filter_layout.addWidget(QLabel("Сортировка:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Без сортировки", "Цена ↑", "Цена ↓", "Остаток ↑", "Остаток ↓"])
        self.sort_combo.setFont(QFont(FONT_FAMILY, 10))
        filter_layout.addWidget(self.sort_combo)
        filter_layout.addStretch()
        main_layout.addWidget(self.filter_wrap)

        self.admin_wrap = QWidget()
        self.admin_wrap.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        admin_layout = QHBoxLayout(self.admin_wrap)
        admin_layout.setContentsMargins(0, 5, 0, 5)
        admin_layout.setSpacing(15)

        self.btn_add = QPushButton("➕ Добавить книгу")
        self.btn_add.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.setFixedHeight(40)
        self.btn_add.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_ACCENT};
                color: {COLOR_TEXT_LIGHT};
                border: none;
                border-radius: 8px;
                padding: 6px 24px;
            }}
            QPushButton:hover {{
                background-color: #0000cc;
            }}
        """)
        admin_layout.addWidget(self.btn_add)
        admin_layout.addStretch()
        main_layout.addWidget(self.admin_wrap)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        self.products_container = QWidget()
        self.products_layout = QVBoxLayout(self.products_container)
        self.products_layout.setSpacing(16)
        self.products_layout.setContentsMargins(0, 0, 0, 0)
        self.products_layout.addStretch()
        self.scroll_area.setWidget(self.products_container)
        main_layout.addWidget(self.scroll_area)

        self.btn_add.clicked.connect(self.add_product)
        self.search_edit.textChanged.connect(self.apply_filters)
        self.disc_combo.currentTextChanged.connect(self.apply_filters)
        self.sort_combo.currentTextChanged.connect(self.apply_filters)

        self.apply_role_rules()
        self.load_products()

    def apply_role_rules(self):
        advanced = self.user_data['role_name'] in ("Менеджер", "Администратор")
        self.filter_wrap.setVisible(advanced)
        self.admin_wrap.setVisible(self.user_data['role_name'] == "Администратор")
        for widget in self.centralWidget().findChildren(QPushButton):
            if widget.text() == "Заказы":
                widget.setVisible(advanced)

    def load_products(self):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT 
                    p.id, p.article, p.name, p.price, p.discount, p.quantity, p.image_path,
                    p.description,
                    c.name AS category_name,
                    m.name AS manufacturer_name,
                    s.name AS supplier_name,
                    u.name AS unit_name
                FROM products p
                LEFT JOIN categories c ON c.id = p.category_id
                LEFT JOIN manufacturers m ON m.id = p.manufacturer_id
                LEFT JOIN suppliers s ON s.id = p.supplier_id
                LEFT JOIN units u ON u.id = p.unit_id
                ORDER BY p.id
            """)
            self.products = [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()
        self.apply_filters()

    def photo_pixmap(self, photo_file):
        if photo_file and photo_file != "picture.png":
            p = os.path.join(PHOTOS_DIR, photo_file)
            if os.path.exists(p):
                pix = QPixmap(p)
                if not pix.isNull():
                    return pix.scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
        if os.path.exists(PICTURE_PNG):
            pix = QPixmap(PICTURE_PNG)
            return pix.scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
        return QPixmap()

    def apply_filters(self):
        data = list(self.products)
        if self.user_data['role_name'] in ("Менеджер", "Администратор"):
            text = self.search_edit.text().strip().lower()
            disc = self.disc_combo.currentText()
            sort = self.sort_combo.currentText()

            if text:
                def matches(row):
                    fields = [row.get('name'), row.get('article'),
                              row.get('category_name'), row.get('supplier_name')]
                    return any(text in str(f or '').lower() for f in fields)
                data = [x for x in data if matches(x)]

            # ИСПРАВЛЕНО: точное соответствие ТЗ
            if disc == "0-12,99%":
                data = [x for x in data if float(x.get('discount', 0)) < 13]
            elif disc == "13-16,99%":
                data = [x for x in data if 13 <= float(x.get('discount', 0)) < 17]
            elif disc == "17% и более":
                data = [x for x in data if float(x.get('discount', 0)) >= 17]
            # "Все диапазоны" - не фильтруем

            # ИСПРАВЛЕНО: сортировка по возрастанию/убыванию
            if sort == "Цена ↑":
                data.sort(key=lambda r: float(r.get('price', 0)))  # по возрастанию
            elif sort == "Цена ↓":
                data.sort(key=lambda r: float(r.get('price', 0)), reverse=True)  # по убыванию
            elif sort == "Остаток ↑":
                data.sort(key=lambda r: int(r.get('quantity', 0)))  # по возрастанию
            elif sort == "Остаток ↓":
                data.sort(key=lambda r: int(r.get('quantity', 0)), reverse=True)  # по убыванию

        self.display_products(data)

    def display_products(self, products):
        while self.products_layout.count() > 1:
            item = self.products_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for idx, prod in enumerate(products):
            card = self.create_product_card(prod)
            self.products_layout.insertWidget(idx, card)

    def create_product_card(self, prod):
        card = QFrame()
        card.setObjectName("productCard")
        card.setMinimumHeight(180)
        card.setCursor(Qt.CursorShape.PointingHandCursor)

        discount = float(prod.get('discount', 0))
        stock = int(prod.get('quantity', 0))

        base_style = f"""
            QFrame#productCard {{
                background-color: {COLOR_MAIN_BG};
                border: 1px solid {COLOR_BORDER};
                border-radius: 10px;
            }}
            QFrame#productCard:hover {{
                border: 2px solid {COLOR_ACCENT};
            }}
            QWidget {{
                background-color: transparent;
            }}
        """

        # ИСПРАВЛЕНО: порог скидки 25% по ТЗ
        if discount > 25:
            card.setStyleSheet(base_style + f"""
                QFrame#productCard {{
                    background-color: {COLOR_DISCOUNT_HIGH_BG};
                }}
            """)
            is_discount_high = True
            is_stock_zero = False
        elif stock == 0:
            card.setStyleSheet(base_style + f"""
                QFrame#productCard {{
                    background-color: {COLOR_STOCK_ZERO_BG};
                }}
            """)
            is_discount_high = False
            is_stock_zero = True
        else:
            card.setStyleSheet(base_style)
            is_discount_high = False
            is_stock_zero = False

        if is_discount_high:
            text_color = COLOR_TEXT_LIGHT
            accent_color = COLOR_TEXT_LIGHT
            muted_color = COLOR_TEXT_LIGHT
        else:
            text_color = COLOR_TEXT
            accent_color = COLOR_ACCENT
            muted_color = "#555555"

        card_layout = QHBoxLayout(card)
        card_layout.setSpacing(12)
        card_layout.setContentsMargins(12, 12, 12, 12)

        # ---- ФОТО ----
        photo_label = QLabel()
        photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pix = self.photo_pixmap(prod.get("image_path"))
        photo_label.setPixmap(pix if not pix.isNull() else QPixmap())
        photo_label.setFixedSize(160, 120)  # уменьшили
        photo_label.setStyleSheet(f"""
            QLabel {{
                border-radius: 6px;
                background-color: {COLOR_MAIN_BG};
            }}
        """)
        card_layout.addWidget(photo_label)

        # ---- ЦЕНТР ----
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setSpacing(6)
        center_layout.setContentsMargins(0, 0, 0, 0)

        # Категория и название
        title_line = QHBoxLayout()
        cat_label = QLabel(prod.get("category_name") or "Без категории")
        cat_label.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        cat_label.setStyleSheet(f"color: {accent_color};")
        name_label = QLabel(prod.get("name") or "Без названия")
        name_label.setFont(QFont(FONT_FAMILY, 13, QFont.Weight.Bold))
        name_label.setStyleSheet(f"color: {text_color};")
        sep = QLabel("•")
        sep.setFont(QFont(FONT_FAMILY, 12))
        sep.setStyleSheet(f"color: {muted_color};")
        title_line.addWidget(cat_label)
        title_line.addWidget(sep)
        title_line.addWidget(name_label)
        title_line.addStretch()
        center_layout.addLayout(title_line)

        # Описание
        desc_text = prod.get("description") or "Описание отсутствует"
        desc_label = QLabel(desc_text)
        desc_label.setWordWrap(True)
        desc_label.setFont(QFont(FONT_FAMILY, 9))
        desc_label.setStyleSheet(f"color: {muted_color};")
        center_layout.addWidget(desc_label)

        # Сетка полей (производитель, поставщик, цена, единица, остаток)
        grid = QWidget()
        grid_layout = QGridLayout(grid)
        grid_layout.setVerticalSpacing(4)
        grid_layout.setHorizontalSpacing(15)
        grid_layout.setContentsMargins(0, 0, 0, 0)

        # Производитель
        mfg_label = QLabel(f"Производитель: {prod.get('manufacturer_name') or '—'}")
        mfg_label.setFont(QFont(FONT_FAMILY, 9))
        mfg_label.setStyleSheet(f"color: {text_color};")
        grid_layout.addWidget(mfg_label, 0, 0)

        # Поставщик
        sup_label = QLabel(f"Поставщик: {prod.get('supplier_name') or '—'}")
        sup_label.setFont(QFont(FONT_FAMILY, 9))
        sup_label.setStyleSheet(f"color: {text_color};")
        grid_layout.addWidget(sup_label, 0, 1)

        # Цена
        price = Decimal(str(prod.get("price") or 0))
        discount_dec = Decimal(str(discount))
        final_price = (price * (Decimal("100") - discount_dec) / Decimal("100")).quantize(Decimal("0.01"))
        unit = prod.get("unit_name") or "шт."

        price_title = QLabel("Цена:")
        price_title.setFont(QFont(FONT_FAMILY, 9))
        price_title.setStyleSheet(f"color: {text_color};")
        grid_layout.addWidget(price_title, 1, 0)

        if discount > 0:
            # Виджет со старой и новой ценой
            price_widget = QWidget()
            price_layout = QHBoxLayout(price_widget)
            price_layout.setContentsMargins(0, 0, 0, 0)
            price_layout.setSpacing(5)
            old_price = QLabel(f"{price:.2f} ₽")
            old_price.setFont(QFont(FONT_FAMILY, 9))
            old_price.setStyleSheet("color: #FF0000; text-decoration: line-through;")
            new_price = QLabel(f"{final_price:.2f} ₽")
            new_price.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
            new_price.setStyleSheet(f"color: {text_color};")
            price_layout.addWidget(old_price)
            price_layout.addWidget(new_price)
            grid_layout.addWidget(price_widget, 1, 1)
        else:
            cur_price = QLabel(f"{price:.2f} ₽")
            cur_price.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
            cur_price.setStyleSheet(f"color: {text_color};")
            grid_layout.addWidget(cur_price, 1, 1)

        # Единица измерения
        unit_label = QLabel(f"Ед. изм.: {unit}")
        unit_label.setFont(QFont(FONT_FAMILY, 9))
        unit_label.setStyleSheet(f"color: {text_color};")
        grid_layout.addWidget(unit_label, 2, 0)

        # Остаток
        stock_label = QLabel(f"Остаток: {stock} шт.")
        stock_label.setFont(QFont(FONT_FAMILY, 9))
        stock_label.setStyleSheet(f"color: {text_color};")
        grid_layout.addWidget(stock_label, 2, 1)

        center_layout.addWidget(grid)
        center_layout.addStretch()
        card_layout.addWidget(center_widget, stretch=2)

        # ---- ПРАВАЯ КОЛОНКА (ДЕЙСТВУЮЩАЯ СКИДКА) ----
        right_widget = QWidget()
        right_widget.setFixedWidth(120)  # уже
        right_layout = QVBoxLayout(right_widget)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        right_layout.setSpacing(8)
        right_layout.setContentsMargins(0, 0, 0, 0)

        discount_title = QLabel("Действующая скидка")
        discount_title.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        discount_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        discount_title.setStyleSheet(f"color: {text_color}; border-bottom: 1px solid {accent_color};")
        right_layout.addWidget(discount_title)

        if discount > 0:
            discount_value_label = QLabel(f"{discount:.1f}%")
            discount_value_label.setFont(QFont(FONT_FAMILY, 22, QFont.Weight.Bold))
            discount_value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            discount_value_label.setStyleSheet(f"color: {text_color if is_discount_high else '#FF6600'};")
            right_layout.addWidget(discount_value_label)

            final_price_label = QLabel(f"Цена со скидкой\n{final_price:.2f} ₽")
            final_price_label.setFont(QFont(FONT_FAMILY, 9))
            final_price_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            final_price_label.setWordWrap(True)
            final_price_label.setStyleSheet(f"color: {text_color};")
            right_layout.addWidget(final_price_label)

            saved = price - final_price
            saved_label = QLabel(f"Экономия\n{saved:.2f} ₽")
            saved_label.setFont(QFont(FONT_FAMILY, 9))
            saved_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            saved_label.setStyleSheet(f"color: {text_color};")
            right_layout.addWidget(saved_label)
        else:
            no_discount_label = QLabel("Нет скидки")
            no_discount_label.setFont(QFont(FONT_FAMILY, 12))
            no_discount_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_discount_label.setStyleSheet(f"color: {text_color};")
            right_layout.addWidget(no_discount_label)

        right_layout.addStretch()
        card_layout.addWidget(right_widget)

        # ---- ОБРАБОТЧИКИ ПРАВОЙ КНОПКИ И ДВОЙНОГО КЛИКА ----
        card.product_id = prod["id"]

        def mouse_press_handler(event):
            if self.user_data['role_name'] == "Администратор" and event.button() == Qt.MouseButton.RightButton:
                menu = QMenu()
                edit_action = QAction("✏️ Редактировать", menu)
                delete_action = QAction("🗑️ Удалить", menu)
                menu.addAction(edit_action)
                menu.addAction(delete_action)
                action = menu.exec(card.mapToGlobal(event.pos()))
                if action == edit_action:
                    self.edit_product_by_id(prod["id"])
                elif action == delete_action:
                    self.delete_product_by_id(prod["id"])
            event.ignore()

        card.mousePressEvent = mouse_press_handler

        def double_click_handler(event, pid=prod["id"]):
            if self.user_data['role_name'] == "Администратор":
                self.edit_product_by_id(pid)

        card.mouseDoubleClickEvent = double_click_handler

        return card

    def edit_product_by_id(self, product_id):
        if self.product_editor_opened:
            QMessageBox.warning(self, "Внимание", "Окно редактирования уже открыто.")
            return
        self.product_editor_opened = True
        from UI.product_form import ProductFormDialog
        dlg = ProductFormDialog(product_id)
        ok = dlg.exec()
        self.product_editor_opened = False
        if ok:
            self.load_products()

    def delete_product_by_id(self, product_id):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM order_items WHERE product_id=?", (product_id,))
            if cur.fetchone()[0] > 0:
                QMessageBox.warning(self, "Невозможно удалить", "Товар присутствует в заказах.")
                return
            if QMessageBox.question(self, "Подтверждение", "Удалить товар?") == QMessageBox.StandardButton.Yes:
                cur.execute("DELETE FROM products WHERE id=?", (product_id,))
                conn.commit()
                self.load_products()
        finally:
            conn.close()

    def add_product(self):
        if self.user_data['role_name'] != "Администратор":
            return
        if self.product_editor_opened:
            QMessageBox.warning(self, "Внимание", "Окно редактирования уже открыто.")
            return
        self.product_editor_opened = True
        from UI.product_form import ProductFormDialog
        dlg = ProductFormDialog(None)
        ok = dlg.exec()
        self.product_editor_opened = False
        if ok:
            self.load_products()

    def open_orders(self):
        from UI.orders_window import OrdersDialog
        dlg = OrdersDialog(self.user_data, self)
        dlg.exec()

    def logout(self):
        self.close()
        from UI.login_window import LoginDialog
        dlg = LoginDialog()
        if dlg.exec():
            self.next_window = ProductsWindow(dlg.user_data)
            self.next_window.show()