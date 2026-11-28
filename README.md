# Walmart Retail Sales & Store Performance Analytics

![SQL](https://img.shields.io/badge/SQL-SQLite-blue) ![Python](https://img.shields.io/badge/Python-3.10%2B-green) ![Dashboard](https://img.shields.io/badge/Interactive-Streamlit%20%2B%20Plotly-orange) ![Power BI](https://img.shields.io/badge/Power_BI-DAX-yellow) ![Data](https://img.shields.io/badge/Data-real_historical_records-brightgreen)

End-to-end data analytics portfolio project using **real historical Walmart
store and department sales data** released for the Walmart Recruiting – Store
Sales Forecasting competition. Covers ingestion, dimensional warehousing,
business intelligence, validation, SQL, and a reproducible Power BI blueprint.

## Interactive dashboard — built with Streamlit and Plotly

The repository includes a **working, filterable web dashboard** in `app.py`:
executive KPIs, store-size analysis, department rankings, holiday comparisons,
economic context, and evidence-based analyst notes. It is a Python dashboard,
**not** a Power BI `.pbix` file.

```bash
pip install -r requirements-dashboard.txt
streamlit run app.py
```

After pushing to GitHub, follow [`DEPLOYMENT.md`](DEPLOYMENT.md) to create
a shareable Streamlit Community Cloud URL and connect it to your resume.

The GitHub Actions workflow checks both the **analytical warehouse** and the
**interactive dashboard** with a headless smoke test on every push.

**Modern tools demonstrated:** Python ETL, SQLite dimensional analytics,
optional **DuckDB** SQL (`scripts/duckdb_analysis.py`), Streamlit, Plotly,
Power BI DAX/model specification, GitHub Actions CI, and data quality tests.
An opt-in OpenAI API management brief is included as an **optional
integration**; it is not used unless configured and invoked.

![Verified historical sales overview — Python exploratory chart](assets/verified_sales_preview.png)

*This preview is generated in Python from the verified warehouse, and is not
a screenshot of a finished Power BI report.*

> Source: [Walmart Recruiting – Store Sales Forecasting on Kaggle](https://www.kaggle.com/c/walmart-recruiting-store-sales-forecasting/data).
> Historical training data, not current Walmart reporting. We download
> a public GitHub mirror of the competition files for reproducibility;
> verify usage permissions/competition terms before redistributing raw data.
> No customer identities, individual orders, product SKUs, or precise store
> locations exist in these files. Results are observational, not causal.

## Verified results (unfiltered training records)

| Measure | Verified result |
|---|---:|
| Store–department–week sales observations | 421,570 |
| Stores | 45 |
| Departments | 81 |
| Weekly dates | 143 |
| Period | Feb 5, 2010 – Oct 26, 2012 |
| Total **net** sales (signed, includes negative adjustments) | **$6,737,218,987.11** |
| Holiday-week net sales | $505,299,551.56 |
| Non-holiday-week net sales | $6,231,919,435.55 |
| Negative sales records (retained) | 1,285 |
| Top store by cumulative sales | Store 20 — $301,397,792.46 |

The full numerical audit is exported to
`data/processed/verified_metrics.json` by the build script. Actual store
type/department breakdowns can be queried using `sql/analysis.sql`.

## Business questions

1. Which stores and departments drive sales?
2. How does sales performance evolve by week, month and year?
3. How do holiday and nonholiday **store-week** averages differ?
4. Which stores outperform relative to floor area?
5. How can retail teams compare performance alongside economic signals
   without incorrectly duplicating feature values?

## Warehouse design

```mermaid
erDiagram
    DIM_STORE ||--o{ FACT_WEEKLY_SALES : store_id
    DIM_DEPARTMENT ||--o{ FACT_WEEKLY_SALES : department_id
    DIM_DATE ||--o{ FACT_WEEKLY_SALES : date_key
    DIM_STORE ||--o{ FACT_STORE_WEEK_FEATURES : store_id
    DIM_DATE ||--o{ FACT_STORE_WEEK_FEATURES : date_key
```

- **Sales fact grain:** 1 store × 1 department × 1 week.
- **Context fact grain:** 1 store × 1 week (weather, markdowns, CPI, etc.).
- Sales stored as integer **cents**, preserving exact published 2-decimal
  monetary amounts, including negatives.
- `vw_store_week_sales` preaggregates department data to store-week grain
  when analysis uses weather or economic indicators.
- Star-schema dimensions: store, department, date.

## Quick start

**Windows and IntelliJ:** Extract the ZIP, open the `walmart-retail-analytics`
folder in IntelliJ, and double-click `SETUP_WINDOWS.bat` in Windows File
Explorer. After setup finishes, double-click `RUN_DASHBOARD_WINDOWS.bat`.
The setup downloads public source files, creates the analytics database,
runs tests, exports Power BI CSVs, and installs dashboard dependencies.
If a command fails, copy its full error message before closing the window.

Python 3.10+; only standard-library modules required.

```bash
python scripts/download_data.py
python scripts/build_warehouse.py
python -m unittest discover -s tests -v
python scripts/export_powerbi.py
```

Optional chart preview: `pip install matplotlib` then
`python scripts/make_preview.py`.

The download step retrieves `train.csv`, `features.csv` and `stores.csv` from
[this publicly accessible mirror](https://github.com/NaramCharan/Walmart-Store-Weekly-Sales-Forecasting/tree/main/walmart-recruiting-store-sales-forecasting/Data).
For the original competition files, use Kaggle and comply with its terms.
The raw files, generated exports and `.db` database are `.gitignore`d;
the code and verified-metrics JSON are safe for a clean GitHub repository.

SQL (optional SQLite command-line tool):

```bash
sqlite3 -header -column data/walmart_analytics.db < sql/analysis.sql
```

Power BI: see [`powerbi/MODEL.md`](powerbi/MODEL.md) and
[`powerbi/measures.dax`](powerbi/measures.dax). The instructions specify
four interactive pages, star-schema relationships, report slicers and DAX
metrics. **The final `.pbix` needs to be created in Power BI Desktop**;
this repository supplies the fully reproducible data and model specification.

## Data quality and analytic choices

- 421,570 training observations and 143 dates, 45 stores, 81 distinct
  department IDs (not 81 products).
- 1,285 negative sales observations are retained in signed net sales;
  deleting them would change the official-data sum.
- Feature data includes future dates. ETL retains only training-period
  store-week keys, preventing information leakage into the historical report.
- Holiday sales share is not the same as **holiday sales uplift**. Compare
  normalized store-week averages, control for seasonality, and avoid causal
  language.
- The 2010 and 2012 years are partial; full-year comparisons must account
  for mismatched reporting coverage.
- Store types are A/B/C. No verified city/state data is provided, so there
  is **no fabricated geographic map** or regional sales analysis.

## Project layout

```text
scripts/download_data.py     Reproducible public source downloader
scripts/build_warehouse.py   Clean, validate, build SQLite dimensions/facts
scripts/export_powerbi.py    Export model as CSVs for Power BI Desktop
sql/analysis.sql             9 business questions with SQL answers
powerbi/measures.dax         Report measures
powerbi/MODEL.md             Model, relationships, report setup
tests/test_warehouse.py      Verified data quality checks
data/processed/verified_metrics.json  Auto-calculated audit output
RESUME_BULLETS.md            Accurate resume-ready phrasing
GITHUB_PROFILE.md            GitHub profile introduction
```

## Publishing on GitHub

1. Create public repository `walmart-retail-sales-analytics`.
2. From this folder:

   ```bash
   git init
   git add .
   git commit -m "Build reproducible Walmart sales analytics warehouse"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/walmart-retail-sales-analytics.git
   git push -u origin main
   ```

3. Build the actual Power BI dashboard and add screenshots to `assets/`.
4. Pin the repository under **Customize your pins** on your GitHub profile.
5. Link `https://github.com/YOUR_USERNAME/walmart-retail-sales-analytics`
   on your resume after publishing. Never invent historical commit dates.

## Credits and constraints

Public competition data © their respective owners; attribution to
Walmart Recruiting/Kaggle. The project code, SQL, documentation and ETL are
newly authored for this portfolio project. Check the original data terms
before distributing raw CSVs or public derivative datasets.
