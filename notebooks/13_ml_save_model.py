
import pandas as pd
import pickle
import os

from sklearn.ensemble import RandomForestRegressor

print("=" * 55)
print("SMARTBIZ-AI - MODEL SAVING")
print("=" * 55)

# Load dataset
df = pd.read_csv(
    "../data/processed/ml_training_dataset.csv"
)

# Features
X = df[
    [
        "Previous_Revenue",
        "Previous_Total_Quantity",
        "Previous_Total_Transactions",
        "Previous_Total_Customers"
    ]
]

# Target
y = df["Target_Next_Month_Revenue"]

# Chronological split
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
y_train = y.iloc[:split_index]

# Create and train model
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=3,
    random_state=42
)

model.fit(X_train, y_train)

# Create models directory
os.makedirs("../models", exist_ok=True)

# Save model
model_path = "../models/random_forest_revenue_model.pkl"

with open(model_path, "wb") as file:
    pickle.dump(model, file)

print("\nModel Saved Successfully!")
print("Model Path:", model_path)

print("\nModel File Exists:", os.path.exists(model_path))
print("\nModel Saving Completed!")
