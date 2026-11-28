"""ETL to a SQLite dimensional model; all core amounts use integer cents."""
import csv
import datetime as dt
import json
import sqlite3
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DATA = ROOT / "data"


def read_csv(name):
    with (RAW / name).open(newline="", encoding="utf-8-sig") as handle:
        yield from csv.DictReader(handle)


def number(value):
    return None if value in (None, "", "NA") else float(value)


def cents(value):
    return int((Decimal(value) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def main():
    for name in ("train.csv", "features.csv", "stores.csv"):
        if not (RAW / name).exists():
            raise SystemExit("Missing raw data: run python scripts/download_data.py")

    stores = [(int(r["Store"]), r["Type"], int(r["Size"])) for r in read_csv("stores.csv")]
    training = list(read_csv("train.csv"))
    keys = {(int(r["Store"]), r["Date"]) for r in training}
    departments = sorted({int(r["Dept"]) for r in training})
    dates = sorted({r["Date"] for r in training})
    features = []
    for r in read_csv("features.csv"):
        store, date = int(r["Store"]), r["Date"]
        if (store, date) not in keys:
            continue  # feature file includes future/test dates without actual sales
        features.append((store, date, number(r["Temperature"]), number(r["Fuel_Price"]),
                         *(number(r[f"MarkDown{i}"]) for i in range(1, 6)),
                         number(r["CPI"]), number(r["Unemployment"]),
                         int(r["IsHoliday"].upper() == "TRUE")))
    assert len(features) == len(keys), "Feature keys must map to unique store-weeks"
    sales = [(int(r["Store"]), int(r["Dept"]), r["Date"], cents(r["Weekly_Sales"]),
              int(r["IsHoliday"].upper() == "TRUE")) for r in training]

    dbpath = DATA / "walmart_analytics.db"
    if dbpath.exists():
        dbpath.unlink()
    with sqlite3.connect(dbpath) as conn:
        conn.executescript("""
          PRAGMA foreign_keys=ON;
          CREATE TABLE dim_store(store_id INTEGER PRIMARY KEY, store_type TEXT NOT NULL,
                                 size_sqft INTEGER NOT NULL);
          CREATE TABLE dim_department(department_id INTEGER PRIMARY KEY);
          CREATE TABLE dim_date(date_key TEXT PRIMARY KEY, year INTEGER NOT NULL,
                                month INTEGER NOT NULL, quarter INTEGER NOT NULL,
                                week_number INTEGER NOT NULL);
          CREATE TABLE fact_weekly_sales(
            store_id INTEGER NOT NULL, department_id INTEGER NOT NULL,
            date_key TEXT NOT NULL, weekly_sales_cents INTEGER NOT NULL,
            is_holiday INTEGER NOT NULL CHECK(is_holiday IN (0,1)),
            PRIMARY KEY(store_id,department_id,date_key),
            FOREIGN KEY(store_id) REFERENCES dim_store(store_id),
            FOREIGN KEY(department_id) REFERENCES dim_department(department_id),
            FOREIGN KEY(date_key) REFERENCES dim_date(date_key));
          CREATE TABLE fact_store_week_features(
            store_id INTEGER NOT NULL, date_key TEXT NOT NULL,
            temperature REAL, fuel_price REAL,
            markdown1 REAL, markdown2 REAL, markdown3 REAL,
            markdown4 REAL, markdown5 REAL, cpi REAL, unemployment REAL,
            is_holiday INTEGER NOT NULL,
            PRIMARY KEY(store_id,date_key),
            FOREIGN KEY(store_id) REFERENCES dim_store(store_id),
            FOREIGN KEY(date_key) REFERENCES dim_date(date_key));
          CREATE INDEX idx_sales_date ON fact_weekly_sales(date_key);
          CREATE INDEX idx_sales_department ON fact_weekly_sales(department_id);
          CREATE VIEW vw_store_week_sales AS
          SELECT store_id,date_key,SUM(weekly_sales_cents) AS net_sales_cents
          FROM fact_weekly_sales GROUP BY store_id,date_key;
        """)
        conn.executemany("INSERT INTO dim_store VALUES (?,?,?)", stores)
        conn.executemany("INSERT INTO dim_department VALUES (?)", ((d,) for d in departments))
        conn.executemany("INSERT INTO dim_date VALUES (?,?,?,?,?)", [
            (d, int(d[:4]), int(d[5:7]), (int(d[5:7])-1)//3+1,
             dt.date.fromisoformat(d).isocalendar().week) for d in dates
        ])
        conn.executemany("INSERT INTO fact_store_week_features VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", features)
        conn.executemany("INSERT INTO fact_weekly_sales VALUES (?,?,?,?,?)", sales)
        assert not conn.execute("PRAGMA foreign_key_check").fetchall()

        metrics = dict(zip(
            ("records","stores","departments","weeks","net_sales_cents","negative_rows"),
            conn.execute("""SELECT COUNT(*),COUNT(DISTINCT store_id),
                  COUNT(DISTINCT department_id),COUNT(DISTINCT date_key),
                  SUM(weekly_sales_cents),SUM(CASE WHEN weekly_sales_cents<0 THEN 1 ELSE 0 END)
                  FROM fact_weekly_sales""").fetchone()))
        metrics["start_date"], metrics["end_date"] = dates[0], dates[-1]
        metrics["holiday_sales_cents"] = conn.execute(
            "SELECT SUM(weekly_sales_cents) FROM fact_weekly_sales WHERE is_holiday=1").fetchone()[0]
        metrics["nonholiday_sales_cents"] = metrics["net_sales_cents"] - metrics["holiday_sales_cents"]
        metrics["top_store"] = conn.execute("""SELECT store_id FROM fact_weekly_sales
             GROUP BY store_id ORDER BY SUM(weekly_sales_cents) DESC LIMIT 1""").fetchone()[0]
        metrics["top_store_sales_cents"] = conn.execute("""SELECT SUM(weekly_sales_cents)
             FROM fact_weekly_sales WHERE store_id=?""",(metrics["top_store"],)).fetchone()[0]
        metrics["data_grain"] = "store-department-week; signed sales may be negative"
    (DATA / "processed").mkdir(exist_ok=True)
    (DATA / "processed" / "verified_metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
