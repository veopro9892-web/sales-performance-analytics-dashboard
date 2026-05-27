import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

# ── Setup ───────────────────────────────────────────────────────────────────
plt.style.use('dark_background')
CHARTS_DIR = r'C:\Users\vinayak.DESKTOP-OUHVD1B\.gemini\antigravity\scratch\superstore-analytics\charts'
os.makedirs(CHARTS_DIR, exist_ok=True)

DATA_PATH = r'D:\superstore.csv'
df = pd.read_csv(DATA_PATH, encoding='latin-1')

# Rename garbled column at index 7
garbled_col = df.columns[7]
df.rename(columns={garbled_col: 'Record_Count'}, inplace=True)

# Parse dates
df['Order.Date'] = pd.to_datetime(df['Order.Date'], dayfirst=True, errors='coerce')
df['Ship.Date'] = pd.to_datetime(df['Ship.Date'], dayfirst=True, errors='coerce')
df['YearMonth'] = df['Order.Date'].dt.to_period('M')
df['Month'] = df['Order.Date'].dt.month
df['MonthName'] = df['Order.Date'].dt.month_name()
if 'Year' not in df.columns:
    df['Year'] = df['Order.Date'].dt.year

# Color palettes
VIBRANT = ['#00BFFF', '#FF6B6B', '#50C878', '#FFD700', '#FF69B4', '#9370DB', '#FF8C00', '#00CED1']
GRADIENT_BLUE = sns.color_palette('cool', 17)
GRADIENT_WARM = sns.color_palette('autumn_r', 10)

def currency_fmt(x, _=None):
    if abs(x) >= 1e6:
        return f'${x/1e6:.1f}M'
    elif abs(x) >= 1e3:
        return f'${x/1e3:.0f}K'
    else:
        return f'${x:,.0f}'

def save_chart(fig, name):
    path = os.path.join(CHARTS_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close(fig)
    print(f'  ✓ {name}')

generated = []

# ═══════════════════════════════════════════════════════════════════════════
# 1. Monthly Sales Trend
# ═══════════════════════════════════════════════════════════════════════════
try:
    monthly = df.groupby('YearMonth')['Sales'].sum().reset_index()
    monthly['YearMonth'] = monthly['YearMonth'].dt.to_timestamp()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    ax.plot(monthly['YearMonth'], monthly['Sales'], color='#00BFFF', linewidth=2.5,
            marker='o', markersize=5, markerfacecolor='#FFD700', markeredgecolor='#FFD700', zorder=5)
    ax.fill_between(monthly['YearMonth'], monthly['Sales'], alpha=0.15, color='#00BFFF')
    ax.set_title('Monthly Sales Trend (2011–2014)', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Month', fontsize=14, color='#cccccc')
    ax.set_ylabel('Sales ($)', fontsize=14, color='#cccccc')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='y', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'monthly_sales_trend.png')
    generated.append('monthly_sales_trend.png')
except Exception as e:
    print(f'  ✗ monthly_sales_trend.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 2. Yearly Sales Comparison
# ═══════════════════════════════════════════════════════════════════════════
try:
    yearly = df.groupby('Year')['Sales'].sum().reset_index()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    colors_yr = ['#FF6B6B', '#FFD700', '#50C878', '#00BFFF']
    bars = ax.bar(yearly['Year'].astype(str), yearly['Sales'], color=colors_yr[:len(yearly)],
                  edgecolor='white', linewidth=0.5, width=0.6)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + h*0.02, currency_fmt(h),
                ha='center', va='bottom', fontsize=13, fontweight='bold', color='white')
    ax.set_title('Yearly Total Sales Comparison', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Year', fontsize=14, color='#cccccc')
    ax.set_ylabel('Total Sales ($)', fontsize=14, color='#cccccc')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='y', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'yearly_sales_comparison.png')
    generated.append('yearly_sales_comparison.png')
except Exception as e:
    print(f'  ✗ yearly_sales_comparison.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 3. Sales by Category
# ═══════════════════════════════════════════════════════════════════════════
try:
    cat_sales = df.groupby('Category')['Sales'].sum().sort_values()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    colors_cat = ['#FF6B6B', '#FFD700', '#00BFFF']
    bars = ax.barh(cat_sales.index, cat_sales.values, color=colors_cat, edgecolor='white', linewidth=0.5, height=0.5)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + w*0.02, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='left', va='center', fontsize=13, fontweight='bold', color='white')
    ax.set_title('Sales by Category', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Total Sales ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'sales_by_category.png')
    generated.append('sales_by_category.png')
except Exception as e:
    print(f'  ✗ sales_by_category.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 4. Sales by Sub-Category
# ═══════════════════════════════════════════════════════════════════════════
try:
    sub_sales = df.groupby('Sub.Category')['Sales'].sum().sort_values()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    cmap = plt.cm.cool(np.linspace(0.2, 0.9, len(sub_sales)))
    bars = ax.barh(sub_sales.index, sub_sales.values, color=cmap, edgecolor='white', linewidth=0.3)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + w*0.01, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='left', va='center', fontsize=10, color='white')
    ax.set_title('Sales by Sub-Category', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Total Sales ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'sales_by_subcategory.png')
    generated.append('sales_by_subcategory.png')
except Exception as e:
    print(f'  ✗ sales_by_subcategory.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 5. Sales by Region
# ═══════════════════════════════════════════════════════════════════════════
try:
    reg_sales = df.groupby('Region')['Sales'].sum().sort_values()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    cmap = plt.cm.plasma(np.linspace(0.2, 0.85, len(reg_sales)))
    bars = ax.barh(reg_sales.index, reg_sales.values, color=cmap, edgecolor='white', linewidth=0.3)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + w*0.01, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='left', va='center', fontsize=10, color='white')
    ax.set_title('Sales by Region', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Total Sales ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'sales_by_region.png')
    generated.append('sales_by_region.png')
except Exception as e:
    print(f'  ✗ sales_by_region.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 6. Profit by Region (green/red coded)
# ═══════════════════════════════════════════════════════════════════════════
try:
    reg_profit = df.groupby('Region')['Profit'].sum().sort_values()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    colors_pr = ['#FF4444' if v < 0 else '#50C878' for v in reg_profit.values]
    bars = ax.barh(reg_profit.index, reg_profit.values, color=colors_pr, edgecolor='white', linewidth=0.3)
    for bar in bars:
        w = bar.get_width()
        offset = abs(w) * 0.03
        ha = 'left' if w >= 0 else 'right'
        xpos = w + offset if w >= 0 else w - offset
        ax.text(xpos, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha=ha, va='center', fontsize=10, fontweight='bold', color='white')
    ax.axvline(x=0, color='white', linewidth=0.8, alpha=0.5)
    ax.set_title('Profit by Region (Green = Profit, Red = Loss)', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Total Profit ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'profit_by_region.png')
    generated.append('profit_by_region.png')
except Exception as e:
    print(f'  ✗ profit_by_region.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 7. Profit Margin % by Category
# ═══════════════════════════════════════════════════════════════════════════
try:
    cat_margin = df.groupby('Category').agg({'Profit': 'sum', 'Sales': 'sum'}).reset_index()
    cat_margin['Margin%'] = (cat_margin['Profit'] / cat_margin['Sales']) * 100
    cat_margin = cat_margin.sort_values('Margin%')
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    colors_m = ['#FF6B6B', '#FFD700', '#50C878']
    bars = ax.bar(cat_margin['Category'], cat_margin['Margin%'], color=colors_m, edgecolor='white',
                  linewidth=0.5, width=0.5)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.3, f'{h:.1f}%',
                ha='center', va='bottom', fontsize=14, fontweight='bold', color='white')
    ax.set_title('Profit Margin % by Category', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_ylabel('Profit Margin (%)', fontsize=14, color='#cccccc')
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='y', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'profit_margin_by_category.png')
    generated.append('profit_margin_by_category.png')
except Exception as e:
    print(f'  ✗ profit_margin_by_category.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 8. Top 10 Customers by Revenue
# ═══════════════════════════════════════════════════════════════════════════
try:
    top_cust = df.groupby('Customer.Name')['Sales'].sum().nlargest(10).sort_values()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    cmap = plt.cm.autumn_r(np.linspace(0.2, 0.9, 10))
    bars = ax.barh(top_cust.index, top_cust.values, color=cmap, edgecolor='white', linewidth=0.3)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + w*0.01, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='left', va='center', fontsize=11, fontweight='bold', color='white')
    ax.set_title('Top 10 Customers by Revenue', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Total Sales ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'top10_customers.png')
    generated.append('top10_customers.png')
except Exception as e:
    print(f'  ✗ top10_customers.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 9. Customer Segment Pie Chart
# ═══════════════════════════════════════════════════════════════════════════
try:
    seg = df.groupby('Segment')['Sales'].sum()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    colors_seg = ['#00BFFF', '#FF6B6B', '#50C878']
    explode = (0.05, 0.05, 0.05)
    wedges, texts, autotexts = ax.pie(seg.values, labels=seg.index, autopct='%1.1f%%',
                                       colors=colors_seg, explode=explode,
                                       textprops={'color': 'white', 'fontsize': 14},
                                       pctdistance=0.75, startangle=140,
                                       wedgeprops={'edgecolor': 'white', 'linewidth': 1.5})
    for at in autotexts:
        at.set_fontweight('bold')
        at.set_fontsize(13)
    # Add revenue labels
    total = seg.sum()
    legend_labels = [f'{name}: {currency_fmt(val)} ({val/total*100:.1f}%)' for name, val in zip(seg.index, seg.values)]
    ax.legend(legend_labels, loc='lower right', fontsize=11, framealpha=0.3,
              facecolor='#2a2a3e', edgecolor='#555555', labelcolor='white')
    ax.set_title('Revenue Share by Customer Segment', fontsize=20, fontweight='bold', color='white', pad=20)
    fig.tight_layout()
    save_chart(fig, 'customer_segment_analysis.png')
    generated.append('customer_segment_analysis.png')
except Exception as e:
    print(f'  ✗ customer_segment_analysis.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 10. Shipping Mode Analysis
# ═══════════════════════════════════════════════════════════════════════════
try:
    ship_count = df['Ship.Mode'].value_counts()
    df['DeliveryDays'] = (df['Ship.Date'] - df['Order.Date']).dt.days
    ship_avg = df.groupby('Ship.Mode')['DeliveryDays'].mean()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 8), facecolor='#1a1a2e')
    ax1.set_facecolor('#1a1a2e')
    ax2.set_facecolor('#1a1a2e')

    colors_ship = ['#00BFFF', '#FF6B6B', '#FFD700', '#50C878']
    wedges, texts, autotexts = ax1.pie(ship_count.values, labels=ship_count.index, autopct='%1.1f%%',
                                        colors=colors_ship,
                                        textprops={'color': 'white', 'fontsize': 11},
                                        wedgeprops={'edgecolor': 'white', 'linewidth': 1})
    for at in autotexts:
        at.set_fontweight('bold')
    ax1.set_title('Shipping Mode Distribution', fontsize=16, fontweight='bold', color='white', pad=15)

    ship_avg_sorted = ship_avg.sort_values()
    bars = ax2.barh(ship_avg_sorted.index, ship_avg_sorted.values, color=colors_ship[:len(ship_avg_sorted)],
                    edgecolor='white', linewidth=0.3)
    for bar in bars:
        w = bar.get_width()
        ax2.text(w + 0.1, bar.get_y() + bar.get_height()/2, f'{w:.1f} days',
                 ha='left', va='center', fontsize=12, fontweight='bold', color='white')
    ax2.set_title('Avg Delivery Time by Mode', fontsize=16, fontweight='bold', color='white', pad=15)
    ax2.set_xlabel('Average Days', fontsize=12, color='#cccccc')
    ax2.tick_params(colors='#aaaaaa')
    ax2.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'shipping_mode_analysis.png')
    generated.append('shipping_mode_analysis.png')
except Exception as e:
    print(f'  ✗ shipping_mode_analysis.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 11. Discount vs Profit Scatter
# ═══════════════════════════════════════════════════════════════════════════
try:
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    cat_colors = {'Technology': '#00BFFF', 'Furniture': '#FF6B6B', 'Office Supplies': '#50C878'}
    for cat, color in cat_colors.items():
        mask = df['Category'] == cat
        ax.scatter(df.loc[mask, 'Discount'], df.loc[mask, 'Profit'],
                   alpha=0.35, s=15, c=color, label=cat, edgecolors='none')
    ax.axhline(y=0, color='white', linewidth=0.8, alpha=0.5, linestyle='--')
    ax.set_title('Discount vs Profit by Category', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Discount', fontsize=14, color='#cccccc')
    ax.set_ylabel('Profit ($)', fontsize=14, color='#cccccc')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.legend(fontsize=12, framealpha=0.3, facecolor='#2a2a3e', edgecolor='#555555', labelcolor='white')
    ax.tick_params(colors='#aaaaaa')
    ax.grid(alpha=0.15, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'discount_vs_profit.png')
    generated.append('discount_vs_profit.png')
except Exception as e:
    print(f'  ✗ discount_vs_profit.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 12. Correlation Heatmap
# ═══════════════════════════════════════════════════════════════════════════
try:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    # Remove non-useful columns
    exclude = ['Row.ID', 'Record_Count', 'weeknum']
    numeric_cols = [c for c in numeric_cols if c not in exclude]
    corr = df[numeric_cols].corr()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    sns.heatmap(corr, mask=mask, annot=True, fmt='.2f', cmap='coolwarm', center=0,
                ax=ax, linewidths=0.5, linecolor='#333333',
                annot_kws={'fontsize': 10, 'color': 'white'},
                cbar_kws={'shrink': 0.8})
    ax.set_title('Correlation Heatmap of Numeric Variables', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.tick_params(colors='#aaaaaa')
    fig.tight_layout()
    save_chart(fig, 'sales_profit_heatmap.png')
    generated.append('sales_profit_heatmap.png')
except Exception as e:
    print(f'  ✗ sales_profit_heatmap.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 13. Monthly Profit Trend
# ═══════════════════════════════════════════════════════════════════════════
try:
    monthly_profit = df.groupby('YearMonth')['Profit'].sum().reset_index()
    monthly_profit['YearMonth'] = monthly_profit['YearMonth'].dt.to_timestamp()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    profit_colors = ['#50C878' if v >= 0 else '#FF4444' for v in monthly_profit['Profit']]
    ax.plot(monthly_profit['YearMonth'], monthly_profit['Profit'], color='#50C878', linewidth=2.5, zorder=4)
    ax.fill_between(monthly_profit['YearMonth'], monthly_profit['Profit'], 0,
                     where=monthly_profit['Profit'] >= 0, alpha=0.2, color='#50C878', interpolate=True)
    ax.fill_between(monthly_profit['YearMonth'], monthly_profit['Profit'], 0,
                     where=monthly_profit['Profit'] < 0, alpha=0.2, color='#FF4444', interpolate=True)
    ax.axhline(y=0, color='white', linewidth=0.8, alpha=0.5)
    ax.set_title('Monthly Profit Trend (2011–2014)', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Month', fontsize=14, color='#cccccc')
    ax.set_ylabel('Profit ($)', fontsize=14, color='#cccccc')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='y', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'monthly_profit_trend.png')
    generated.append('monthly_profit_trend.png')
except Exception as e:
    print(f'  ✗ monthly_profit_trend.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 14. Top 10 Products by Sales
# ═══════════════════════════════════════════════════════════════════════════
try:
    top_prod = df.groupby('Product.Name')['Sales'].sum().nlargest(10).sort_values()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    cmap = plt.cm.viridis(np.linspace(0.3, 0.9, 10))
    # Truncate long product names
    labels = [n[:40] + '...' if len(n) > 40 else n for n in top_prod.index]
    bars = ax.barh(labels, top_prod.values, color=cmap, edgecolor='white', linewidth=0.3)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + w*0.01, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='left', va='center', fontsize=10, fontweight='bold', color='white')
    ax.set_title('Top 10 Products by Sales', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Total Sales ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'top10_products.png')
    generated.append('top10_products.png')
except Exception as e:
    print(f'  ✗ top10_products.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 15. Worst 10 Products by Profit (Loss-Makers)
# ═══════════════════════════════════════════════════════════════════════════
try:
    worst_prod = df.groupby('Product.Name')['Profit'].sum().nsmallest(10).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    cmap = plt.cm.Reds(np.linspace(0.4, 0.9, 10))
    labels = [n[:40] + '...' if len(n) > 40 else n for n in worst_prod.index]
    bars = ax.barh(labels, worst_prod.values, color=cmap, edgecolor='white', linewidth=0.3)
    for bar in bars:
        w = bar.get_width()
        ax.text(w - abs(w)*0.03, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='right', va='center', fontsize=10, fontweight='bold', color='white')
    ax.axvline(x=0, color='white', linewidth=0.8, alpha=0.5)
    ax.set_title('Bottom 10 Products by Profit (Loss-Makers)', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Total Profit ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'worst10_products.png')
    generated.append('worst10_products.png')
except Exception as e:
    print(f'  ✗ worst10_products.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 16. Seasonal Sales (by Month-of-Year)
# ═══════════════════════════════════════════════════════════════════════════
try:
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    seasonal = df.groupby('MonthName')['Sales'].sum().reindex(month_order)
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    cmap = plt.cm.turbo(np.linspace(0.1, 0.9, 12))
    bars = ax.bar(range(12), seasonal.values, color=cmap, edgecolor='white', linewidth=0.3)
    ax.set_xticks(range(12))
    ax.set_xticklabels([m[:3] for m in month_order], fontsize=11)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + h*0.01, currency_fmt(h),
                ha='center', va='bottom', fontsize=9, fontweight='bold', color='white', rotation=45)
    ax.set_title('Seasonal Sales Pattern (by Month)', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Month', fontsize=14, color='#cccccc')
    ax.set_ylabel('Total Sales ($)', fontsize=14, color='#cccccc')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='y', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'seasonal_sales.png')
    generated.append('seasonal_sales.png')
except Exception as e:
    print(f'  ✗ seasonal_sales.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 17. Order Priority Distribution
# ═══════════════════════════════════════════════════════════════════════════
try:
    priority = df['Order.Priority'].value_counts()
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    colors_pri = ['#FF6B6B', '#FFD700', '#00BFFF', '#50C878']
    bars = ax.bar(priority.index, priority.values, color=colors_pri[:len(priority)],
                  edgecolor='white', linewidth=0.5, width=0.5)
    for bar in bars:
        h = bar.get_height()
        pct = h / len(df) * 100
        ax.text(bar.get_x() + bar.get_width()/2, h + h*0.01, f'{h:,.0f}\n({pct:.1f}%)',
                ha='center', va='bottom', fontsize=12, fontweight='bold', color='white')
    ax.set_title('Order Priority Distribution', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Priority Level', fontsize=14, color='#cccccc')
    ax.set_ylabel('Number of Orders', fontsize=14, color='#cccccc')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='y', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'order_priority_dist.png')
    generated.append('order_priority_dist.png')
except Exception as e:
    print(f'  ✗ order_priority_dist.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# 18. Market Performance (Sales & Profit)
# ═══════════════════════════════════════════════════════════════════════════
try:
    market = df.groupby('Market').agg({'Sales': 'sum', 'Profit': 'sum'}).sort_values('Sales', ascending=True)
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    y = np.arange(len(market))
    h = 0.35
    bars1 = ax.barh(y + h/2, market['Sales'], h, label='Sales', color='#00BFFF', edgecolor='white', linewidth=0.3)
    bars2 = ax.barh(y - h/2, market['Profit'], h, label='Profit', color='#50C878', edgecolor='white', linewidth=0.3)
    for bar in bars1:
        w = bar.get_width()
        ax.text(w + w*0.01, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='left', va='center', fontsize=9, color='#00BFFF', fontweight='bold')
    for bar in bars2:
        w = bar.get_width()
        ax.text(w + abs(w)*0.01, bar.get_y() + bar.get_height()/2, currency_fmt(w),
                ha='left', va='center', fontsize=9, color='#50C878', fontweight='bold')
    ax.set_yticks(y)
    ax.set_yticklabels(market.index)
    ax.axvline(x=0, color='white', linewidth=0.8, alpha=0.5)
    ax.set_title('Market Performance: Sales & Profit', fontsize=20, fontweight='bold', color='white', pad=20)
    ax.set_xlabel('Amount ($)', fontsize=14, color='#cccccc')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(currency_fmt))
    ax.legend(fontsize=12, framealpha=0.3, facecolor='#2a2a3e', edgecolor='#555555', labelcolor='white')
    ax.tick_params(colors='#aaaaaa')
    ax.grid(axis='x', alpha=0.2, color='#555555')
    fig.tight_layout()
    save_chart(fig, 'market_performance.png')
    generated.append('market_performance.png')
except Exception as e:
    print(f'  ✗ market_performance.png: {e}')

# ═══════════════════════════════════════════════════════════════════════════
# Summary
# ═══════════════════════════════════════════════════════════════════════════
print(f'\n{"="*60}')
print(f'  CHART GENERATION COMPLETE')
print(f'  Successfully generated: {len(generated)}/18 charts')
print(f'  Output directory: {CHARTS_DIR}')
print(f'{"="*60}')
for g in generated:
    print(f'  ✓ {g}')
