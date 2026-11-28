"""Optional modern analytical SQL layer using DuckDB over original CSV.

Install: pip install duckdb
Run: python scripts/duckdb_analysis.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    import duckdb
    train=(ROOT/'data'/'raw'/'train.csv').as_posix()
    con=duckdb.connect()
    con.read_csv(train).create_view("sales")
    result=con.execute("""SELECT Store, ROUND(SUM(Weekly_Sales),2) AS net_sales_usd,
          COUNT(*) AS department_week_rows
          FROM sales GROUP BY Store ORDER BY net_sales_usd DESC LIMIT 10""").fetchall()
    print("Top ten stores by recorded net sales")
    for row in result:
        print(row)
    overall=con.execute("""SELECT COUNT(*),ROUND(SUM(Weekly_Sales),2)
        FROM sales""").fetchone()
    print("Rows / net sales:",overall)
    assert overall == (421570,6737218987.11)


if __name__ == '__main__':
    main()
