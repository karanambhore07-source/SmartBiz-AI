
import pandas as pd

# Load cleaned dataset
file_path = "../data/processed/cleaned_online_retail.csv"

df = pd.read_csv(file_path)

print("\n========== DATASET INFORMATION ==========")

# Total rows and columns
print("Dataset Shape:", df.shape)

# Column names
print("\nColumn Names:")
print(df.columns.tolist())

# Data types
print("\nData Types:")
print(df.dtypes)

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# First 5 records
print("\nFirst 5 Records:")
print(df.head())

print("\n========== INSPECTION COMPLETED ==========")
