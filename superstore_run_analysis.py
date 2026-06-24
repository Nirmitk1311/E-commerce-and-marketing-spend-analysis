"""
E-commerce Sales & Marketing Spend Optimization Analysis
Run this after placing Sample-Superstore.csv (or your downloaded Superstore CSV) in the same folder.
Generates: SQLite DB, SQL query results, charts, and a customer segmentation summary.
"""
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import os

sns.set_style("whitegrid")
os.makedirs("charts", exist_ok=True)

# ---------- STEP 1: Load data ----------
# NOTE: column names vary slightly across Superstore CSV versions.
# This script auto-detects common column name variants.
df = pd.read_csv("Superstore.csv", encoding="latin1")
df.columns = [c.strip() for c in df.columns]

# Normalize common column name variants
rename_map = {
    "Order Date": "OrderDate", "Ship Date": "ShipDate", "Customer ID": "CustomerID",
    "Customer Name": "CustomerName", "Product Name": "ProductName", "Sub-Category": "SubCategory",
}
df = df.rename(columns=rename_map)
df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")

conn = sqlite3.connect("superstore.db")
df.to_sql("orders", conn, index=False, if_exists="replace")
print(f"Loaded {len(df)} order records into superstore.db\n")

# ---------- STEP 2: SQL Queries ----------
queries = {
    "Total sales & profit overview": """
        SELECT ROUND(SUM(Sales),2) AS total_sales,
               ROUND(SUM(Profit),2) AS total_profit,
               ROUND(SUM(Profit)*100.0/SUM(Sales),2) AS profit_margin_pct
        FROM orders;
    """,
    "Sales & profit by region": """
        SELECT Region,
               ROUND(SUM(Sales),2) AS total_sales,
               ROUND(SUM(Profit),2) AS total_profit,
               ROUND(SUM(Profit)*100.0/SUM(Sales),2) AS profit_margin_pct
        FROM orders
        GROUP BY Region
        ORDER BY total_sales DESC;
    """,
    "Sales & profit by category": """
        SELECT Category,
               ROUND(SUM(Sales),2) AS total_sales,
               ROUND(SUM(Profit),2) AS total_profit,
               ROUND(SUM(Profit)*100.0/SUM(Sales),2) AS profit_margin_pct
        FROM orders
        GROUP BY Category
        ORDER BY total_sales DESC;
    """,
    "Profit margin by discount band": """
        SELECT
          CASE
            WHEN Discount = 0 THEN 'No Discount'
            WHEN Discount <= 0.2 THEN '1-20%'
            WHEN Discount <= 0.4 THEN '21-40%'
            ELSE '40%+'
          END AS discount_band,
          COUNT(*) AS num_orders,
          ROUND(SUM(Sales),2) AS total_sales,
          ROUND(SUM(Profit),2) AS total_profit,
          ROUND(SUM(Profit)*100.0/SUM(Sales),2) AS profit_margin_pct
        FROM orders
        GROUP BY discount_band
        ORDER BY profit_margin_pct DESC;
    """,
    "Top 5 sub-categories losing money": """
        SELECT SubCategory,
               ROUND(SUM(Sales),2) AS total_sales,
               ROUND(SUM(Profit),2) AS total_profit
        FROM orders
        GROUP BY SubCategory
        HAVING total_profit < 0
        ORDER BY total_profit ASC
        LIMIT 5;
    """,
}

results = {}
print("="*70)
for title, q in queries.items():
    result = pd.read_sql_query(q, conn)
    results[title] = result
    print(f"\n--- {title} ---")
    print(result.to_string(index=False))
print("\n" + "="*70)

with open("sql_results.txt", "w") as f:
    for title, result in results.items():
        f.write(f"--- {title} ---\n")
        f.write(result.to_string(index=False))
        f.write("\n\n")

# ---------- STEP 3: RFM Customer Segmentation ----------
# Recency, Frequency, Monetary - the key differentiator for this project
snapshot_date = df["OrderDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg(
    Recency=("OrderDate", lambda x: (snapshot_date - x.max()).days),
    Frequency=("OrderDate", "count"),
    Monetary=("Sales", "sum")
).reset_index()

# Score each dimension 1-4 (4 = best)
rfm["R_Score"] = pd.qcut(rfm["Recency"], 4, labels=[4,3,2,1]).astype(int)
rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 4, labels=[1,2,3,4]).astype(int)
rfm["M_Score"] = pd.qcut(rfm["Monetary"], 4, labels=[1,2,3,4]).astype(int)
rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

def segment(score):
    if score >= 10: return "Champions"
    elif score >= 8: return "Loyal Customers"
    elif score >= 6: return "Potential Loyalists"
    elif score >= 4: return "At Risk"
    else: return "Lost"

rfm["Segment"] = rfm["RFM_Score"].apply(segment)
rfm.to_csv("rfm_segments.csv", index=False)

segment_summary = rfm.groupby("Segment").agg(
    customers=("CustomerID", "count"),
    avg_monetary=("Monetary", "mean"),
    total_monetary=("Monetary", "sum")
).reset_index().sort_values("total_monetary", ascending=False)

print("\n--- RFM Customer Segmentation ---")
print(segment_summary.to_string(index=False))

# ---------- STEP 4: Charts ----------

plt.figure(figsize=(6,4))
reg = results["Sales & profit by region"]
sns.barplot(data=reg, x="Region", y="total_sales", palette="Blues_d")
plt.title("Total Sales by Region")
plt.ylabel("Sales ($)")
plt.tight_layout()
plt.savefig("charts/sales_by_region.png", dpi=150)
plt.close()

plt.figure(figsize=(6,4))
disc = results["Profit margin by discount band"]
sns.barplot(data=disc, x="discount_band", y="profit_margin_pct", palette="Reds_d")
plt.title("Profit Margin % by Discount Band")
plt.ylabel("Profit Margin (%)")
plt.xlabel("Discount Band")
plt.tight_layout()
plt.savefig("charts/margin_by_discount.png", dpi=150)
plt.close()

plt.figure(figsize=(6,4))
cat = results["Sales & profit by category"]
sns.barplot(data=cat, x="Category", y="profit_margin_pct", palette="Greens_d")
plt.title("Profit Margin % by Category")
plt.ylabel("Profit Margin (%)")
plt.tight_layout()
plt.savefig("charts/margin_by_category.png", dpi=150)
plt.close()

plt.figure(figsize=(6,4))
sns.barplot(data=segment_summary, x="Segment", y="total_monetary", palette="Purples_d")
plt.title("Total Revenue by Customer Segment (RFM)")
plt.ylabel("Total Revenue ($)")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig("charts/rfm_revenue_by_segment.png", dpi=150)
plt.close()

print("\n4 charts saved to /charts folder")

# ---------- STEP 5: Auto-generate insight ----------
worst_discount = disc.iloc[-1]
best_region = reg.iloc[0]
worst_margin_cat = cat.sort_values("profit_margin_pct").iloc[0]
champions = segment_summary[segment_summary["Segment"]=="Champions"]
champ_pct_revenue = champions["total_monetary"].values[0] / segment_summary["total_monetary"].sum() * 100 if len(champions) else 0

insight = f"""
KEY INSIGHT (auto-generated — verify and use in your README):

{best_region['Region']} generates the highest total sales (${best_region['total_sales']:,.0f}) with a
{best_region['profit_margin_pct']}% profit margin.

Orders in the '{worst_discount['discount_band']}' discount band have the lowest profit margin at
{worst_discount['profit_margin_pct']}%, despite generating ${worst_discount['total_sales']:,.0f} in sales —
indicating discounting is eroding margin faster than it's driving incremental revenue.

'{worst_margin_cat['Category']}' has the weakest profit margin among categories at {worst_margin_cat['profit_margin_pct']}%.

RFM Segmentation: 'Champions' customers make up {len(rfm[rfm['Segment']=='Champions'])} of {len(rfm)} total customers but
contribute {champ_pct_revenue:.1f}% of total revenue — a small, high-value segment worth prioritising
for retention and loyalty programs over broad discounting.

RECOMMENDATION: Reduce blanket discounting above 20%, especially in low-margin categories, and
reallocate retention budget toward personalised offers for 'Champions' and 'Loyal Customers' segments
rather than broad markdowns that erode margin without proportionally growing revenue.
"""
print(insight)

with open("insight_summary.txt", "w") as f:
    f.write(insight)

print("\nDONE. Files generated: superstore.db, sql_results.txt, rfm_segments.csv, insight_summary.txt, /charts/*.png")
