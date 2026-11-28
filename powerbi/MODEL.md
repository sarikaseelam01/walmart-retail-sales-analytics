# Power BI model — avoid double counting

The canonical dataset has two fact grains:

- **fact_weekly_sales:** one store × department × week, 421,570 records.
- **fact_store_week_features:** one store × week, for weather and economic context.

**Do not combine these facts with a regular row-wise join and SUM weather or
markdown values**; joining features to each department record repeats them.

## Import the star schema (recommended baseline)

1. Download and run `python scripts/build_warehouse.py`.
2. Power BI Desktop → **Get data → SQLite database**. If your local Power BI
   installation lacks the necessary SQLite provider, use **Get data → Text/CSV**
   with the CSV export produced by `python scripts/export_powerbi.py`.
3. Load `fact_weekly_sales`, `dim_store`, `dim_department`, and `dim_date`.
4. Relationships, all **single-direction** dimension → fact:

   - `dim_store[store_id]` 1 → many `fact_weekly_sales[store_id]`
   - `dim_department[department_id]` 1 → many `fact_weekly_sales[department_id]`
   - `dim_date[date_key]` 1 → many `fact_weekly_sales[date_key]`

5. Convert `dim_date[date_key]` and `fact_weekly_sales[date_key]` to **Date**
   rather than text, or create clean date columns from the ISO text in Power Query.
6. Create `Date = CALENDAR(MIN(dim_date[date_key]),MAX(dim_date[date_key]))`
   if your data source exposes a Date type. Connect `Date[Date]` to the
   `fact_weekly_sales[date_key]` Date field. Use **one active date relationship**:
   preferably remove `dim_date` from the model after creating and enriching
   `Date` with Year, Month and ISO week attributes.
7. Add DAX measures from `powerbi/measures.dax` individually. Format USD
   measures as currency, share measures as percentage, ranks as whole numbers.
8. Save as `Walmart_Retail_Analytics.pbix`. A finished PBIX is not included.

## Include environmental indicators (optional)

`fact_store_week_features` is **a second fact**, at store-week grain. To
avoid ambiguous paths or inflated sums, model the two facts separately with
shared store and date dimensions. Use average temperature, CPI, unemployment,
and fuel price with store-week measures, not raw sums. If you need sales next
to features, use the one-row-per-store-week view `vw_store_week_sales` as the
sales fact on that dedicated report page.

## Dashboard — four interactive pages

1. **Executive Overview:** KPI cards (net sales, 45 stores, 81 departments,
   143 weeks, average weekly store sales), sales trend line, store-type
   contribution, top-ten stores. Slicers: year, month, store type, store ID.
2. **Store Performance:** rank bars, store size vs cumulative sales scatter,
   store type comparison, drill-through page per store.
3. **Department Analysis:** revenue by department, department performance
   table, store × department matrix heatmap, department slicer.
4. **Holiday & Context:** holiday/nonholiday store-week average comparisons,
   2010–2012 weekly chart, weather and economics on a separate store-week
   grain as described above.

## Data QA card values without filters

- Net sales: **$6,737,218,987.11** (signed sum, includes returns/adjustments).
- Sales records: **421,570**; 45 stores; 81 departments; 143 weeks.
- Holiday net sales: **$505,299,551.56**.
- Negative sales records: **1,285**; preserved, not deleted.

Do not call the rows "orders" or the departments "products". Neither
customer IDs, inventory, SKU-level pricing, nor real geographic locations
are included.

## Publishing

Publish the `.pbix` from Power BI Desktop to your workspace when you have
access to Power BI Service. Share only with permissions appropriate to your
license and the dataset terms. Screenshots in `assets/` are sufficient for
GitHub recruiters; never put Power BI credentials in your repository.
