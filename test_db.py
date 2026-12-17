from pricewatch import db


def test_to_float_formats():
    assert db.to_float("₹1,299.00") == 1299.0
    assert db.to_float("$49.99") == 49.99
    assert db.to_float("1.299,50") is not None
    assert db.to_float("no price") is None
    assert db.to_float(None) is None


def test_clean_drops_bad_and_duplicates():
    records = [
        {"name": " A ", "url": "u", "price_raw": "$10.00", "target": 9, "scraped_at": "t1"},
        {"name": "A", "url": "u", "price_raw": "$10.00", "target": 9, "scraped_at": "t1"},
        {"name": "B", "url": "u", "price_raw": "N/A", "target": 5, "scraped_at": "t1"},
    ]
    cleaned = db.clean(records)
    assert len(cleaned) == 1
    assert cleaned[0]["name"] == "A" and cleaned[0]["price"] == 10.0


def test_save_and_last_price(tmp_path):
    conn = db.connect(str(tmp_path / "t.db"))
    assert db.get_last_price(conn, "A") is None
    db.save(conn, [{"name": "A", "url": "u", "price": 10.0, "target": 9, "scraped_at": "t1"}])
    db.save(conn, [{"name": "A", "url": "u", "price": 8.0, "target": 9, "scraped_at": "t2"}])
    assert db.get_last_price(conn, "A") == 8.0
