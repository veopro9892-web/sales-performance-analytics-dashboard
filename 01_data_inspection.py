"""
Phase 1: Data Understanding & Inspection
Superstore Analytics Project
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Load dataset
df = pd.read_csv('D:/superstore.csv', encoding='latin-1')

print("=" * 80)
print("PHASE 1: DATA UNDERSTANDING")
print("=" * 80)

# Basic shape
print(f"\n📊 Dataset Shape: {df.shape[0]} rows × {df.shape[1]} columns")

# Column names
print(f"\n📋 Column Names:")
for i, col in enumerate(df.columns, 1):
    print(f"  {i:2d}. {col}")

# Rename problematic column
# Check for the garbled column name
cols = df.columns.tolist()
# The 8th column (index 7) has encoding issues - let's identify it
print(f"\n🔍 Column at index 7: repr = {repr(cols[7])}")

# Data types
print(f"\n📊 Data Types:")
print(df.dtypes.to_string())

# Null values
print(f"\n❌ Null Values:")
null_counts = df.isnull().sum()
for col in df.columns:
    n = null_counts[col]
    pct = (n / len(df)) * 100
    status = "✅" if n == 0 else "⚠️"
    print(f"  {status} {col}: {n} ({pct:.2f}%)")

# Duplicates
dupes = df.duplicated().sum()
print(f"\n🔄 Duplicate Rows: {dupes}")

# Unique values per column
print(f"\n🔢 Unique Values per Column:")
for col in df.columns:
    print(f"  {col}: {df[col].nunique()}")

# Numeric summary
print(f"\n📈 Numeric Summary:")
print(df.describe().to_string())

# Category distribution
print(f"\n📂 Category Distribution:")
cat_cols = ['Category', 'Segment', 'Market', 'Region', 'Ship.Mode', 'Order.Priority']
for col in cat_cols:
    if col in df.columns:
        print(f"\n  {col}:")
        vc = df[col].value_counts()
        for val, cnt in vc.items():
            pct = (cnt / len(df)) * 100
            print(f"    {val}: {cnt} ({pct:.1f}%)")

# Date range
print(f"\n📅 Date Range:")
if 'Order.Date' in df.columns:
    dates = pd.to_datetime(df['Order.Date'], format='mixed', dayfirst=False)
    print(f"  Order Date: {dates.min()} to {dates.max()}")
if 'Ship.Date' in df.columns:
    dates = pd.to_datetime(df['Ship.Date'], format='mixed', dayfirst=False)
    print(f"  Ship Date: {dates.min()} to {dates.max()}")

# Year distribution
if 'Year' in df.columns:
    print(f"\n📅 Year Distribution:")
    for yr, cnt in df['Year'].value_counts().sort_index().items():
        print(f"  {yr}: {cnt} orders")

# Sales, Profit, Discount ranges
print(f"\n💰 Key Metrics Range:")
for col in ['Sales', 'Profit', 'Discount', 'Quantity', 'Shipping.Cost']:
    if col in df.columns:
        print(f"  {col}: min={df[col].min():.2f}, max={df[col].max():.2f}, mean={df[col].mean():.2f}, median={df[col].median():.2f}")

# Outlier detection using IQR
print(f"\n🔍 Outlier Detection (IQR Method):")
for col in ['Sales', 'Profit', 'Discount', 'Quantity', 'Shipping.Cost']:
    if col in df.columns:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        outliers = ((df[col] < lower) | (df[col] > upper)).sum()
        pct = (outliers / len(df)) * 100
        print(f"  {col}: {outliers} outliers ({pct:.1f}%) [range: {lower:.2f} to {upper:.2f}]")

# Sample rows
print(f"\n📝 Sample Rows (first 3):")
print(df.head(3).to_string())

print("\n" + "=" * 80)
print("PHASE 1 COMPLETE")
print("=" * 80)
