
import pandas as pd

print("=" * 55)
print("SMARTBIZ-AI - ML FEATURE ENGINEERING")
print("=" * 55)

# Load dataset
df = pd.read_csv("../data/processed/cleaned_online_retail.csv")

# Convert InvoiceDate to datetime
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

# Remove invalid dates
df = df.dropna(subset=["InvoiceDate"])

# Keep valid completed sales only
sales_df = df[
    (df["IsCancelled"] == False) &
    (df["IsReturn"] == False) &
    (df["Quantity"] > 0) &
    (df["Price"] > 0)
].copy()

# Create month column
sales_df["Month"] = (
    sales_df["InvoiceDate"].dt.to_period("M")
)

# Monthly aggregation
monthly_sales = sales_df.groupby("Month").agg(
    Revenue=("Revenue", "sum"),
    Total_Quantity=("Quantity", "sum"),
    Total_Transactions=("Invoice", "nunique"),
    Total_Customers=("Customer ID", "nunique")
).reset_index()

print("\nMonthly Sales Dataset:")
print(monthly_sales.head())

print("\nDataset Shape:")
print(monthly_sales.shape)

print("\nMissing Values:")
print(monthly_sales.isnull().sum())

# Save monthly dataset
monthly_sales.to_csv(
    "../data/processed/monthly_sales_ml.csv",
    index=False
)

print("\nMonthly ML Dataset Saved Successfully!")
