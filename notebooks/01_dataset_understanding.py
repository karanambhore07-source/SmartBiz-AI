
from pathlib import Path

# Step 1: Find main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Step 2: Locate Excel dataset
FILE_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"

# Step 3: Display dataset location
print("Dataset Path:", FILE_PATH)

# Step 4: Check whether file exists
print("File Exists:", FILE_PATH.exists())



# Step 3.4: Read Excel dataset

import pandas as pd

# Read both sheets from Excel file
excel_data = pd.ExcelFile(FILE_PATH)

# Display sheet names
print("\nExcel Sheet Names:")
print(excel_data.sheet_names)

# Load first sheet
df_2009 = pd.read_excel(
    FILE_PATH,
    sheet_name="Year 2009-2010"
)

# Load second sheet
df_2010 = pd.read_excel(
    FILE_PATH,
    sheet_name="Year 2010-2011"
)

# Display dataset shapes
print("\n2009-2010 Dataset Shape:", df_2009.shape)
print("2010-2011 Dataset Shape:", df_2010.shape)

# Display first five rows
print("\nFirst 5 Rows:")
print(df_2009.head())





# Step 3.5: Dataset Understanding

# Display column names
print("\nColumn Names:")
print(df_2009.columns.tolist())

# Display data types
print("\nColumn Data Types:")
print(df_2009.dtypes)

# Display dataset information
print("\nDataset Information:")
df_2009.info()

# Display statistical summary
print("\nStatistical Summary:")
print(df_2009.describe())

# Check missing values
print("\nMissing Values:")
print(df_2009.isnull().sum())






# Step 3.6: Dataset Quality Check

# 1. Total number of records
print("\nTotal Records:", len(df_2009))

# 2. Duplicate records
print("\nDuplicate Records:", df_2009.duplicated().sum())

# 3. Missing values in each column
print("\nMissing Values:")
print(df_2009.isnull().sum())

# 4. Total missing values
print("\nTotal Missing Values:", df_2009.isnull().sum().sum())

# 5. Cancelled transactions
cancelled = df_2009["Invoice"].astype(str).str.startswith("C")
print("\nCancelled Transactions:", cancelled.sum())

# 6. Negative quantity records
print("\nNegative Quantity Records:",
      (df_2009["Quantity"] < 0).sum())

# 7. Zero or negative price records
print("\nZero or Negative Price Records:",
      (df_2009["Price"] <= 0).sum())






# Step 3.8: Save Dataset Quality Report

from pathlib import Path

# Create reports folder path
REPORT_DIR = BASE_DIR / "data" / "reports"

# Create folder if it does not exist
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Create quality report
quality_report = pd.DataFrame({
    "Metric": [
        "Total Records",
        "Duplicate Records",
        "Total Missing Values",
        "Cancelled Transactions",
        "Negative Quantity Records",
        "Zero or Negative Price Records"
    ],
    "Value": [
        len(df_2009),
        df_2009.duplicated().sum(),
        df_2009.isnull().sum().sum(),
        df_2009["Invoice"].astype(str).str.startswith("C").sum(),
        (df_2009["Quantity"] < 0).sum(),
        (df_2009["Price"] <= 0).sum()
    ]
})

# Save report as CSV
report_path = REPORT_DIR / "dataset_quality_report.csv"
quality_report.to_csv(report_path, index=False)

print("\nQuality Report Saved Successfully!")
print("Report Location:", report_path)
