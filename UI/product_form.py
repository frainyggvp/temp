import os
import uuid
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QGridLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QHBoxLayout, QMessageBox, QFileDialog, QTextEdit,
    QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QIcon, QFont
from PIL import Image
from config_ui import APP_ICON_ICO, APP_ICON_PNG, PHOTOS_DIR, PICTURE_PNG
from config_db import get_connection

from UI.style_config import (
    COLOR_MAIN_BG, COLOR_EXTRA_BG,
    COLOR_ACCENT, COLOR_TEXT,
    FONT_FAMILY, FONT_SIZE
)

class ProductFormDialog(QDialog):
    def __init__(self, product_id):
        super().__init__()
        self.product_id = product_id
        self.old_photo_file = ""
        self.selected_photo_path = ""

        window_title = "Добавление товара" if not product_id else "Редактирование товара"
        self.setWindowTitle(window_title)
        self.setMinimumWidth(650)
        self.setMinimumHeight(550)
        self.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setFont(QFont(FONT_FAMILY, FONT_SIZE))

        if os.path.exists(APP_ICON_ICO):
            self.setWindowIcon(QIcon(APP_ICON_ICO))
        elif os.path.exists(APP_ICON_PNG):
            self.setWindowIcon(QIcon(APP_ICON_PNG))

        root_layout = QVBoxLayout(self)
        root_layout.setSpacing(15)
        root_layout.setContentsMargins(20, 20, 20, 20)

        title_label = QLabel(window_title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont(FONT_FAMILY, 14, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {COLOR_ACCENT};")
        root_layout.addWidget(title_label)

        main_grid = QGridLayout()
        main_grid.setSpacing(10)

        field_style = f"""
            QLineEdit, QTextEdit {{
                color: {COLOR_TEXT};
                background-color: white;
                border: 1px solid #CCCCCC;
                border-radius: 4px;
                padding: 4px;
                selection-background-color: {COLOR_ACCENT};
            }}
            QLineEdit:focus, QTextEdit:focus {{
                border: 2px solid {COLOR_ACCENT};
            }}
        """

        combo_style = f"""
            QComboBox {{
                color: {COLOR_TEXT};
                background-color: white;
                border: 1px solid #CCCCCC;
                border-radius: 4px;
                padding: 4px;
            }}
            QComboBox:hover {{
                border: 1px solid {COLOR_ACCENT};
                background-color: #F0F8FF;
            }}
            QComboBox:focus {{
                border: 2px solid {COLOR_ACCENT};
            }}
            QComboBox QAbstractItemView {{
                color: {COLOR_TEXT};
                background-color: white;
                selection-background-color: {COLOR_ACCENT};
                selection-color: white;
                border: 1px solid {COLOR_ACCENT};
            }}
        """
        label_style = f"color: {COLOR_TEXT}; font-weight: bold;"

        self.id_label = QLabel("ID:")
        self.id_label.setStyleSheet(label_style)
        self.id_edit = QLineEdit()
        self.id_edit.setReadOnly(True)
        self.id_edit.setStyleSheet(f"color: {COLOR_TEXT}; background-color: #E0E0E0; border: 1px solid #CCCCCC; border-radius: 4px; padding: 4px;")
        main_grid.addWidget(self.id_label, 0, 0)
        main_grid.addWidget(self.id_edit, 0, 1)

        self.article_label = QLabel("Артикул:")
        self.article_label.setStyleSheet(label_style)
        self.article_edit = QLineEdit()
        self.article_edit.setPlaceholderText("Например: А112Т4")
        self.article_edit.setMinimumHeight(28)
        self.article_edit.setStyleSheet(field_style)
        main_grid.addWidget(self.article_label, 1, 0)
        main_grid.addWidget(self.article_edit, 1, 1)

        self.name_label = QLabel("Наименование:")
        self.name_label.setStyleSheet(label_style)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Полное наименование товара")
        self.name_edit.setMinimumHeight(28)
        self.name_edit.setStyleSheet(field_style)
        main_grid.addWidget(self.name_label, 2, 0)
        main_grid.addWidget(self.name_edit, 2, 1)

        self.category_label = QLabel("Категория:")
        self.category_label.setStyleSheet(label_style)
        self.category_combo = QComboBox()
        self.category_combo.setMinimumHeight(28)
        self.category_combo.setStyleSheet(combo_style)
        main_grid.addWidget(self.category_label, 3, 0)
        main_grid.addWidget(self.category_combo, 3, 1)

        self.manufacturer_label = QLabel("Производитель:")
        self.manufacturer_label.setStyleSheet(label_style)
        self.manufacturer_combo = QComboBox()
        self.manufacturer_combo.setMinimumHeight(28)
        self.manufacturer_combo.setStyleSheet(combo_style)
        main_grid.addWidget(self.manufacturer_label, 4, 0)
        main_grid.addWidget(self.manufacturer_combo, 4, 1)

        self.supplier_label = QLabel("Поставщик:")
        self.supplier_label.setStyleSheet(label_style)
        self.supplier_combo = QComboBox()
        self.supplier_combo.setMinimumHeight(28)
        self.supplier_combo.setStyleSheet(combo_style)
        main_grid.addWidget(self.supplier_label, 5, 0)
        main_grid.addWidget(self.supplier_combo, 5, 1)

        self.unit_label = QLabel("Ед. измерения:")
        self.unit_label.setStyleSheet(label_style)
        self.unit_combo = QComboBox()
        self.unit_combo.setMinimumHeight(28)
        self.unit_combo.setStyleSheet(combo_style)
        main_grid.addWidget(self.unit_label, 6, 0)
        main_grid.addWidget(self.unit_combo, 6, 1)

        self.price_label = QLabel("Цена (₽):")
        self.price_label.setStyleSheet(label_style)
        self.price_edit = QLineEdit()
        self.price_edit.setPlaceholderText("0.00")
        self.price_edit.setMinimumHeight(28)
        self.price_edit.setStyleSheet(field_style)
        main_grid.addWidget(self.price_label, 7, 0)
        main_grid.addWidget(self.price_edit, 7, 1)

        self.stock_label = QLabel("Количество на складе:")
        self.stock_label.setStyleSheet(label_style)
        self.stock_edit = QLineEdit()
        self.stock_edit.setPlaceholderText("0")
        self.stock_edit.setMinimumHeight(28)
        self.stock_edit.setStyleSheet(field_style)
        main_grid.addWidget(self.stock_label, 8, 0)
        main_grid.addWidget(self.stock_edit, 8, 1)

        self.discount_label = QLabel("Скидка (%):")
        self.discount_label.setStyleSheet(label_style)
        self.discount_edit = QLineEdit()
        self.discount_edit.setPlaceholderText("0")
        self.discount_edit.setMinimumHeight(28)
        self.discount_edit.setStyleSheet(field_style)
        main_grid.addWidget(self.discount_label, 9, 0)
        main_grid.addWidget(self.discount_edit, 9, 1)

        self.desc_label = QLabel("Описание:")
        self.desc_label.setStyleSheet(label_style)
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(80)
        self.desc_edit.setPlaceholderText("Краткое описание книги...")
        self.desc_edit.setStyleSheet(field_style)
        main_grid.addWidget(self.desc_label, 10, 0)
        main_grid.addWidget(self.desc_edit, 10, 1, 1, 2)

        self.photo_frame = QFrame()
        self.photo_frame.setStyleSheet(
            f"background-color: {COLOR_EXTRA_BG}; "
            "border: 1px solid #CCCCCC; border-radius: 5px;"
        )
        self.photo_layout = QVBoxLayout(self.photo_frame)

        self.photo_label = QLabel()
        self.photo_label.setFixedSize(220, 160)
        self.photo_label.setStyleSheet("background-color: white; border: 1px dashed #999; color: #000000;")
        self.photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_layout.addWidget(self.photo_label, alignment=Qt.AlignmentFlag.AlignCenter)

        btn_photo = QPushButton("Выбрать фото")
        btn_photo.setFont(QFont(FONT_FAMILY, FONT_SIZE, QFont.Weight.Bold))
        btn_photo.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_photo.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {COLOR_EXTRA_BG};
                color: {COLOR_TEXT};
                padding: 8px;
                border: 1px solid {COLOR_TEXT};
                border-radius: 5px;
            }}
            QPushButton:hover {{
                background-color: #cceeff;
            }}
            """
        )
        btn_photo.setMinimumHeight(35)
        btn_photo.clicked.connect(self.choose_photo)
        self.photo_layout.addWidget(btn_photo)

        main_grid.addWidget(self.photo_frame, 0, 2, 10, 1)
        root_layout.addLayout(main_grid)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)

        btn_save = QPushButton("Сохранить")
        btn_save.setFont(QFont(FONT_FAMILY, FONT_SIZE, QFont.Weight.Bold))
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {COLOR_ACCENT};
                color: {COLOR_MAIN_BG};
                padding: 10px 25px;
                border-radius: 5px;
            }}
            QPushButton:hover {{
                background-color: #0000cc;
            }}
            """
        )
        btn_save.setMinimumHeight(40)
        btn_save.clicked.connect(self.save_click)

        btn_back = QPushButton("Назад")
        btn_back.setFont(QFont(FONT_FAMILY, FONT_SIZE, QFont.Weight.Bold))
        btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_back.setStyleSheet(
            """
            QPushButton {
                background-color: #CCCCCC;
                color: #000000;
                padding: 10px 25px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #aaaaaa;
            }
            """
        )
        btn_back.setMinimumHeight(40)
        btn_back.clicked.connect(self.reject)

        buttons_layout.addWidget(btn_save)
        buttons_layout.addWidget(btn_back)
        root_layout.addLayout(buttons_layout)

        self.load_lookups()
        if self.product_id:
            self.load_product()
        else:
            self.id_label.hide()
            self.id_edit.hide()
            self.set_preview(PICTURE_PNG)

    def load_lookups(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT id, name FROM categories ORDER BY name")
            for row in cursor.fetchall():
                self.category_combo.addItem(row['name'], row['id'])
            cursor.execute("SELECT id, name FROM manufacturers ORDER BY name")
            for row in cursor.fetchall():
                self.manufacturer_combo.addItem(row['name'], row['id'])
            cursor.execute("SELECT id, name FROM suppliers ORDER BY name")
            for row in cursor.fetchall():
                self.supplier_combo.addItem(row['name'], row['id'])
            cursor.execute("SELECT id, name FROM units ORDER BY name")
            for row in cursor.fetchall():
                self.unit_combo.addItem(row['name'], row['id'])
        finally:
            connection.close()

    def load_product(self):
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT p.id, p.article, p.name, p.price, p.quantity, p.discount,
                       p.image_path, p.description,
                       p.category_id, p.manufacturer_id, p.supplier_id, p.unit_id
                FROM products p
                WHERE p.id = ?
            """, (self.product_id,))
            row = cursor.fetchone()
            if row is None:
                QMessageBox.critical(self, "Ошибка", f"Товар с ID {self.product_id} не найден.")
                self.reject()
                return
            row_dict = dict(row)
            self.id_edit.setText(str(row_dict["id"]))
            self.article_edit.setText(row_dict["article"] or "")
            self.name_edit.setText(row_dict["name"] or "")
            self.price_edit.setText(str(row_dict["price"]))
            self.stock_edit.setText(str(row_dict["quantity"]))
            self.discount_edit.setText(str(row_dict["discount"]))
            self.desc_edit.setPlainText(row_dict["description"] or "")

            idx = self.category_combo.findData(row_dict["category_id"])
            if idx >= 0: self.category_combo.setCurrentIndex(idx)
            idx = self.manufacturer_combo.findData(row_dict["manufacturer_id"])
            if idx >= 0: self.manufacturer_combo.setCurrentIndex(idx)
            idx = self.supplier_combo.findData(row_dict["supplier_id"])
            if idx >= 0: self.supplier_combo.setCurrentIndex(idx)
            idx = self.unit_combo.findData(row_dict["unit_id"])
            if idx >= 0: self.unit_combo.setCurrentIndex(idx)

            self.old_photo_file = row_dict["image_path"] or ""
            photo_path = os.path.join(PHOTOS_DIR, self.old_photo_file) if self.old_photo_file else PICTURE_PNG
            self.set_preview(photo_path if os.path.exists(photo_path) else PICTURE_PNG)
        finally:
            connection.close()

    def set_preview(self, path):
        pixmap = QPixmap(path)
        if pixmap.isNull():
            self.photo_label.setText("Нет фото")
            self.photo_label.setStyleSheet("background-color: white; border: 1px dashed #999; color: #000000;")
        else:
            scaled = pixmap.scaled(220, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.photo_label.setPixmap(scaled)
            self.photo_label.setStyleSheet("background-color: white; border: 1px dashed #999;")

    def choose_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выберите фото товара", "", "Изображения (*.png *.jpg *.jpeg *.bmp)")
        if not file_path:
            return
        image = Image.open(file_path)
        if image.size[0] > 300 or image.size[1] > 200:
            QMessageBox.warning(self, "Предупреждение", f"Размер изображения ({image.size[0]}×{image.size[1]}) превышает 300×200. Будет уменьшено.")
        self.selected_photo_path = file_path
        self.set_preview(file_path)

    def save_click(self):
        article = self.article_edit.text().strip()
        name = self.name_edit.text().strip()
        if not article:
            QMessageBox.warning(self, "Предупреждение", "Артикул не заполнен.")
            self.article_edit.setFocus()
            return
        if not name:
            QMessageBox.warning(self, "Предупреждение", "Наименование не заполнено.")
            self.name_edit.setFocus()
            return
        if self.category_combo.currentData() is None:
            QMessageBox.warning(self, "Предупреждение", "Выберите категорию.")
            return
        if self.manufacturer_combo.currentData() is None:
            QMessageBox.warning(self, "Предупреждение", "Выберите производителя.")
            return
        if self.supplier_combo.currentData() is None:
            QMessageBox.warning(self, "Предупреждение", "Выберите поставщика.")
            return
        if self.unit_combo.currentData() is None:
            QMessageBox.warning(self, "Предупреждение", "Выберите единицу измерения.")
            return
        try:
            price = float(self.price_edit.text().strip().replace(",", "."))
        except:
            QMessageBox.critical(self, "Ошибка", "Некорректная цена.")
            self.price_edit.setFocus()
            return
        try:
            stock = int(self.stock_edit.text().strip())
        except:
            QMessageBox.critical(self, "Ошибка", "Некорректное количество.")
            self.stock_edit.setFocus()
            return
        try:
            discount = float(self.discount_edit.text().strip().replace(",", "."))
        except:
            QMessageBox.critical(self, "Ошибка", "Некорректная скидка.")
            self.discount_edit.setFocus()
            return
        if price < 0 or stock < 0 or discount < 0 or discount > 100:
            QMessageBox.critical(self, "Ошибка", "Значения должны быть >=0, скидка 0-100.")
            return

        photo_file = self.old_photo_file
        if self.selected_photo_path:
            os.makedirs(PHOTOS_DIR, exist_ok=True)
            ext = os.path.splitext(self.selected_photo_path)[1].lower() or ".png"
            new_name = f"uploaded_{uuid.uuid4().hex}{ext}"
            target = os.path.join(PHOTOS_DIR, new_name)
            img = Image.open(self.selected_photo_path)
            img.thumbnail((300, 200), Image.Resampling.LANCZOS)
            img.save(target)
            photo_file = new_name
            if self.old_photo_file and self.old_photo_file != "picture.png":
                old = os.path.join(PHOTOS_DIR, self.old_photo_file)
                if os.path.exists(old):
                    try:
                        os.remove(old)
                    except:
                        pass

        connection = get_connection()
        try:
            cursor = connection.cursor()
            if self.product_id:
                cursor.execute("""
                    UPDATE products
                    SET article=?, name=?, category_id=?, manufacturer_id=?,
                        supplier_id=?, unit_id=?, price=?, quantity=?, discount=?,
                        image_path=?, description=?
                    WHERE id=?
                """, (article, name, self.category_combo.currentData(),
                      self.manufacturer_combo.currentData(), self.supplier_combo.currentData(),
                      self.unit_combo.currentData(), price, stock, discount, photo_file,
                      self.desc_edit.toPlainText().strip(), self.product_id))
            else:
                cursor.execute("""
                    INSERT INTO products
                    (article, name, category_id, manufacturer_id, supplier_id,
                     unit_id, price, quantity, discount, image_path, description)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)
                """, (article, name, self.category_combo.currentData(),
                      self.manufacturer_combo.currentData(), self.supplier_combo.currentData(),
                      self.unit_combo.currentData(), price, stock, discount, photo_file,
                      self.desc_edit.toPlainText().strip()))
            connection.commit()
            QMessageBox.information(self, "Успех", "Товар сохранён.")
            self.accept()
        except Exception as err:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось сохранить: {err}")
        finally:
            connection.close()