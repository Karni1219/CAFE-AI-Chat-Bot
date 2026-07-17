"""
db.py
------
Database layer for BTech Walo Ka Cafe chatbot project.
Handles SQLite connection, table creation, and helper queries.

Tables:
    menu        -> all cafe items (name, category, price, description, is_special, total_likes)
    dish_likes  -> one row per "like" tap, so we can also tell "aaj kitne logo ne like kiya"
    orders      -> orders placed by a table via the chatbot
"""

import sqlite3
from datetime import date

DB_NAME = "cafe.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            description TEXT,
            is_special INTEGER DEFAULT 0,
            total_likes INTEGER DEFAULT 0,
            prep_minutes INTEGER DEFAULT 8
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS dish_likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            table_no INTEGER,
            like_date TEXT NOT NULL,
            FOREIGN KEY (item_id) REFERENCES menu(id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_no INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 1,
            order_time TEXT DEFAULT CURRENT_TIMESTAMP,
            expected_time TEXT NOT NULL,
            status TEXT DEFAULT 'preparing',
            FOREIGN KEY (item_id) REFERENCES menu(id)
        )
    """)

    conn.commit()
    conn.close()


def get_all_menu():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM menu ORDER BY category, name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_specials():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM menu WHERE is_special = 1 ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_item_by_name(name_fragment):
    """Fuzzy-ish lookup: matches if the fragment appears inside an item's name."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM menu WHERE LOWER(name) LIKE ?",
        (f"%{name_fragment.lower()}%",)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_items_by_category(category_fragment):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM menu WHERE LOWER(category) LIKE ?",
        (f"%{category_fragment.lower()}%",)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_most_liked(limit=5):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM menu ORDER BY total_likes DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_like(item_id, table_no=None):
    conn = get_connection()
    conn.execute("UPDATE menu SET total_likes = total_likes + 1 WHERE id = ?", (item_id,))
    conn.execute(
        "INSERT INTO dish_likes (item_id, table_no, like_date) VALUES (?, ?, ?)",
        (item_id, table_no, str(date.today()))
    )
    conn.commit()
    row = conn.execute("SELECT * FROM menu WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_today_likes(item_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) as cnt FROM dish_likes WHERE item_id = ? AND like_date = ?",
        (item_id, str(date.today()))
    ).fetchone()
    conn.close()
    return row["cnt"] if row else 0


def _count_active_kitchen_orders():
    """How many orders across the whole cafe are still 'preparing' right now.
    Used as a simple queue buffer so ETA grows a bit when the kitchen is busy."""
    from datetime import datetime
    conn = get_connection()
    rows = conn.execute("SELECT expected_time FROM orders WHERE status = 'preparing'").fetchall()
    conn.close()
    now = datetime.now()
    active = 0
    for r in rows:
        try:
            if datetime.fromisoformat(r["expected_time"]) > now:
                active += 1
        except (ValueError, TypeError):
            continue
    return active


def place_order(table_no, item_id, quantity=1):
    """Places an order and returns it along with a calculated ETA.

    ETA logic (simple, transparent simulation — no real kitchen hardware):
        base prep time (from menu.prep_minutes) for this dish
      + small per-extra-quantity time
      + a queue buffer of ~2 min per order already being prepared cafe-wide (capped)
    """
    from datetime import datetime, timedelta

    conn = get_connection()
    item = conn.execute("SELECT * FROM menu WHERE id = ?", (item_id,)).fetchone()
    if item is None:
        conn.close()
        return None

    active_orders = _count_active_kitchen_orders()
    queue_buffer = min(active_orders, 6) * 2  # cap so ETA doesn't blow up unrealistically

    prep = item["prep_minutes"] + max(0, quantity - 1) * 2
    total_minutes = prep + queue_buffer

    expected_dt = datetime.now() + timedelta(minutes=total_minutes)
    expected_iso = expected_dt.isoformat(timespec="seconds")

    cur = conn.execute(
        "INSERT INTO orders (table_no, item_id, quantity, expected_time, status) "
        "VALUES (?, ?, ?, ?, 'preparing')",
        (table_no, item_id, quantity, expected_iso)
    )
    conn.commit()
    order_id = cur.lastrowid
    conn.close()

    return {
        "order_id": order_id,
        "item_name": item["name"],
        "quantity": quantity,
        "eta_minutes": total_minutes,
        "expected_time": expected_iso,
    }


def get_orders_for_table(table_no):
    conn = get_connection()
    rows = conn.execute("""
        SELECT orders.id, menu.name, menu.price, orders.quantity,
               orders.order_time, orders.expected_time, orders.status
        FROM orders JOIN menu ON orders.item_id = menu.id
        WHERE orders.table_no = ?
        ORDER BY orders.order_time DESC
    """, (table_no,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_active_orders_for_table(table_no):
    """Orders for this table that haven't passed their expected_time yet.
    Any order whose ETA has passed is auto-flipped to 'ready'."""
    from datetime import datetime
    conn = get_connection()
    now_iso = datetime.now().isoformat(timespec="seconds")
    conn.execute(
        "UPDATE orders SET status = 'ready' "
        "WHERE table_no = ? AND status = 'preparing' AND expected_time <= ?",
        (table_no, now_iso)
    )
    conn.commit()
    rows = conn.execute("""
        SELECT orders.id, menu.name, orders.quantity,
               orders.expected_time, orders.status
        FROM orders JOIN menu ON orders.item_id = menu.id
        WHERE orders.table_no = ?
        ORDER BY orders.order_time DESC
        LIMIT 10
    """, (table_no,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
