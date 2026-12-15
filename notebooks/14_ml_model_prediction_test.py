
import pandas as pd
import pickle
import os

print("=" * 55)
print("SMARTBIZ-AI - MODEL PREDICTION TEST")
print("=" * 55)

# Load saved model
model_path = "../models/random_forest_revenue_model.pkl"

with open(model_path, "rb") as file:
    model = pickle.load(file)

print("\nSaved Model Loaded Successfully!")

# Prepare sample input
sample_data = pd.DataFrame({
    "Previous_Revenue": [637808.33],
    "Previous_Total_Quantity": [350000],
    "Previous_Total_Transactions": [1500],
    "Previous_Total_Customers": [900]
})

# Predict next month revenue
prediction = model.predict(sample_data)

print("\nSample Input:")
print(sample_data.to_string(index=False))

print("\nPredicted Next Month Revenue:")
print("Rs.", round(prediction[0], 2))

print("\nPrediction Test Completed Successfully!")
