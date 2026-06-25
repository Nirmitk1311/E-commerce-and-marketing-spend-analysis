# E-commerce Sales & Marketing Spend Optimization

End-to-end analytics project identifying margin erosion from discounting and high-value customer segments for a retail business, using SQL, Python, and Power BI.

## Dashboard

![Sales & Marketing Spend Optimization Dashboard](dashboard.png)

## Problem Statement

The business generates ₹22,97,201 in total sales with a 12% overall profit margin, but leadership has no visibility into **where discounting is destroying margin, which regions and categories drive profitability, and which customers actually generate the most revenue**. This project answers all three with SQL-driven analysis and an interactive dashboard.

## Dataset

9,994 retail orders across 4 US regions (West, East, Central, South), 3 product categories, and a range of discount levels. Fields include Sales, Profit, Discount, Region, Category, Sub-Category, and Customer ID.

Source: [Kaggle — Superstore Dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)

## Approach

1. **SQL** — Loaded the dataset into SQLite and wrote queries to calculate profit margin by region, category, and discount band, and to identify sub-categories losing money.
2. **Python (Pandas)** — Built an RFM (Recency, Frequency, Monetary) customer segmentation model to classify every customer into Champions, Loyal Customers, Potential Loyalists, At Risk, or Lost.
3. **Power BI** — Built an interactive dashboard with KPI cards, dynamic filtering by region and category, and a headline insight stated directly on the dashboard for immediate stakeholder clarity.

## Key Findings

**1. Discounting above 40% loses money on every sale.**
Profit margin declines sharply as discount increases — 29.5% margin with no discount, down to 11.9% at 1–20% discount, 7.0% at 21–40%, and **&minus;77.4% at 40%+ discount**. Orders in the highest discount band are actively unprofitable, meaning every sale in that band costs the business more than it earns.

**2. West and East regions drive the majority of revenue.**
West (₹0.73M) and East (₹0.68M) together account for the majority of total sales, while South lags significantly at ₹0.39M — indicating an opportunity to either invest further in high-performing regions or investigate why South consistently underperforms.

**3. A small segment of "Champions" customers drives a disproportionate share of revenue.**
RFM segmentation shows Champions and Loyal Customers contribute the largest share of total revenue, while the "At Risk" and "Lost" segments contribute minimally — confirming that retention-focused investment in top-tier customers will outperform broad, undifferentiated discounting.

## Business Recommendation

**Cap discounts at 20%** across all categories — the data shows margin collapses well before the 40% threshold, and the business is currently losing money on its most heavily discounted orders. Reallocate the budget currently spent on deep discounting toward:

- Personalised retention offers for the **Champions** and **Loyal Customers** segments, where revenue concentration is highest
- A regional investigation into **South's** underperformance relative to West and East
- A pricing review of sub-categories currently operating at a loss, identified directly through the SQL analysis

## Tech Stack

`SQL` `Python (Pandas, Matplotlib, Seaborn)` `SQLite` `Power BI` `DAX` `RFM Segmentation`

## Repository Structure

```text
├── Superstore.csv               # Raw dataset
├── superstore_run_analysis.py   # SQL + EDA + RFM segmentation script
├── sql_results.txt              # All SQL query outputs
├── rfm_segments.csv             # Customer-level RFM segmentation output
├── insight_summary.txt          # Auto-generated key findings
├── charts/                      # EDA visualizations (Python)
├── dashboard.png                # Power BI dashboard screenshot
├── dashboard.pbix               # Power BI dashboard file
└── README.md
```

## How to Run

```bash
pip install pandas matplotlib seaborn
python superstore_run_analysis.py
```

This generates the SQLite database, all SQL query outputs, the RFM customer segmentation, 4 EDA charts, and an auto-generated insight summary.
