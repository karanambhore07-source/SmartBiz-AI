
import pandas as pd

print("=" * 55)
print("SMARTBIZ-AI - ML TRAINING DATASET")
print("=" * 55)

# Load monthly sales data
df = pd.read_csv(
    "../data/processed/monthly_sales_ml.csv"
)

# Sort by month
df["Month"] = pd.PeriodIndex(
    df["Month"],
    freq="M"
)

df = df.sort_values("Month").reset_index(drop=True)

# Create previous month features
feature_columns = [
    "Revenue",
    "Total_Quantity",
    "Total_Transactions",
    "Total_Customers"
]

for column in feature_columns:
    df[f"Previous_{column}"] = df[column].shift(1)

# Target: next month's revenue
df["Target_Next_Month_Revenue"] = df["Revenue"].shift(-1)

# Remove rows without previous or next month data
ml_df = df.dropna().copy()

# Remove current month original columns
ml_df = ml_df.drop(columns=feature_columns)

# Save ML dataset
ml_df.to_csv(
    "../data/processed/ml_training_dataset.csv",
    index=False
)

print("\nML Training Dataset:")
print(ml_df.head())

print("\nDataset Shape:")
print(ml_df.shape)

print("\nFeature Columns:")
print(ml_df.columns.tolist())

print("\nMissing Values:")
print(ml_df.isnull().sum())

print("\nML Training Dataset Saved Successfully!")

