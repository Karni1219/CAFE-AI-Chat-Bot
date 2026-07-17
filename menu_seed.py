"""
menu_seed.py
------------
Seeds the menu table with BTech Walo Ka Cafe's starting menu.
Style/inspiration: Gulabji Chai Wale, Jaipur (kadak chai, bun maska, kachori etc.)
Run this once after init_db() to populate the cafe's dishes.
"""

import db

MENU_ITEMS = [
    # (name, category, price, description, is_special, prep_minutes)
    ("BTech Special Kadak Chai", "Chai", 20,
     "Our signature strong masala chai, brewed the old-school way. Cafe ka sabse zyada order hone wala item.", 1, 4),
    ("Kesar Chai", "Chai", 30,
     "Saffron infused milk tea, halka meetha aur khushbudaar.", 0, 5),
    ("Tandoori Chai", "Chai", 40,
     "Chai served in a smoked clay kulhad for that smoky tandoori flavour.", 1, 6),
    ("Gulabji Special Chai", "Chai", 35,
     "Cafe ka tribute blend — Jaipur ke gulabji chai wale se inspired recipe.", 1, 5),

    ("Bun Maska", "Snacks", 30,
     "Soft bun with a generous layer of butter — perfect chai partner.", 0, 3),
    ("Bun Samosa", "Snacks", 35,
     "Crispy samosa stuffed inside a soft bun. Cafe ka best-seller combo.", 1, 5),
    ("Onion Kachori", "Snacks", 25,
     "Crispy, spicy kachori stuffed with spiced onions.", 0, 4),
    ("Aloo Paratha", "Snacks", 60,
     "Stuffed potato paratha served with curd and pickle.", 0, 10),
    ("Mini Burgers (Plate of 3)", "Snacks", 90,
     "Bite-sized burgers, great for sharing between friends.", 0, 9),

    ("Veg Grilled Sandwich", "Sandwiches", 70,
     "Classic grilled veggie sandwich with cheese.", 0, 8),
    ("Bombay Sandwich", "Sandwiches", 80,
     "Layered street-style Bombay sandwich with mint chutney.", 0, 8),

    ("Veg Paneer Roll", "Rolls", 90,
     "Paneer tikka wrapped in a soft rumali roti roll.", 1, 9),
    ("Chicken Roll", "Rolls", 110,
     "Spicy chicken filling rolled in a paratha.", 0, 10),

    ("Veg Hakka Noodles", "Noodles & Pasta", 120,
     "Wok-tossed noodles with fresh vegetables.", 0, 12),
    ("White Sauce Pasta", "Noodles & Pasta", 130,
     "Creamy white sauce pasta with herbs.", 0, 14),

    ("Cold Coffee", "Beverages", 70,
     "Chilled, frothy cold coffee — cafe ka popular cooler.", 0, 5),
    ("Mango Lassi", "Beverages", 80,
     "Thick mango lassi topped with malai.", 0, 5),
    ("Fresh Lime Soda", "Beverages", 50,
     "Refreshing sweet/salted lime soda.", 0, 3),

    ("Gulab Jamun (2 pcs)", "Sweets", 40,
     "Warm, syrup-soaked gulab jamun — a sweet way to end your order.", 0, 3),
]


def seed():
    conn = db.get_connection()
    cur = conn.cursor()
    existing = cur.execute("SELECT COUNT(*) as c FROM menu").fetchone()["c"]
    if existing > 0:
        print(f"Menu already has {existing} items — skipping seed. "
              f"Delete cafe.db if you want to reseed from scratch.")
        conn.close()
        return

    cur.executemany(
        "INSERT INTO menu (name, category, price, description, is_special, prep_minutes) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        MENU_ITEMS
    )
    conn.commit()
    conn.close()
    print(f"Seeded {len(MENU_ITEMS)} menu items into BTech Walo Ka Cafe menu.")


if __name__ == "__main__":
    db.init_db()
    seed()
