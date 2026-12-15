
import pandas as pd

print("=" * 55)
print("SMARTBIZ-AI - TRAIN TEST SPLIT")
print("=" * 55)

# Load ML dataset
df = pd.read_csv(
    "../data/processed/ml_training_dataset.csv"
)

# Define features
X = df[
    [
        "Previous_Revenue",
        "Previous_Total_Quantity",
        "Previous_Total_Transactions",
        "Previous_Total_Customers"
    ]
]

# Define target
y = df["Target_Next_Month_Revenue"]

# Chronological 80:20 split
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nTraining Features Shape:", X_train.shape)
print("Testing Features Shape:", X_test.shape)

print("\nTraining Target Shape:", y_train.shape)
print("Testing Target Shape:", y_test.shape)

print("\nTraining Period:")
print(df["Month"].iloc[0], "to",
      df["Month"].iloc[split_index - 1])

print("\nTesting Period:")
print(df["Month"].iloc[split_index], "to",
      df["Month"].iloc[-1])

print("\nTrain Test Split Completed Successfully!")
