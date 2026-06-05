import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "BookStore.db"
DATA_DIR = BASE_DIR / "data_xlsx"
PHOTOS_DIR = BASE_DIR / "resources" / "products"
PLACEHOLDER = "picture.png"


def get_connection():
    """Создаёт подключение к SQLite с поддержкой внешних ключей."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def parse_date(val):
    """Парсит дату из Excel (числовой формат, строка, datetime). Возвращает date или None."""
    if pd.isna(val):
        return None

    if hasattr(val, 'strftime'):
        if hasattr(val, 'date'):
            return val.date()
        return val

    s = str(val).strip()
    for fmt in ('%d.%m.%Y', '%Y-%m-%d', '%d.%m.%y', '%m/%d/%y'):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def parse_order_items(raw):
    """Парсит 'А112Т4, 2, G843H5, 2' → [('А112Т4', 2), ('G843H5', 2)]"""
    if not raw or not isinstance(raw, str):
        return []
    parts = [p.strip() for p in raw.split(',') if p.strip()]
    result = []
    for i in range(0, len(parts) - 1, 2):
        try:
            result.append((parts[i], int(parts[i + 1])))
        except (ValueError, IndexError):
            continue
    return result


def get_or_create(cur, table, column, value):
    """Находит запись или создаёт новую, возвращает id."""
    cur.execute(f"SELECT id FROM {table} WHERE {column} = ?", (value,))
    row = cur.fetchone()
    if row:
        return row['id']
    cur.execute(f"INSERT INTO {table} ({column}) VALUES (?)", (value,))
    return cur.lastrowid


def init_tables(conn):
    """Создаёт все таблицы, если их нет."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS units (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS manufacturers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS pickup_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            login TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role_id INTEGER NOT NULL,
            FOREIGN KEY (role_id) REFERENCES roles(id)
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            discount REAL DEFAULT 0,
            quantity INTEGER DEFAULT 0,
            image_path TEXT DEFAULT 'picture.png',
            description TEXT,
            category_id INTEGER,
            manufacturer_id INTEGER,
            supplier_id INTEGER,
            unit_id INTEGER,
            FOREIGN KEY (category_id) REFERENCES categories(id),
            FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id),
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
            FOREIGN KEY (unit_id) REFERENCES units(id)
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number INTEGER NOT NULL UNIQUE,
            status TEXT DEFAULT 'new',
            order_date TEXT,
            delivery_date TEXT,
            pickup_point_id INTEGER NOT NULL,
            pickup_code INTEGER NOT NULL UNIQUE,
            FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id)
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id),
            UNIQUE(order_id, product_id)
        );
    """)
    conn.commit()


def import_roles_and_units(conn):
    """Создаёт базовые роли и единицы измерения."""
    cur = conn.cursor()
    roles = ['Гость', 'Авторизированный клиент', 'Менеджер', 'Администратор']
    for i, role in enumerate(roles, start=1):
        cur.execute("INSERT OR IGNORE INTO roles (id, name) VALUES (?, ?)", (i, role))

    cur.execute("INSERT OR IGNORE INTO units (name) VALUES ('шт.')")
    conn.commit()
    print("[ + ] Роли и единицы измерения созданы")


def import_products(conn):
    """Импортирует товары и справочники из Tovar.xlsx."""
    cur = conn.cursor()
    df = pd.read_excel(DATA_DIR / "Tovar.xlsx")

    for _, row in df.iterrows():
        cat_id = get_or_create(cur, 'categories', 'name', str(row['Категория товара']).strip())
        mfg_id = get_or_create(cur, 'manufacturers', 'name', str(row['Производитель']).strip())
        sup_id = get_or_create(cur, 'suppliers', 'name', str(row['Поставщик']).strip())
        unit_id = get_or_create(cur, 'units', 'name', str(row['Единица измерения']).strip())

        photo_file = str(row.get('Фото', '')).strip()
        if photo_file:
            photo_path = PHOTOS_DIR / photo_file
            if not photo_path.exists():
                photo_file = PLACEHOLDER
        else:
            photo_file = PLACEHOLDER

        cur.execute("""
            INSERT OR IGNORE INTO products 
            (article, name, price, discount, quantity, image_path, description, 
             category_id, manufacturer_id, supplier_id, unit_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(row['Артикул']).strip(),
            str(row['Наименование товара']).strip(),
            float(row['Цена']),
            float(row.get('Действующая скидка', 0) or 0),
            int(row['Кол-во на складе']),
            photo_file,
            str(row.get('Описание товара', '') or '').strip(),
            cat_id, mfg_id, sup_id, unit_id
        ))

    conn.commit()
    print(f"[ + ] Импортировано товаров: {len(df)}")


def import_pickup_points(conn):
    """Импортирует пункты выдачи."""
    cur = conn.cursor()
    df = pd.read_excel(DATA_DIR / "Пункты выдачи_import.xlsx", header=None, names=['address'])

    for _, row in df.dropna().iterrows():
        addr = str(row['address']).strip()
        if addr:
            cur.execute("INSERT OR IGNORE INTO pickup_points (address) VALUES (?)", (addr,))

    conn.commit()
    print(f"[ + ] Импортировано пунктов выдачи: {len(df.dropna())}")


def import_users(conn):
    """Импортирует пользователей (без хеширования паролей)."""
    cur = conn.cursor()
    df = pd.read_excel(DATA_DIR / "user_import.xlsx")

    role_map = {
        'Администратор': 4,
        'Менеджер': 3,
        'Авторизированный клиент': 2
    }

    for _, row in df.iterrows():
        role_id = role_map.get(str(row['Роль сотрудника']).strip(), 2)
        cur.execute("""
            INSERT OR IGNORE INTO users (full_name, login, password, role_id)
            VALUES (?, ?, ?, ?)
        """, (
            str(row['ФИО']).strip(),
            str(row['Логин']).strip(),
            str(row['Пароль']).strip(),
            role_id
        ))

    conn.commit()
    print(f"[ + ] Импортировано пользователей: {len(df)}")


def import_orders(conn):
    """Импортирует заказы с парсингом списка товаров."""
    cur = conn.cursor()
    df = pd.read_excel(DATA_DIR / "Заказ_import.xlsx")

    status_map = {
        'Новый': 'new',
        'Завершен': 'completed',
        'Отменен': 'cancelled'
    }

    for _, row in df.iterrows():
        pickup_id = int(row['Адрес пункта выдачи'])

        raw_status = str(row['Статус заказа']).strip()
        status_code = status_map.get(raw_status, 'new')

        cur.execute("""
            INSERT OR IGNORE INTO orders 
            (order_number, status, order_date, delivery_date, pickup_point_id, pickup_code)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            int(row['Номер заказа']),
            status_code,
            parse_date(row['Дата заказа']),
            parse_date(row['Дата доставки']),
            pickup_id,
            int(row['Код для получения'])
        ))
        order_id = cur.lastrowid

        for article, qty in parse_order_items(row['Артикул заказа']):
            cur.execute("SELECT id FROM products WHERE article = ?", (article,))
            prod_row = cur.fetchone()
            if prod_row:
                try:
                    cur.execute("""
                        INSERT OR IGNORE INTO order_items (order_id, product_id, quantity)
                        VALUES (?, ?, ?)
                    """, (order_id, prod_row['id'], qty))
                except: ...
            else: ...

    conn.commit()
    print(f"[ + ] Импортировано заказов: {len(df)}")


def main_import_data():
    """Главная функция импорта."""
    print("[ /. ] Начало импорта данных...")

    conn = get_connection()
    try:
        init_tables(conn)
        import_roles_and_units(conn)
        import_products(conn)
        import_pickup_points(conn)
        import_users(conn)
        import_orders(conn)

        cur = conn.cursor()
        tables = ['roles', 'users', 'categories', 'manufacturers', 'suppliers',
                  'pickup_points', 'products', 'orders', 'order_items']
        print("\n Контрольная проверка:")
        for table in tables:
            cur.execute(f"SELECT COUNT(*) as cnt FROM {table}")
            count = cur.fetchone()['cnt']
            print(f"   {table}: {count}")

        print("\n[ + ] Импорт завершён успешно!")
        print(f"[ ~/ ] База данных: {DB_PATH}")

    except Exception as e:
        print(f"[ - ] Ошибка импорта: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()


if __name__ == '__main__':
    main_import_data()