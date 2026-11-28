"""Interactive Walmart historical sales dashboard.

Local: pip install -r requirements-dashboard.txt && streamlit run app.py
Cloud: deploy this repository as app.py on Streamlit Community Cloud.
"""
import json
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "walmart_analytics.db"

st.set_page_config(page_title="Walmart | Retail Intelligence", page_icon="📊",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown("""<style>
  .stApp {background:#0b1220;color:#eaf2ff}
  [data-testid="stMetric"] {background:#152239;padding:16px 18px;border:1px solid #284061;border-radius:14px}
  [data-testid="stMetricLabel"] {color:#9db4d2}
  [data-testid="stSidebar"] {background:#111b2d}
  h1,h2,h3 {letter-spacing:-.02em}
  .hero {padding:8px 0 20px 0;border-bottom:1px solid #29415b;margin-bottom:20px}
  .eyebrow {color:#7fd3ff;font-size:.8rem;letter-spacing:.17em;font-weight:700}
  </style>""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_data():
    if not DB.exists():
        from scripts.download_data import main as download
        from scripts.build_warehouse import main as build
        download()
        build()
    with sqlite3.connect(DB) as conn:
        weekly = pd.read_sql_query("""SELECT s.store_id,s.department_id,s.date_key,
          s.weekly_sales_cents,s.is_holiday,ds.store_type,ds.size_sqft
          FROM fact_weekly_sales s JOIN dim_store ds ON ds.store_id=s.store_id""", conn)
        features = pd.read_sql_query("""SELECT f.*,w.net_sales_cents
          FROM fact_store_week_features f JOIN vw_store_week_sales w
          ON f.store_id=w.store_id AND f.date_key=w.date_key""", conn)
    weekly["date"] = pd.to_datetime(weekly["date_key"])
    weekly["year"] = weekly["date"].dt.year
    weekly["sales"] = weekly["weekly_sales_cents"] / 100
    features["date"] = pd.to_datetime(features["date_key"])
    features["sales"] = features["net_sales_cents"] / 100
    return weekly, features


def theme(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor="#152239", plot_bgcolor="#152239",
        font=dict(color="#d8e5f7"), margin=dict(l=15,r=15,t=60,b=15),
        title_font_size=15, legend_title_text="")
    fig.update_xaxes(gridcolor="#27405e",zeroline=False)
    fig.update_yaxes(gridcolor="#27405e",zeroline=False)
    return fig


def money(value):
    return f"${value/1e9:,.2f}B" if abs(value)>=1e9 else f"${value/1e6:,.1f}M"


try:
    data, context = load_data()
except Exception as exc:
    st.error(f"Unable to load the original dataset: {exc}")
    st.info("Run `python scripts/download_data.py` and `python scripts/build_warehouse.py` locally, then retry.")
    st.stop()

with st.sidebar:
    st.markdown("## RETAIL INTELLIGENCE")
    st.caption("Walmart Recruiting historical dataset | 2010–2012")
    st.divider()
    years = sorted(data.year.unique().tolist())
    chosen_years = st.multiselect("Year", years, default=years)
    store_types = sorted(data.store_type.unique().tolist())
    chosen_types = st.multiselect("Store type",store_types,default=store_types)
    store_options = sorted(data.loc[data.store_type.isin(chosen_types),'store_id'].unique().tolist())
    chosen_stores = st.multiselect("Stores",store_options,default=store_options)
    dept_options = sorted(data.department_id.unique().tolist())
    chosen_depts = st.multiselect("Departments",dept_options,default=dept_options)
    holiday = st.selectbox("Holiday filter",["All weeks","Holiday weeks","Normal weeks"])
    st.divider()
    st.caption("Source: Walmart Recruiting/Kaggle. Historical, not current company performance. No order/customer-level records.")

filtered = data.loc[data.year.isin(chosen_years) & data.store_type.isin(chosen_types) &
    data.store_id.isin(chosen_stores) & data.department_id.isin(chosen_depts)].copy()
if holiday == "Holiday weeks":
    filtered=filtered.loc[filtered.is_holiday==1]
elif holiday == "Normal weeks":
    filtered=filtered.loc[filtered.is_holiday==0]

st.markdown("""<div class='hero'><div class='eyebrow'>DATA ANALYTICS PORTFOLIO / LIVE FILTERS</div>
<h1 style='margin:8px 0'>Walmart Retail Intelligence</h1>
<div style='color:#9db4d2'>Store performance · Department contribution · Holidays · Business context</div></div>""",unsafe_allow_html=True)

if filtered.empty:
    st.warning("No records match your filters. Broaden your selection.")
    st.stop()

total = filtered.weekly_sales_cents.sum()/100
storeweeks = filtered[['store_id','date_key']].drop_duplicates().shape[0]
cards=st.columns(5)
for col,label,value in zip(cards,["NET SALES","STORES","DEPARTMENTS","STORE-WEEKS","WEEKLY AVG / STORE"],
    [money(total),str(filtered.store_id.nunique()),str(filtered.department_id.nunique()),
     f"{storeweeks:,}",money(total/storeweeks)]):
    col.metric(label,value)

tab1,tab2,tab3,tab4=st.tabs(["Executive overview","Store intelligence","Departments","Holiday & AI insights"])

with tab1:
    left,right=st.columns([1.6,1])
    monthly=filtered.assign(month=filtered.date.dt.to_period('M').astype(str)).groupby('month',as_index=False).sales.sum()
    with left:
        st.plotly_chart(theme(px.area(monthly,x='month',y='sales',title='Monthly net sales',
            labels={'sales':'USD','month':'Month'})),width='stretch')
    with right:
        bytype=filtered.groupby('store_type',as_index=False).sales.sum()
        st.plotly_chart(theme(px.pie(bytype,names='store_type',values='sales',hole=.62,
            title='Sales by store format',color_discrete_sequence=['#5ec3ff','#4e9be9','#a0d9ef'])),width='stretch')
    bystore=filtered.groupby('store_id',as_index=False).sales.sum().nlargest(10,'sales')
    st.plotly_chart(theme(px.bar(bystore,x='store_id',y='sales',title='Top 10 stores — cumulative net sales',
        labels={'store_id':'Store ID','sales':'USD'},color='sales',color_continuous_scale='Blues')),
        width='stretch')

with tab2:
    st.subheader("Store productivity & ranking")
    summary=filtered.groupby(['store_id','store_type','size_sqft'],as_index=False).agg(
        net_sales=('sales','sum'),records=('sales','size'))
    summary['sales_per_sqft_period']=summary.net_sales/summary.size_sqft
    a,b=st.columns([1.5,1])
    with a:
        st.plotly_chart(theme(px.scatter(summary,x='size_sqft',y='net_sales',color='store_type',
            size='records',hover_data=['store_id'],title='Store size versus period net sales',
            labels={'size_sqft':'Floor area (sq ft)','net_sales':'Net sales USD'})),width='stretch')
    with b:
        st.dataframe(summary.sort_values('net_sales',ascending=False).style.format(
            {'net_sales':'${:,.2f}','sales_per_sqft_period':'${:,.2f}'}),hide_index=True,width='stretch')
    st.caption("Sales per square foot covers the selected historical period; it is not annualized.")

with tab3:
    st.subheader("Department analysis")
    departments=filtered.groupby('department_id',as_index=False).sales.sum().sort_values('sales',ascending=False)
    a,b=st.columns([1.2,1])
    with a:
        st.plotly_chart(theme(px.bar(departments.head(15),x='department_id',y='sales',
            title='Top 15 departments',color='sales',color_continuous_scale='Blues')),
            width='stretch')
    with b:
        st.dataframe(departments.rename(columns={'sales':'Net sales USD'}).style.format(
            {'Net sales USD':'${:,.2f}'}),hide_index=True,width='stretch')
    st.caption("Departments are anonymized numeric IDs. No product descriptions or SKU labels were provided.")

with tab4:
    st.subheader("Holiday performance — normalized by store-week")
    agg=filtered.groupby(['store_id','date_key','is_holiday'],as_index=False).sales.sum()
    grp=agg.groupby('is_holiday',as_index=False).agg(avg_store_week=('sales','mean'),
        observed_storeweeks=('sales','size'))
    grp['week_type']=grp.is_holiday.map({0:'Normal week',1:'Holiday week'})
    st.plotly_chart(theme(px.bar(grp,x='week_type',y='avg_store_week',
        title='Average sales per observed store-week',color='week_type',
        labels={'avg_store_week':'USD','week_type':'Week classification'})),width='stretch')

    with st.expander("Economic signals: distinct store-week records"):
        subset=context.loc[context.store_id.isin(chosen_stores) &
            context.date.dt.year.isin(chosen_years)].copy()
        if holiday!='All weeks':
            subset=subset.loc[subset.is_holiday==(1 if holiday=='Holiday weeks' else 0)]
        # No department filter here: contexts exist at store-week grain.
        st.caption("This section is store-week level and intentionally does not inherit department filters.")
        variable=st.selectbox('Indicator',['fuel_price','temperature','cpi','unemployment'])
        chartdata=subset.dropna(subset=[variable])
        st.plotly_chart(theme(px.scatter(chartdata,x=variable,y='sales',color='is_holiday',
           opacity=.45,title=f'Store-week sales versus {variable}',
           labels={'sales':'Store-week sales USD'})),width='stretch')

    st.subheader("Evidence-grounded analyst narrative")
    holiday_sales=filtered.loc[filtered.is_holiday==1,'sales'].sum()
    share=holiday_sales/total*100 if total else 0
    winning=filtered.groupby('store_id').sales.sum().idxmax()
    observations=[
       f"The selected data contains {len(filtered):,} department-week rows across {filtered.store_id.nunique()} stores.",
       f"Net sales total {money(total)}; holiday-labeled observations contribute {share:.1f}% of that amount.",
       f"Store {winning} has the largest cumulative sales in the current selection.",
       "Next step: compare like-for-like reporting weeks and examine markdown coverage before inferring holiday uplift."
    ]
    for note in observations:
        st.info(note)

    st.caption("The narrative above is rule-based from real filtered data, not an LLM response.")
    with st.expander("Optional generative-AI interpretation (requires your own OpenAI API key)"):
        st.caption("Opt-in only. Sends a short aggregate summary, not row-level records. Generated recommendations must be verified.")
        key=st.text_input("OpenAI API key",type='password')
        if st.button("Generate AI management brief"):
            if not key:
                st.warning("Enter your API key to enable the optional integration.")
            else:
                try:
                    from openai import OpenAI
                    client=OpenAI(api_key=key)
                    response=client.responses.create(model="gpt-4.1-mini",input=[
                      {"role":"system","content":"You are a cautious retail analyst. Use only supplied aggregates. Separate evidence from hypotheses, do not claim causality, do not invent metrics."},
                      {"role":"user","content":"Write a concise management brief with 3 findings, 3 follow-up analyses, and key limitations based only on these facts: "+json.dumps(observations)}])
                    st.write(response.output_text)
                except ImportError:
                    st.error("Install optional integration: pip install openai")
                except Exception as exc:
                    st.error(f"AI request unsuccessful: {type(exc).__name__}. Check API access and settings.")

st.caption("Source: Walmart Recruiting/Kaggle historic competition training data. Dashboard: Streamlit + Plotly + Pandas + SQLite. Metrics verified by tests.")
