"""A tiny sample sales database (SQLite) and its schema description.

The schema string is what gets shown to the model. Keeping it as one
explicit string - tables, columns, and what they mean - is the simplest
form of schema linking, and the first thing to improve in production.
"""
from __future__ import annotations

import sqlite3

SCHEMA = """
Table customers: id (int), name (text), country (text)
Table products:  id (int), name (text), price (real)
Table orders:    id (int), customer_id (int -> customers.id),
                 product_id (int -> products.id), quantity (int),
                 ordered_on (text, ISO date)
"""

_ROWS = {
    "customers": [(1, "Rahim Uddin", "Bangladesh"), (2, "Sara Lee", "USA"),
                  (3, "Tom Becker", "Germany"), (4, "Amina Diallo", "Senegal")],
    "products": [(1, "Notebook", 6.50), (2, "Desk Lamp", 24.00),
                 (3, "Backpack", 49.99), (4, "Water Bottle", 12.75)],
    "orders": [(1, 1, 3, 1, "2026-11-02"), (2, 2, 2, 2, "2026-11-03"),
               (3, 1, 1, 5, "2026-11-05"), (4, 3, 3, 1, "2026-11-09"),
               (5, 4, 4, 4, "2026-11-12"), (6, 2, 3, 1, "2026-11-15"),
               (7, 1, 2, 1, "2026-11-20")],
}


def build_sample_db(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, country TEXT);
        CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL);
        CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER,
                             product_id INTEGER, quantity INTEGER, ordered_on TEXT);
    """)
    for table, rows in _ROWS.items():
        conn.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(rows[0]))})", rows)
    conn.commit()
    return conn
