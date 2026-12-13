
import pandas as pd

file_path = "../data/processed/cleaned_online_retail.csv"

df = pd.read_csv(file_path, nrows=10)

print("\n========== IMPORT DATA CHECK ==========")

print("\nColumn Names:")
print(df.columns.tolist())

print("\nInvoiceDate Sample:")
print(df["InvoiceDate"].head())

print("\nCustomer ID Sample:")
print(df["Customer ID"].head())

print("\nCustomer ID Data Type:")
print(df["Customer ID"].dtype)

print("\nMissing Customer IDs:")
print(df["Customer ID"].isnull().sum())

print("\nQuantity Sample:")
print(df["Quantity"].head())

print("\nRevenue Sample:")
print(df["Revenue"].head())

print("\n========== CHECK COMPLETED ==========")
