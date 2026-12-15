
import pandas as pd
import os

# Dataset path
file_path = "../data/processed/cleaned_online_retail.csv"

# Check file
if os.path.exists(file_path):

    df = pd.read_csv(file_path)

    print("=" * 50)
    print("SMARTBIZ-AI - ML DATASET INSPECTION")
    print("=" * 50)

    print("\nDataset Shape:")
    print(df.shape)

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nFirst 5 Records:")
    print(df.head())

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Records:")
    print(df.duplicated().sum())

else:
    print("Dataset file not found!")
