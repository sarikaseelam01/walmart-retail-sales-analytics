"""Export the SQLite model to CSV so no SQLite ODBC driver is required."""
import csv
import sqlite3
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'data'/'walmart_analytics.db'
DEST=ROOT/'data'/'processed'/'powerbi'


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(DB) as conn:
        for table in ('dim_store','dim_department','dim_date','fact_weekly_sales',
                      'fact_store_week_features','vw_store_week_sales'):
            result=conn.execute('SELECT * FROM '+table)
            with (DEST/(table+'.csv')).open('w',newline='',encoding='utf8') as out:
                writer=csv.writer(out)
                writer.writerow([col[0] for col in result.description])
                writer.writerows(result)
            print('Exported',table)


if __name__=='__main__':
    main()
