# PriceWatch – Automated Web Scraper & Price Tracker

A Python tool that scrapes product prices, stores the history in SQLite, emails you when a
price drops below your target, and generates price-trend charts and CSV reports.

**Tech stack:** Python, BeautifulSoup, Requests, Pandas, SQLite, Schedule, Matplotlib

## Features

- **Scraping** with BeautifulSoup and a CSS selector per product
- **Reliability:** retry with exponential backoff, request timeouts, and throttling between requests;
  one failing product never stops the run
- **Data cleaning** with Pandas (type fixes, invalid/duplicate rows dropped) before saving to SQLite
- **Scheduling** with `schedule` to re-check prices every N hours
- **Email alerts** when a price falls to or below your target (sent once per drop, not on every run)
- **Reports:** trend chart (PNG) via Matplotlib, plus history and summary CSV exports

## Setup

```bash
git clone https://github.com/devansh007ranger/pricewatch.git
cd pricewatch
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

## Usage

```bash
python main.py scrape    # scrape once, save prices, send alerts
python main.py watch     # keep running and re-check on a schedule
python main.py report    # print summary, save reports/price_trends.png and CSVs
```

### Choose what to track

Edit `products.json`. Each product needs a name, a URL, the CSS selector for its price, and an
optional target price:

```json
{ "name": "My Product", "url": "https://...", "selector": ".price", "target_price": 500 }
```

The included examples use [books.toscrape.com](https://books.toscrape.com), a site built for
practising web scraping. Only scrape sites whose terms allow it, and keep the request delay polite.

### Email alerts (optional)

Copy `.env.example` to `.env` and fill in your SMTP details. Without it, alerts print to the console.

## Tests

```bash
pytest
```

## Project structure

```
pricewatch/
├── main.py               # CLI: scrape / watch / report
├── products.json         # what to track + settings
├── pricewatch/
│   ├── scraper.py        # fetch, retry, parse price
│   ├── db.py             # SQLite + Pandas cleaning
│   ├── alerts.py         # email alerts
│   └── report.py         # charts + CSV export
└── tests/
```
