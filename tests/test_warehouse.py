import json
import sqlite3
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'data'/'walmart_analytics.db'


class WarehouseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn=sqlite3.connect(DB)
        cls.expected=json.loads((ROOT/'data'/'processed'/'verified_metrics.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_raw_source_metric_values(self):
        row=self.conn.execute('''SELECT COUNT(*),COUNT(DISTINCT store_id),
            COUNT(DISTINCT department_id),COUNT(DISTINCT date_key),
            SUM(weekly_sales_cents),SUM(weekly_sales_cents<0)
            FROM fact_weekly_sales''').fetchone()
        self.assertEqual(row,(421570,45,81,143,673721898711,1285))

    def test_primary_key_and_referential_integrity(self):
        self.assertEqual(self.conn.execute('PRAGMA foreign_key_check').fetchall(),[])
        n=self.conn.execute('''SELECT COUNT(*) FROM (
            SELECT store_id,department_id,date_key FROM fact_weekly_sales
            GROUP BY 1,2,3 HAVING COUNT(*)>1)''').fetchone()[0]
        self.assertEqual(n,0)

    def test_features_are_unique_store_weeks(self):
        n=self.conn.execute('SELECT COUNT(*) FROM fact_store_week_features').fetchone()[0]
        groups=self.conn.execute('''SELECT COUNT(*) FROM (
            SELECT store_id,date_key FROM fact_weekly_sales GROUP BY 1,2)''').fetchone()[0]
        self.assertEqual(n,groups)

    def test_known_revenue_parts(self):
        values=self.conn.execute('''SELECT SUM(CASE WHEN is_holiday=1 THEN weekly_sales_cents ELSE 0 END),
          SUM(CASE WHEN is_holiday=0 THEN weekly_sales_cents ELSE 0 END)
          FROM fact_weekly_sales''').fetchone()
        self.assertEqual(values,(50529955156,623191943555))


if __name__=='__main__':
    unittest.main()
