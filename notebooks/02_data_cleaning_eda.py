
# SmartBiz AI
# Day 2 - Step 2.1: Data Integration

import pandas as pd
from pathlib import Path

# Find project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Excel dataset path
FILE_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"

if not FILE_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {FILE_PATH}")

print("Loading Excel Dataset...")

# Load both sheets
df_2009 = pd.read_excel(
    FILE_PATH,
    sheet_name="Year 2009-2010"
)

df_2010 = pd.read_excel(
    FILE_PATH,
    sheet_name="Year 2010-2011"
)

print("First Sheet Shape:", df_2009.shape)
print("Second Sheet Shape:", df_2010.shape)

# Combine both sheets
df = pd.concat(
    [df_2009, df_2010],
    ignore_index=True
)

# Display combined dataset
print("\nCombined Dataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())

print("\nLast 5 Records:")
print(df.tail())

# Display total records
print("\nTotal Records:", len(df))







# Step 2.2: Missing Values and Duplicate Analysis

print("\n========== DATA QUALITY ANALYSIS ==========")

# 1. Check missing values
print("\nMissing Values Before Cleaning:")
print(df.isnull().sum())

# 2. Check total missing values
print("\nTotal Missing Values:")
print(df.isnull().sum().sum())

# 3. Check duplicate records
duplicate_count = df.duplicated().sum()

print("\nDuplicate Records:")
print(duplicate_count)

# 4. Check missing percentage
print("\nMissing Values Percentage:")
missing_percentage = (df.isnull().mean() * 100).round(2)
print(missing_percentage)

# 5. Check Customer ID missing records
print("\nMissing Customer IDs:")
print(df["Customer ID"].isnull().sum())

# 6. Check Description missing records
print("\nMissing Descriptions:")
print(df["Description"].isnull().sum())








# Step 2.3: Data Cleaning

print("\n========== DATA CLEANING STARTED ==========")

# Keep original combined data safe
df_clean = df.copy()

# 1. Remove exact duplicate records
before_duplicates = len(df_clean)

df_clean = df_clean.drop_duplicates()

after_duplicates = len(df_clean)

print("\nDuplicate Records Removed:",
      before_duplicates - after_duplicates)

# 2. Remove records with missing Description
before_description = len(df_clean)

df_clean = df_clean.dropna(subset=["Description"])

print("\nRecords Removed Due to Missing Description:",
      before_description - len(df_clean))

# 3. Clean text columns
df_clean["Description"] = (
    df_clean["Description"].astype(str).str.strip()
)

df_clean["Country"] = (
    df_clean["Country"].astype(str).str.strip()
)

# 4. Convert InvoiceDate into datetime
df_clean["InvoiceDate"] = pd.to_datetime(
    df_clean["InvoiceDate"],
    errors="coerce"
)

# 5. Convert Customer ID to nullable integer
df_clean["Customer ID"] = (
    pd.to_numeric(df_clean["Customer ID"], errors="coerce")
    .round()
    .astype("Int64")
)

# 6. Display cleaning results
print("\n========== CLEANING SUMMARY ==========")

print("Original Records:", len(df))
print("Cleaned Records:", len(df_clean))
print("Records Removed:", len(df) - len(df_clean))

print("\nRemaining Missing Values:")
print(df_clean.isnull().sum())

print("\nUpdated Data Types:")
print(df_clean.dtypes)

print("\nFirst 5 Cleaned Records:")
print(df_clean.head())









# Step 2.5: Product, Country and Monthly Sales Analysis

print("\n========== EXPLORATORY DATA ANALYSIS ==========")

# Recreate calculated columns to avoid KeyError
df_clean["Revenue"] = df_clean["Quantity"] * df_clean["Price"]

df_clean["IsCancelled"] = (
    df_clean["Invoice"].astype(str).str.startswith("C")
)

df_clean["IsReturn"] = df_clean["Quantity"] < 0

# Convert InvoiceDate to datetime
df_clean["InvoiceDate"] = pd.to_datetime(
    df_clean["InvoiceDate"],
    errors="coerce"
)

# Consider only valid positive sales
sales_df = df_clean[
    (~df_clean["IsCancelled"]) &
    (df_clean["Quantity"] > 0) &
    (df_clean["Price"] > 0)
].copy()

# 1. Top 10 Products by Revenue
top_products = (
    sales_df.groupby("Description")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print("\n========== TOP 10 PRODUCTS ==========")
print(top_products)

# 2. Top 10 Countries by Revenue
top_countries = (
    sales_df.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print("\n========== TOP 10 COUNTRIES ==========")
print(top_countries)

# 3. Monthly Sales Analysis
sales_df["YearMonth"] = sales_df["InvoiceDate"].dt.to_period("M")

monthly_sales = (
    sales_df.groupby("YearMonth")["Revenue"]
    .sum()
    .sort_index()
)

print("\n========== MONTHLY SALES ==========")
print(monthly_sales)

# 4. Total valid sales records
print("\nTotal Valid Sales Records:", len(sales_df))

# 5. Total positive sales revenue
print("\nTotal Positive Sales Revenue:",
      round(sales_df["Revenue"].sum(), 2))

# 6. Best performing month
if not monthly_sales.empty:
    best_month = monthly_sales.idxmax()
    best_month_revenue = monthly_sales.max()

    print("\nBest Performing Month:", best_month)
    print("Best Month Revenue:", round(best_month_revenue, 2))











# Step 2.6: Data Visualization

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

# Create reports folder
REPORT_DIR = BASE_DIR / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

# 1. Top 10 Products Chart
plt.figure(figsize=(12, 7))

top_products.sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Products by Revenue")
plt.xlabel("Revenue")
plt.ylabel("Product")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "top_10_products.png",
    dpi=300
)
plt.close()


# 2. Top 10 Countries Chart
plt.figure(figsize=(12, 7))

top_countries.sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Countries by Revenue")
plt.xlabel("Revenue")
plt.ylabel("Country")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "top_10_countries.png",
    dpi=300
)
plt.close()


# 3. Monthly Sales Trend
plt.figure(figsize=(14, 7))

monthly_sales.plot(
    kind="line",
    marker="o"
)

plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")

plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "monthly_sales_trend.png",
    dpi=300
)
plt.close()

print("\nAll Charts Saved Successfully!")
print("Chart Location:", REPORT_DIR)













# Step 2.7: Save Cleaned Dataset

PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Save cleaned dataset
cleaned_file = PROCESSED_DIR / "cleaned_online_retail.csv"

df_clean.to_csv(cleaned_file, index=False)

print("\n========== DATASET SAVED ==========")
print("File Location:", cleaned_file)
print("Total Rows:", len(df_clean))
print("Total Columns:", len(df_clean.columns))
print("File Saved Successfully!")







# Step 2.8: Business Insights Report

print("\n========== SMARTBIZ AI BUSINESS INSIGHTS ==========")

print("\n1. TOP PERFORMING PRODUCT")
print("Product:", top_products.index[0])
print("Revenue:", round(top_products.iloc[0], 2))

print("\n2. TOP PERFORMING COUNTRY")
print("Country:", top_countries.index[0])
print("Revenue:", round(top_countries.iloc[0], 2))

print("\n3. BEST SALES MONTH")
print("Month:", monthly_sales.idxmax())
print("Revenue:", round(monthly_sales.max(), 2))

print("\n4. DATASET SUMMARY")
print("Total Cleaned Records:", len(df_clean))
print("Total Products:", df_clean["Description"].nunique())
print("Total Countries:", df_clean["Country"].nunique())

# Save insights to text file
insights_file = REPORT_DIR / "business_insights.txt"

with open(insights_file, "w", encoding="utf-8") as file:
    file.write("SMARTBIZ AI - BUSINESS INSIGHTS\n")
    file.write("================================\n")
    file.write(f"Top Product: {top_products.index[0]}\n")
    file.write(f"Top Product Revenue: {top_products.iloc[0]:.2f}\n")
    file.write(f"Top Country: {top_countries.index[0]}\n")
    file.write(f"Top Country Revenue: {top_countries.iloc[0]:.2f}\n")
    file.write(f"Best Month: {monthly_sales.idxmax()}\n")
    file.write(f"Best Month Revenue: {monthly_sales.max():.2f}\n")
    file.write(f"Cleaned Records: {len(df_clean)}\n")

print("\nBusiness Insights Report Saved Successfully!")
print("Location:", insights_file)










