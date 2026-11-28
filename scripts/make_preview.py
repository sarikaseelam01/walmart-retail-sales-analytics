"""Optional honest Python EDA preview (NOT a Power BI screenshot).

Requires matplotlib: pip install matplotlib
"""
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]


def main():
    with sqlite3.connect(ROOT/'data'/'walmart_analytics.db') as db:
        stores=db.execute('''SELECT store_id,SUM(weekly_sales_cents)/1e8
                FROM fact_weekly_sales GROUP BY store_id ORDER BY 2 DESC LIMIT 10''').fetchall()
        months=db.execute('''SELECT substr(date_key,1,7),SUM(weekly_sales_cents)/1e8
                FROM fact_weekly_sales GROUP BY substr(date_key,1,7)
                ORDER BY 1''').fetchall()

    plt.style.use('dark_background')
    fig=plt.figure(figsize=(14,7.5),facecolor='#101c31')
    fig.text(.06,.94,'WALMART  |  HISTORICAL SALES ANALYSIS',color='#83d2ff',
             fontsize=13,weight='bold')
    fig.text(.06,.875,'$6.74B',color='white',fontsize=31,weight='bold')
    fig.text(.28,.88,'45 STORES',color='white',fontsize=17,weight='bold')
    fig.text(.46,.88,'81 DEPARTMENTS',color='white',fontsize=17,weight='bold')
    fig.text(.72,.88,'421,570 RECORDS',color='white',fontsize=17,weight='bold')
    fig.text(.06,.835,'Recorded net sales • February 2010 to October 2012',
             color='#b4c2d1',fontsize=10)
    ax1=fig.add_axes([.08,.13,.48,.60],facecolor='#101c31')
    ax2=fig.add_axes([.65,.13,.29,.60],facecolor='#101c31')
    ax1.plot(range(len(months)),[v for _,v in months],color='#5ebfff',linewidth=2.7)
    ax1.fill_between(range(len(months)),[v for _,v in months],color='#2e92e8',alpha=.13)
    ax1.set_title('Monthly net sales ($ millions)',loc='left',color='white',pad=18)
    ax1.set_xticks(range(0,len(months),5),[months[i][0] for i in range(0,len(months),5)],rotation=35)
    ax1.grid(axis='y',alpha=.15)
    ax1.spines[['right','top','left']].set_visible(False)
    ordered=list(reversed(stores))
    ax2.barh([f'Store {s}' for s,_ in ordered],[v for _,v in ordered],color='#4eaff1')
    ax2.set_title('Top 10 stores ($ millions)',loc='left',color='white',pad=18)
    ax2.grid(axis='x',alpha=.15)
    ax2.spines[['right','top','left']].set_visible(False)
    fig.text(.06,.035,'Source: Walmart Recruiting/Kaggle historical training data  |  Python EDA preview, not Power BI',
             color='#91a5b9',fontsize=9)
    (ROOT/'assets').mkdir(exist_ok=True)
    fig.savefig(ROOT/'assets'/'verified_sales_preview.png',dpi=160,
                facecolor=fig.get_facecolor(),bbox_inches='tight')
    print('Wrote assets/verified_sales_preview.png')


if __name__=='__main__':
    main()
