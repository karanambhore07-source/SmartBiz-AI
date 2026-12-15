
import pandas as pd

# Load cleaned dataset
df = pd.read_csv("../data/processed/cleaned_online_retail.csv")

print("=" * 50)
print("REVENUE ANALYSIS")
print("=" * 50)

print("\nRevenue Statistics:")
print(df["Revenue"].describe())

print("\nRevenue Missing Values:")
print(df["Revenue"].isnull().sum())

print("\nNegative Revenue Records:")
print((df["Revenue"] < 0).sum())

print("\nZero Revenue Records:")
print((df["Revenue"] == 0).sum())

print("\nCancelled Transactions:")
print(df["IsCancelled"].sum())

print("\nReturn Transactions:")
print(df["IsReturn"].sum())

print("\nQuantity Statistics:")
print(df["Quantity"].describe())

print("\nPrice Statistics:")
print(df["Price"].describe())

