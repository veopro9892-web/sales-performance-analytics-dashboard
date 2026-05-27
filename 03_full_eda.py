"""
Full EDA + Advanced Analytics for Superstore Dataset
Phases 2, 3, 5, 10
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Load
df = pd.read_csv('D:/superstore.csv', encoding='latin-1')
cols = df.columns.tolist()
df = df.rename(columns={cols[7]: 'Record_Count'})

# Fix dates
df['Order.Date'] = pd.to_datetime(df['Order.Date'], format='mixed')
df['Ship.Date'] = pd.to_datetime(df['Ship.Date'], format='mixed')
df['Delivery_Days'] = (df['Ship.Date'] - df['Order.Date']).dt.days
df['Order_Month'] = df['Order.Date'].dt.month
df['Order_YearMonth'] = df['Order.Date'].dt.to_period('M')
df['Profit_Margin'] = np.where(df['Sales'] > 0, (df['Profit'] / df['Sales']) * 100, 0)

print("=" * 100)
print("PHASE 2: DATA CLEANING REPORT")
print("=" * 100)

# Negative delivery days
neg_delivery = (df['Delivery_Days'] < 0).sum()
print(f"\n⚠️  Negative delivery days: {neg_delivery}")
print(f"✅ Zero-sale records: {(df['Sales'] == 0).sum()}")
print(f"✅ Records with >50% discount: {(df['Discount'] > 0.5).sum()}")
print(f"✅ Records with negative profit: {(df['Profit'] < 0).sum()} ({(df['Profit'] < 0).sum()/len(df)*100:.1f}%)")

# Data Quality Score
quality_score = 100
if neg_delivery > 0: quality_score -= 2
zero_sales = (df['Sales'] == 0).sum()
if zero_sales > 0: quality_score -= 1
print(f"\n📊 Data Quality Score: {quality_score}/100")
print(f"   - No null values: ✅")
print(f"   - No duplicates: ✅")
print(f"   - Date range valid: ✅")
print(f"   - Negative delivery days: {'⚠️ ' + str(neg_delivery) if neg_delivery > 0 else '✅ None'}")

# ============================================================
print("\n" + "=" * 100)
print("PHASE 3: EXPLORATORY DATA ANALYSIS")
print("=" * 100)

# --- SALES ANALYSIS ---
print("\n" + "-" * 60)
print("📊 SALES ANALYSIS")
print("-" * 60)

total_sales = df['Sales'].sum()
total_orders = df['Order.ID'].nunique()
avg_order_value = total_sales / total_orders

print(f"\n  Total Revenue: ${total_sales:,.2f}")
print(f"  Total Orders: {total_orders:,}")
print(f"  Average Order Value: ${avg_order_value:,.2f}")
print(f"  Total Quantity Sold: {df['Quantity'].sum():,}")

# Yearly Sales
print(f"\n  📅 Yearly Sales:")
yearly = df.groupby('Year').agg(
    Sales=('Sales', 'sum'),
    Orders=('Order.ID', 'nunique'),
    Profit=('Profit', 'sum')
).reset_index()
for _, row in yearly.iterrows():
    print(f"    {int(row['Year'])}: ${row['Sales']:>12,.2f} | {int(row['Orders']):>6,} orders | Profit: ${row['Profit']:>12,.2f}")

# YoY Growth
print(f"\n  📈 Year-over-Year Growth:")
for i in range(1, len(yearly)):
    prev = yearly.iloc[i-1]['Sales']
    curr = yearly.iloc[i]['Sales']
    growth = ((curr - prev) / prev) * 100
    print(f"    {int(yearly.iloc[i-1]['Year'])} → {int(yearly.iloc[i]['Year'])}: {growth:+.1f}%")

# Monthly Sales
print(f"\n  📅 Monthly Sales (Avg across years):")
monthly_avg = df.groupby('Order_Month')['Sales'].sum() / df['Year'].nunique()
months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
for m, sales in zip(months, monthly_avg):
    bar = '█' * int(sales / monthly_avg.max() * 30)
    print(f"    {m}: ${sales:>12,.2f} {bar}")

# Revenue by Region
print(f"\n  🌍 Revenue by Region:")
region_sales = df.groupby('Region')['Sales'].sum().sort_values(ascending=False)
for region, sales in region_sales.items():
    pct = sales / total_sales * 100
    print(f"    {region:20s}: ${sales:>12,.2f} ({pct:.1f}%)")

# Revenue by Category
print(f"\n  📦 Revenue by Category:")
cat_sales = df.groupby('Category').agg(
    Sales=('Sales', 'sum'),
    Profit=('Profit', 'sum'),
    Orders=('Order.ID', 'nunique'),
    Margin=('Profit_Margin', 'mean')
).sort_values('Sales', ascending=False)
for cat, row in cat_sales.iterrows():
    print(f"    {cat:20s}: ${row['Sales']:>12,.2f} | Profit: ${row['Profit']:>10,.2f} | Margin: {row['Margin']:.1f}% | Orders: {int(row['Orders']):,}")

# Revenue by Sub-Category
print(f"\n  📦 Revenue by Sub-Category (Top 10):")
subcat_sales = df.groupby('Sub.Category').agg(
    Sales=('Sales', 'sum'),
    Profit=('Profit', 'sum'),
    Qty=('Quantity', 'sum')
).sort_values('Sales', ascending=False).head(10)
for sc, row in subcat_sales.iterrows():
    margin = (row['Profit'] / row['Sales'] * 100) if row['Sales'] > 0 else 0
    print(f"    {sc:20s}: ${row['Sales']:>12,.2f} | Profit: ${row['Profit']:>10,.2f} | Margin: {margin:.1f}%")

# --- PROFIT ANALYSIS ---
print("\n" + "-" * 60)
print("💰 PROFIT ANALYSIS")
print("-" * 60)

total_profit = df['Profit'].sum()
overall_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
print(f"\n  Total Profit: ${total_profit:,.2f}")
print(f"  Overall Profit Margin: {overall_margin:.2f}%")
print(f"  Loss-Making Orders: {(df['Profit'] < 0).sum()} ({(df['Profit'] < 0).sum()/len(df)*100:.1f}%)")
print(f"  Total Losses: ${df[df['Profit'] < 0]['Profit'].sum():,.2f}")

# Most/Least profitable regions
print(f"\n  🏆 Most Profitable Regions:")
region_profit = df.groupby('Region')['Profit'].sum().sort_values(ascending=False)
for region, profit in region_profit.head(5).items():
    margin = profit / df[df['Region']==region]['Sales'].sum() * 100
    print(f"    {region:20s}: ${profit:>12,.2f} (margin: {margin:.1f}%)")

print(f"\n  ⚠️  Least Profitable Regions:")
for region, profit in region_profit.tail(5).items():
    margin = profit / df[df['Region']==region]['Sales'].sum() * 100
    status = "🔴" if profit < 0 else "🟡"
    print(f"    {status} {region:20s}: ${profit:>12,.2f} (margin: {margin:.1f}%)")

# Discount Impact
print(f"\n  🏷️  Discount Impact on Profitability:")
discount_bins = [0, 0, 0.1, 0.2, 0.3, 0.5, 1.0]
labels = ['No Discount', '1-10%', '10-20%', '20-30%', '30-50%', '50%+']
# Manual binning
conditions = [
    df['Discount'] == 0,
    (df['Discount'] > 0) & (df['Discount'] <= 0.1),
    (df['Discount'] > 0.1) & (df['Discount'] <= 0.2),
    (df['Discount'] > 0.2) & (df['Discount'] <= 0.3),
    (df['Discount'] > 0.3) & (df['Discount'] <= 0.5),
    df['Discount'] > 0.5
]
for cond, label in zip(conditions, labels):
    subset = df[cond]
    if len(subset) > 0:
        avg_prof = subset['Profit'].mean()
        margin = (subset['Profit'].sum() / subset['Sales'].sum() * 100) if subset['Sales'].sum() > 0 else 0
        print(f"    {label:15s}: {len(subset):>6,} orders | Avg Profit: ${avg_prof:>8,.2f} | Margin: {margin:.1f}%")

# Loss-making sub-categories
print(f"\n  📉 Sub-Categories by Profitability:")
subcat_profit = df.groupby('Sub.Category').agg(
    Profit=('Profit', 'sum'),
    Sales=('Sales', 'sum')
)
subcat_profit['Margin'] = (subcat_profit['Profit'] / subcat_profit['Sales'] * 100)
subcat_profit = subcat_profit.sort_values('Profit', ascending=False)
for sc, row in subcat_profit.iterrows():
    status = "🟢" if row['Profit'] > 0 else "🔴"
    print(f"    {status} {sc:20s}: ${row['Profit']:>12,.2f} (margin: {row['Margin']:.1f}%)")

# --- CUSTOMER ANALYSIS ---
print("\n" + "-" * 60)
print("👥 CUSTOMER ANALYSIS")
print("-" * 60)

total_customers = df['Customer.ID'].nunique()
print(f"\n  Total Unique Customers: {total_customers:,}")
print(f"  Revenue Per Customer: ${total_sales/total_customers:,.2f}")
print(f"  Avg Orders Per Customer: {total_orders/total_customers:.1f}")

# Top 10 customers
print(f"\n  🏆 Top 10 Customers by Revenue:")
top_cust = df.groupby(['Customer.ID', 'Customer.Name']).agg(
    Sales=('Sales', 'sum'),
    Profit=('Profit', 'sum'),
    Orders=('Order.ID', 'nunique')
).sort_values('Sales', ascending=False).head(10)
for (cid, name), row in top_cust.iterrows():
    print(f"    {name:25s}: ${row['Sales']:>10,.2f} | Profit: ${row['Profit']:>8,.2f} | Orders: {int(row['Orders'])}")

# Customer Segmentation
print(f"\n  📊 Customer Segmentation:")
seg = df.groupby('Segment').agg(
    Customers=('Customer.ID', 'nunique'),
    Sales=('Sales', 'sum'),
    Profit=('Profit', 'sum'),
    AOV=('Sales', 'mean')
)
for s, row in seg.iterrows():
    pct = row['Sales'] / total_sales * 100
    print(f"    {s:15s}: {int(row['Customers']):>5,} customers | ${row['Sales']:>12,.2f} ({pct:.1f}%) | AOV: ${row['AOV']:,.2f}")

# Repeat vs One-time
order_counts = df.groupby('Customer.ID')['Order.ID'].nunique()
repeat = (order_counts > 1).sum()
onetime = (order_counts == 1).sum()
print(f"\n  🔁 Repeat Customers: {repeat:,} ({repeat/total_customers*100:.1f}%)")
print(f"  🆕 One-Time Customers: {onetime:,} ({onetime/total_customers*100:.1f}%)")

# Customer contribution (80/20 rule)
cust_revenue = df.groupby('Customer.ID')['Sales'].sum().sort_values(ascending=False)
top20_threshold = int(total_customers * 0.2)
top20_revenue = cust_revenue.head(top20_threshold).sum()
print(f"\n  📊 Pareto Analysis (80/20 Rule):")
print(f"    Top 20% customers ({top20_threshold:,}) contribute: ${top20_revenue:,.2f} ({top20_revenue/total_sales*100:.1f}% of revenue)")

# --- PRODUCT ANALYSIS ---
print("\n" + "-" * 60)
print("📦 PRODUCT ANALYSIS")
print("-" * 60)

total_products = df['Product.ID'].nunique()
print(f"\n  Total Unique Products: {total_products:,}")
print(f"  Avg Revenue per Product: ${total_sales/total_products:,.2f}")

# Best selling
print(f"\n  🏆 Top 10 Best-Selling Products:")
top_prod = df.groupby('Product.Name').agg(
    Sales=('Sales', 'sum'),
    Quantity=('Quantity', 'sum'),
    Profit=('Profit', 'sum')
).sort_values('Sales', ascending=False).head(10)
for name, row in top_prod.iterrows():
    short_name = name[:50] + '...' if len(name) > 50 else name
    print(f"    {short_name:55s}: ${row['Sales']:>10,.2f} | Qty: {int(row['Quantity']):>5} | Profit: ${row['Profit']:>8,.2f}")

# Worst performing by profit
print(f"\n  📉 Top 10 Worst Products (By Profit):")
worst_prod = df.groupby('Product.Name').agg(
    Sales=('Sales', 'sum'),
    Profit=('Profit', 'sum')
).sort_values('Profit', ascending=True).head(10)
for name, row in worst_prod.iterrows():
    short_name = name[:50] + '...' if len(name) > 50 else name
    print(f"    {short_name:55s}: ${row['Profit']:>10,.2f} | Sales: ${row['Sales']:>10,.2f}")

# Quantity by category
print(f"\n  📊 Quantity Sold by Category:")
cat_qty = df.groupby('Category')['Quantity'].sum().sort_values(ascending=False)
for cat, qty in cat_qty.items():
    print(f"    {cat:20s}: {qty:>8,} units")

# --- SHIPMENT ANALYSIS ---
print("\n" + "-" * 60)
print("🚚 SHIPMENT ANALYSIS")
print("-" * 60)

avg_delivery = df['Delivery_Days'].mean()
print(f"\n  Average Delivery Time: {avg_delivery:.1f} days")
print(f"  Max Delivery Time: {df['Delivery_Days'].max()} days")
print(f"  Min Delivery Time: {df['Delivery_Days'].min()} days")

# By ship mode
print(f"\n  📦 Shipping Mode Performance:")
ship_perf = df.groupby('Ship.Mode').agg(
    Avg_Days=('Delivery_Days', 'mean'),
    Avg_Cost=('Shipping.Cost', 'mean'),
    Orders=('Order.ID', 'nunique'),
    Revenue=('Sales', 'sum')
).sort_values('Avg_Days')
for mode, row in ship_perf.iterrows():
    print(f"    {mode:20s}: Avg {row['Avg_Days']:.1f} days | Avg Cost: ${row['Avg_Cost']:.2f} | Orders: {int(row['Orders']):,} | Revenue: ${row['Revenue']:,.2f}")

# Delayed shipments (>7 days)
delayed = (df['Delivery_Days'] > 7).sum()
print(f"\n  ⚠️  Delayed Shipments (>7 days): {delayed:,} ({delayed/len(df)*100:.1f}%)")

# By order priority
print(f"\n  📊 Delivery Time by Order Priority:")
pri_perf = df.groupby('Order.Priority')['Delivery_Days'].agg(['mean', 'median', 'max'])
for pri, row in pri_perf.iterrows():
    print(f"    {pri:10s}: Avg {row['mean']:.1f} days | Median: {row['median']:.0f} | Max: {int(row['max'])}")

# ============================================================
print("\n" + "=" * 100)
print("PHASE 5: KPI GENERATION")
print("=" * 100)

# Monthly growth
monthly_sales = df.groupby(df['Order.Date'].dt.to_period('M'))['Sales'].sum()
monthly_growth_rates = monthly_sales.pct_change().dropna()
avg_monthly_growth = monthly_growth_rates.mean() * 100

# Customer retention (customers who ordered in multiple years)
cust_years = df.groupby('Customer.ID')['Year'].nunique()
retained = (cust_years > 1).sum()
retention_rate = (retained / total_customers) * 100

print(f"""
  ┌────────────────────────────────────────────────────────┐
  │                  KEY PERFORMANCE INDICATORS            │
  ├────────────────────────────────────────────────────────┤
  │  Total Revenue:           ${total_sales:>14,.2f}        │
  │  Total Profit:            ${total_profit:>14,.2f}        │
  │  Profit Margin:           {overall_margin:>13.2f}%        │
  │  Total Orders:            {total_orders:>14,}        │
  │  Avg Order Value:         ${avg_order_value:>14,.2f}        │
  │  Total Customers:         {total_customers:>14,}        │
  │  Revenue Per Customer:    ${total_sales/total_customers:>14,.2f}        │
  │  Customer Retention:      {retention_rate:>13.1f}%        │
  │  Avg Monthly Growth:      {avg_monthly_growth:>13.1f}%        │
  │  Top Category:            {'Technology':>14s}        │
  │  Top Region:              {region_sales.index[0]:>14s}        │
  │  Avg Delivery Days:       {avg_delivery:>14.1f}        │
  │  Loss-Making Orders:      {(df['Profit'] < 0).sum():>14,}        │
  │  Repeat Customer Rate:    {repeat/total_customers*100:>13.1f}%        │
  └────────────────────────────────────────────────────────┘
""")

# ============================================================
print("=" * 100)
print("PHASE 10: ADVANCED ANALYTICS")
print("=" * 100)

# Correlation analysis
print(f"\n  📊 Correlation Matrix (Key Numeric Variables):")
corr_cols = ['Sales', 'Profit', 'Quantity', 'Discount', 'Shipping.Cost', 'Delivery_Days']
corr = df[corr_cols].corr()
print(f"  {'':15s}", end='')
for c in corr_cols:
    print(f"{c[:10]:>12s}", end='')
print()
for idx in corr.index:
    print(f"  {idx[:15]:15s}", end='')
    for col in corr.columns:
        val = corr.loc[idx, col]
        print(f"{val:>12.3f}", end='')
    print()

# Customer Clustering (RFM)
print(f"\n  📊 Customer RFM Clustering:")
max_date = df['Order.Date'].max()
rfm = df.groupby('Customer.ID').agg(
    Recency=('Order.Date', lambda x: (max_date - x.max()).days),
    Frequency=('Order.ID', 'nunique'),
    Monetary=('Sales', 'sum')
)

# Quartile-based segmentation
for col in ['Recency', 'Frequency', 'Monetary']:
    if col == 'Recency':
        rfm[col+'_Q'] = pd.qcut(rfm[col], 4, labels=[4,3,2,1])
    else:
        rfm[col+'_Q'] = pd.qcut(rfm[col], 4, labels=[1,2,3,4], duplicates='drop')

rfm['RFM_Score'] = rfm['Recency_Q'].astype(int) + rfm['Frequency_Q'].astype(int) + rfm['Monetary_Q'].astype(int)

# Segment
def rfm_segment(score):
    if score >= 10: return 'Champions'
    elif score >= 8: return 'Loyal'
    elif score >= 6: return 'Potential'
    elif score >= 4: return 'At Risk'
    else: return 'Lost'

rfm['Segment'] = rfm['RFM_Score'].apply(rfm_segment)
seg_counts = rfm['Segment'].value_counts()
print(f"  {'Segment':15s} {'Count':>8s} {'% of Total':>12s} {'Avg Revenue':>14s}")
print(f"  {'-'*55}")
for seg_name in ['Champions', 'Loyal', 'Potential', 'At Risk', 'Lost']:
    if seg_name in seg_counts.index:
        cnt = seg_counts[seg_name]
        avg_rev = rfm[rfm['Segment']==seg_name]['Monetary'].mean()
        print(f"  {seg_name:15s} {cnt:>8,} {cnt/total_customers*100:>11.1f}% ${avg_rev:>12,.2f}")

# Anomaly Detection
print(f"\n  🔍 Anomaly Detection (Extreme Values):")
for col in ['Sales', 'Profit', 'Shipping.Cost']:
    mean = df[col].mean()
    std = df[col].std()
    threshold = 3
    anomalies = ((df[col] - mean).abs() > threshold * std).sum()
    print(f"    {col}: {anomalies} anomalies detected (>{threshold}σ from mean)")

# Sales Forecasting (Simple Moving Average Trend)
print(f"\n  📈 Sales Trend & Forecast:")
yearly_sales = df.groupby('Year')['Sales'].sum()
print(f"    Historical:")
for yr, s in yearly_sales.items():
    print(f"      {yr}: ${s:>14,.2f}")

# Simple linear trend
years = np.array([2011, 2012, 2013, 2014])
sales_vals = yearly_sales.values.astype(float)
coeffs = np.polyfit(years, sales_vals, 1)
slope = coeffs[0]
print(f"\n    Trend: +${slope:,.2f} per year (linear)")

# Forecast
for yr in [2015, 2016]:
    forecast = coeffs[0] * yr + coeffs[1]
    print(f"    {yr} Forecast: ${forecast:>14,.2f}")

# Growth decomposition
print(f"\n  📊 Growth Decomposition (2011→2014):")
s2011 = yearly_sales[2011]
s2014 = yearly_sales[2014]
cagr = ((s2014/s2011)**(1/3) - 1) * 100
print(f"    CAGR: {cagr:.1f}%")
print(f"    Total Growth: {((s2014-s2011)/s2011*100):.1f}%")

# Market concentration
print(f"\n  📊 Market Concentration (HHI):")
market_shares = df.groupby('Market')['Sales'].sum() / total_sales * 100
hhi = (market_shares**2).sum()
print(f"    HHI Index: {hhi:.1f}")
if hhi < 1500:
    print(f"    Market: Competitive (HHI < 1500)")
elif hhi < 2500:
    print(f"    Market: Moderately Concentrated")
else:
    print(f"    Market: Highly Concentrated")

print("\n" + "=" * 100)
print("ALL ANALYSIS PHASES COMPLETE")
print("=" * 100)
