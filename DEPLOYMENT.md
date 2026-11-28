# Publish an actual live interactive analytics dashboard

## A. GitHub repository

1. Create your GitHub account and a **public** repository called
   `walmart-retail-sales-analytics`.
2. Upload the *contents* of this project folder, preserving `.github/`,
   `.streamlit/`, `scripts/`, `tests/`, `powerbi/`, `sql/` and `assets/`.
   On Windows, enable viewing hidden files so you include the `.github`
   Actions workflow.
3. Set the repository description:
   "Walmart historical sales BI: Python ETL, SQLite star schema, DuckDB,
    Streamlit/Plotly, Power BI DAX, automated tests & opt-in AI insights."
4. Wait for the **Data quality and analytics CI** workflow to pass under
   GitHub's **Actions** tab. This proves the pipeline can rebuild itself.

## B. Deploy Streamlit (interactive, browser-based)

1. Sign up at https://share.streamlit.io/ with GitHub and authorize the
   repository when prompted.
2. Create an app from the repo with:

   - Repository: `YOUR_USERNAME/walmart-retail-sales-analytics`
   - Branch: `main`
   - Main file: `app.py`

3. Deploy. The first startup fetches public historical data and builds the
   SQLite warehouse; later reruns cache the prepared data in memory.
4. Open the dashboard URL, test year/store/department/holiday filters, and
   paste the live URL near the top of `README.md` and in your resume.
5. Use screenshots of the live app in the GitHub README. Do **not** label
   them Power BI screenshots.

**Hosting caveat:** This environment did not create a public Streamlit app
on your behalf; the deployment requires your GitHub sign-in and Streamlit
authorization. Public mirrors or hosting service availability can change.

## C. Power BI Desktop (separate deliverable)

1. Run `python scripts/download_data.py` and
   `python scripts/build_warehouse.py`.
2. Run `python scripts/export_powerbi.py` and open the CSV tables from
   `data/processed/powerbi/`.
3. Follow `powerbi/MODEL.md` for dimensional model and
   `powerbi/measures.dax` for calculations.
4. Build the four report pages and save the `.pbix` locally.
5. Publish to Power BI Service only if you have an appropriate account,
   license and data rights. Link to the report if public sharing is enabled;
   otherwise embed screenshots and link to your interactive Streamlit app.

## D. Generative AI integration (optional)

The interactive dashboard offers a clearly labeled **opt-in** OpenAI API
feature for qualitative interpretation of **aggregate** observations.

1. `pip install openai` locally, or add `openai` to the dashboard dependencies
   in your own deployment.
2. Enter your own API key at runtime using the password field.
3. Use the "Generate AI management brief" control; verify output manually.

Do not commit a token or claim this feature was deployed/tested if it hasn't
been. The always-on insights panel uses deterministic Python calculations,
not a generative model. No customer-level rows are sent by this feature.

## E. Resume link

Once successfully deployed, use:

`Walmart Retail Sales Analytics | GitHub: github.com/USERNAME/walmart-retail-sales-analytics | Live Dashboard: YOUR_DEPLOYED_URL`

Do not invent a URL or claim a public live deployment until it is working.
