"""Cleaning with Pandas and storage in SQLite."""
import re
import sqlite3

import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    url TEXT,
    price REAL NOT NULL,
    target REAL,
    scraped_at TEXT NOT NULL
)
"""


def to_float(text):
    """'₹1,299.00' -> 1299.0. Returns None if no number is found."""
    if text is None:
        return None
    cleaned = re.sub(r"[^\d.,]", "", str(text))
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        head, _, tail = cleaned.rpartition(",")
        cleaned = head.replace(",", "") + ("." + tail if len(tail) <= 2 else tail)
    try:
        return float(cleaned)
    except ValueError:
        return None


def clean(records):
    """Convert raw price text to numbers, drop bad and duplicate rows."""
    df = pd.DataFrame(records)
    if df.empty:
        return []
    df["price"] = df["price_raw"].map(to_float)
    df["name"] = df["name"].astype(str).str.strip()
    df = df.dropna(subset=["price"])
    df = df[df["price"] > 0]
    df = df.drop_duplicates(subset=["name", "scraped_at"])
    cols = ["name", "url", "price", "target", "scraped_at"]
    df = df[cols].astype(object).where(df[cols].notna(), None)
    return df.to_dict("records")


def connect(path="pricewatch.db"):
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    conn.commit()
    return conn


def save(conn, records):
    conn.executemany(
        "INSERT INTO prices (name, url, price, target, scraped_at) "
        "VALUES (:name, :url, :price, :target, :scraped_at)",
        records,
    )
    conn.commit()


def get_last_price(conn, name):
    """Most recent stored price for a product, or None."""
    row = conn.execute(
        "SELECT price FROM prices WHERE name = ? ORDER BY id DESC LIMIT 1", (name,)
    ).fetchone()
    return row[0] if row else None


def load_history(conn):
    return pd.read_sql_query(
        "SELECT name, price, target, scraped_at FROM prices ORDER BY scraped_at", conn
    )
