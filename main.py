"""PriceWatch command-line interface.

Usage:
    python main.py scrape      # scrape once, store prices, send alerts
    python main.py watch       # scrape on a schedule (see settings in products.json)
    python main.py report      # make trend chart + CSV exports
"""
import argparse
import json
import logging
import time

import schedule
from dotenv import load_dotenv

from pricewatch import alerts, db, report, scraper

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("pricewatch")


def load_config(path: str = "products.json") -> dict:
    with open(path, encoding="utf-8") as f:
        config = json.load(f)
    config.setdefault("settings", {})
    return config


def run_once(config: dict) -> None:
    settings = config["settings"]
    products = config["products"]
    targets = {p["name"]: p.get("target_price") for p in products}

    records = scraper.scrape_all(
        products,
        delay=settings.get("request_delay_seconds", 2),
        retries=settings.get("retries", 3),
    )
    df = db.clean(records)
    if df.empty:
        log.warning("Nothing to save this run.")
        return

    conn = db.connect(settings.get("db_path", db.DB_PATH))
    drops = []
    for row in df.itertuples():
        previous = db.last_price(conn, row.name)
        if alerts.should_alert(row.price, targets.get(row.name), previous):
            drops.append(
                {"name": row.name, "url": row.url, "price": row.price, "target": targets[row.name]}
            )
    saved = db.save(conn, df)
    conn.close()
    log.info("Saved %d price(s).", saved)
    alerts.send_alert(drops)


def make_report(config: dict) -> None:
    conn = db.connect(config["settings"].get("db_path", db.DB_PATH))
    df = db.history(conn)
    conn.close()
    if df.empty:
        log.warning("No data yet. Run `python main.py scrape` first.")
        return
    print(report.summary(df).to_string(index=False))
    chart = report.plot_trends(df)
    history_csv, summary_csv = report.export_csv(df)
    log.info("Wrote %s, %s and %s", chart, history_csv, summary_csv)


def main() -> None:
    parser = argparse.ArgumentParser(description="PriceWatch price tracker")
    parser.add_argument("command", choices=["scrape", "watch", "report"])
    parser.add_argument("--config", default="products.json")
    args = parser.parse_args()
    config = load_config(args.config)

    if args.command == "scrape":
        run_once(config)
    elif args.command == "report":
        make_report(config)
    else:
        hours = config["settings"].get("check_every_hours", 6)
        log.info("Watching every %s hour(s). Press Ctrl+C to stop.", hours)
        run_once(config)
        schedule.every(hours).hours.do(run_once, config)
        while True:
            schedule.run_pending()
            time.sleep(30)


if __name__ == "__main__":
    main()
