-- SQLite dialect. Dollars = cents / 100.0. Do not sum weather features
-- after joining directly to department-level sales (many-to-one).

-- 1: Scorecard and grain validation
SELECT COUNT(*) AS weekly_department_records,
       COUNT(DISTINCT store_id) AS stores,
       COUNT(DISTINCT department_id) AS departments,
       COUNT(DISTINCT date_key) AS weeks,
       ROUND(SUM(weekly_sales_cents)/100.0,2) AS net_sales_usd,
       SUM(weekly_sales_cents<0) AS negative_sales_records
FROM fact_weekly_sales;

-- 2: Highest grossing stores
SELECT s.store_id, s.store_type, s.size_sqft,
       ROUND(SUM(f.weekly_sales_cents)/100.0,2) AS net_sales_usd
FROM fact_weekly_sales f JOIN dim_store s ON s.store_id=f.store_id
GROUP BY s.store_id,s.store_type,s.size_sqft
ORDER BY net_sales_usd DESC LIMIT 10;

-- 3: Department revenue contribution
SELECT department_id, ROUND(SUM(weekly_sales_cents)/100.0,2) AS net_sales_usd
FROM fact_weekly_sales GROUP BY department_id
ORDER BY net_sales_usd DESC LIMIT 15;

-- 4: Monthly sales trend (weekly data grouped by week-start month)
SELECT d.year,d.month,ROUND(SUM(f.weekly_sales_cents)/100.0,2) AS net_sales_usd
FROM fact_weekly_sales f JOIN dim_date d ON d.date_key=f.date_key
GROUP BY d.year,d.month ORDER BY d.year,d.month;

-- 5: Holiday vs normal store-week averages (correct grain)
WITH store_weeks AS (
  SELECT s.store_id,s.date_key,MAX(s.is_holiday) AS holiday,
         SUM(s.weekly_sales_cents) AS net_sales_cents
  FROM fact_weekly_sales s GROUP BY s.store_id,s.date_key
)
SELECT holiday,COUNT(*) AS store_weeks,
       ROUND(AVG(net_sales_cents)/100.0,2) AS avg_store_week_sales_usd,
       ROUND(SUM(net_sales_cents)/100.0,2) AS net_sales_usd
FROM store_weeks GROUP BY holiday;

-- 6: Store type normalized by floor area
SELECT s.store_type,COUNT(DISTINCT s.store_id) AS stores,
       ROUND(SUM(f.weekly_sales_cents)/100.0,2) AS total_net_sales_usd,
       ROUND(SUM(f.weekly_sales_cents)/100.0 /
             (SELECT SUM(size_sqft) FROM dim_store WHERE store_type=s.store_type),2)
             AS sales_per_sqft_over_period
FROM fact_weekly_sales f JOIN dim_store s ON s.store_id=f.store_id
GROUP BY s.store_type ORDER BY total_net_sales_usd DESC;
-- Caution: 2010-2012 period sales/sqft, NOT annualized store productivity.

-- 7: Top five holiday weeks by aggregate network sales
SELECT f.date_key,ROUND(SUM(f.weekly_sales_cents)/100.0,2) AS net_sales_usd
FROM fact_weekly_sales f WHERE f.is_holiday=1
GROUP BY f.date_key ORDER BY net_sales_usd DESC LIMIT 5;

-- 8: Year-over-year comparisons on matched ISO week numbers
-- Comparing week-start dates prevents averaging department-level observations.
WITH weekly_network AS (
  SELECT d.year,d.week_number,SUM(f.weekly_sales_cents) AS sales_cents
  FROM fact_weekly_sales f JOIN dim_date d ON d.date_key=f.date_key
  GROUP BY d.year,d.week_number
)
SELECT curr.year,curr.week_number,
       ROUND(curr.sales_cents/100.0,2) AS current_sales_usd,
       ROUND(prev.sales_cents/100.0,2) AS previous_sales_usd,
       ROUND(100.0*(curr.sales_cents-prev.sales_cents)/NULLIF(prev.sales_cents,0),2)
         AS yoy_change_pct
FROM weekly_network curr JOIN weekly_network prev
  ON prev.year=curr.year-1 AND prev.week_number=curr.week_number
ORDER BY curr.year,curr.week_number;

-- 9: Environmental context at the correct store-week grain
SELECT sf.store_id,sf.date_key,ROUND(w.net_sales_cents/100.0,2) AS sales_usd,
       sf.temperature,sf.fuel_price,sf.cpi,sf.unemployment,
       sf.markdown1,sf.markdown2,sf.markdown3,sf.markdown4,sf.markdown5
FROM fact_store_week_features sf
JOIN vw_store_week_sales w ON w.store_id=sf.store_id AND w.date_key=sf.date_key
ORDER BY sf.store_id,sf.date_key LIMIT 30;
